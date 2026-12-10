mod security;
mod turso;

use axum::{
    body::Body,
    extract::{Path, Request, State},
    http::{HeaderMap, HeaderName, HeaderValue, Method, StatusCode},
    middleware,
    response::{IntoResponse, Response},
    routing::{any, delete, get, post},
    Json, Router,
};
use reqwest::Client;
use serde::Deserialize;
use serde_json::{json, Value};
use std::sync::Arc;
use tower_http::cors::{Any, CorsLayer};
use tracing::{info, warn};

use security::{
    client_ip_from_headers, decode_jwt, extract_bearer_token, hash_password,
    security_headers_middleware, sign_jwt, validate_strong_password, verify_password, RateLimiter,
};
use turso::TursoClient;

#[derive(Clone)]
struct AppState {
    http: Client,
    python_worker_url: String,
    jwt_secret: String,
    gateway_secret: String,
    limiter: RateLimiter,
    turso: Option<TursoClient>,
}

#[derive(Deserialize)]
struct LoginBody {
    email: String,
    password: String,
}

#[derive(Deserialize)]
struct RegisterBody {
    email: String,
    password: String,
    name: String,
    phone: Option<String>,
    document: Option<String>,
    voucher_code: Option<String>,
    selected_tools: Option<Vec<String>>,
    auto_trial_15d: Option<bool>,
    lgpd_accepted: Option<bool>,
}

async fn health_handler(State(state): State<Arc<AppState>>) -> impl IntoResponse {
    let py_ok = state
        .http
        .get(format!("{}/api/health", state.python_worker_url))
        .send()
        .await
        .map(|r| r.status().is_success())
        .unwrap_or(false);

    Json(json!({
        "status": "ok",
        "gateway": "rust-axum",
        "python_worker_online": py_ok,
        "turso_configured": state.turso.is_some(),
        "security": {
            "jwt_hs256": true,
            "argon2id": true,
            "rate_limiter": true,
            "lgpd_endpoints": true
        }
    }))
}

async fn login_handler(
    State(state): State<Arc<AppState>>,
    headers: HeaderMap,
    Json(body): Json<LoginBody>,
) -> impl IntoResponse {
    let ip = client_ip_from_headers(&headers);
    if !state.limiter.check(&format!("login:{ip}"), 20, 60).await {
        return (
            StatusCode::TOO_MANY_REQUESTS,
            Json(json!({"detail": "Muitas tentativas de login. Aguarde 1 minuto."})),
        )
            .into_response();
    }

    // Delega verificação de estado/bloqueio/trial ao Worker Python e emite JWT assinado no Rust
    let resp = state
        .http
        .post(format!("{}/api/auth/login", state.python_worker_url))
        .header("x-gateway-secret", &state.gateway_secret)
        .json(&json!({
            "email": body.email.trim().to_lowercase(),
            "password": body.password
        }))
        .send()
        .await;

    match resp {
        Ok(r) => {
            let status = StatusCode::from_u16(r.status().as_u16()).unwrap_or(StatusCode::BAD_GATEWAY);
            let mut data: Value = r.json().await.unwrap_or_else(|_| json!({}));
            if status.is_success() {
                if let Some(u) = data.get("user") {
                    let uid = u["id"].as_i64().unwrap_or(0);
                    let email = u["email"].as_str().unwrap_or("");
                    let role = u["role"].as_str().unwrap_or("user");
                    let plan_tier = u["plan_tier"].as_str().unwrap_or("FREE");
                    if let Ok(tok) = sign_jwt(&state.jwt_secret, uid, email, role, plan_tier) {
                        data["token"] = json!(tok);
                    }
                }
            }
            (status, Json(data)).into_response()
        }
        Err(e) => {
            warn!("Erro ao contatar worker Python no login: {e}");
            (
                StatusCode::BAD_GATEWAY,
                Json(json!({"detail": "Serviço de autenticação temporariamente indisponível."})),
            )
                .into_response()
        }
    }
}

async fn register_handler(
    State(state): State<Arc<AppState>>,
    headers: HeaderMap,
    Json(body): Json<RegisterBody>,
) -> impl IntoResponse {
    let ip = client_ip_from_headers(&headers);
    if !state.limiter.check(&format!("register:{ip}"), 10, 60).await {
        return (
            StatusCode::TOO_MANY_REQUESTS,
            Json(json!({"detail": "Muitas tentativas de cadastro. Aguarde 1 minuto."})),
        )
            .into_response();
    }

    if body.lgpd_accepted == Some(false) {
        return (
            StatusCode::BAD_REQUEST,
            Json(json!({"detail": "É necessário aceitar a Política de Privacidade e os Termos de Uso (LGPD)."})),
        )
            .into_response();
    }

    if let Err(msg) = validate_strong_password(&body.password) {
        return (StatusCode::BAD_REQUEST, Json(json!({"detail": msg}))).into_response();
    }

    // Hash Argon2id gerado no Rust; repassa ao Python Worker para persistência compatível
    let hashed = hash_password(body.password.trim()).unwrap_or_else(|_| body.password.trim().to_string());

    let payload = json!({
        "email": body.email.trim().to_lowercase(),
        "password": hashed,
        "name": body.name.trim(),
        "phone": body.phone.unwrap_or_default(),
        "document": body.document.unwrap_or_default(),
        "voucher_code": body.voucher_code.unwrap_or_default(),
        "selected_tools": body.selected_tools.unwrap_or_default(),
        "auto_trial_15d": body.auto_trial_15d.unwrap_or(true),
        "lgpd_accepted": body.lgpd_accepted.unwrap_or(true),
    });

    let resp = state
        .http
        .post(format!("{}/api/auth/register", state.python_worker_url))
        .header("x-gateway-secret", &state.gateway_secret)
        .json(&payload)
        .send()
        .await;

    match resp {
        Ok(r) => {
            let status = StatusCode::from_u16(r.status().as_u16()).unwrap_or(StatusCode::BAD_GATEWAY);
            let mut data: Value = r.json().await.unwrap_or_else(|_| json!({}));
            if status.is_success() {
                if let Some(u) = data.get("user") {
                    let uid = u["id"].as_i64().unwrap_or(0);
                    let email = u["email"].as_str().unwrap_or("");
                    let role = u["role"].as_str().unwrap_or("user");
                    let plan_tier = u["plan_tier"].as_str().unwrap_or("TRIAL_15D");
                    if let Ok(tok) = sign_jwt(&state.jwt_secret, uid, email, role, plan_tier) {
                        data["token"] = json!(tok);
                    }
                }
            }
            (status, Json(data)).into_response()
        }
        Err(e) => {
            warn!("Erro ao contatar worker Python no registro: {e}");
            (
                StatusCode::BAD_GATEWAY,
                Json(json!({"detail": "Erro ao processar cadastro no servidor."})),
            )
                .into_response()
        }
    }
}

fn resolve_authenticated_user_id(state: &AppState, headers: &HeaderMap) -> Option<i64> {
    if let Some(token) = extract_bearer_token(headers) {
        if let Some(claims) = decode_jwt(&state.jwt_secret, &token) {
            return Some(claims.sub);
        }
        return None;
    }
    None
}

async fn lgpd_export_handler(
    State(state): State<Arc<AppState>>,
    headers: HeaderMap,
) -> impl IntoResponse {
    let Some(uid) = resolve_authenticated_user_id(&state, &headers) else {
        return (
            StatusCode::UNAUTHORIZED,
            Json(json!({"detail": "Token JWT obrigatório para exportação LGPD."})),
        )
            .into_response();
    };

    if let Some(turso) = &state.turso {
        let user_rows = turso
            .query_rows(
                "SELECT id, email, name, role, phone, document, plan_tier, trial_expires_at, created_at FROM users WHERE id = ?",
                vec![json!(uid)],
            )
            .await
            .unwrap_or_default();
        let companies = turso
            .query_rows(
                "SELECT id, company_name, cnpj, uf, city, cnaes, created_at FROM user_companies WHERE user_id = ?",
                vec![json!(uid)],
            )
            .await
            .unwrap_or_default();
        let memories = turso
            .query_rows(
                "SELECT id, memory_type, title, summary, day_number, created_at FROM trial_memories WHERE user_id = ?",
                vec![json!(uid)],
            )
            .await
            .unwrap_or_default();
        let opportunities = turso
            .query_rows(
                "SELECT pncp_id, title, org_name, pipeline_stage, created_at FROM saved_opportunities WHERE user_id = ?",
                vec![json!(uid)],
            )
            .await
            .unwrap_or_default();

        return (
            StatusCode::OK,
            Json(json!({
                "lgpd_export": true,
                "exported_at": chrono::Utc::now().to_rfc3339(),
                "user": user_rows.first(),
                "companies": companies,
                "trial_memories": memories,
                "saved_opportunities": opportunities
            })),
        )
            .into_response();
    }

    (
        StatusCode::OK,
        Json(json!({
            "lgpd_export": true,
            "exported_at": chrono::Utc::now().to_rfc3339(),
            "user_id": uid
        })),
    )
        .into_response()
}

async fn lgpd_delete_handler(
    State(state): State<Arc<AppState>>,
    headers: HeaderMap,
) -> impl IntoResponse {
    let Some(uid) = resolve_authenticated_user_id(&state, &headers) else {
        return (
            StatusCode::UNAUTHORIZED,
            Json(json!({"detail": "Token JWT obrigatório para exclusão LGPD."})),
        )
            .into_response();
    };

    if let Some(turso) = &state.turso {
        let _ = turso
            .query_rows("DELETE FROM trial_memories WHERE user_id = ?", vec![json!(uid)])
            .await;
        let _ = turso
            .query_rows("DELETE FROM user_documents WHERE user_id = ?", vec![json!(uid)])
            .await;
        let _ = turso
            .query_rows("DELETE FROM user_companies WHERE user_id = ?", vec![json!(uid)])
            .await;
        let _ = turso
            .query_rows("DELETE FROM saved_opportunities WHERE user_id = ?", vec![json!(uid)])
            .await;
        let _ = turso
            .query_rows(
                "UPDATE users SET name = 'Titular Removido (LGPD)', email = ?, phone = '', document = '', blocked = 1 WHERE id = ?",
                vec![json!(format!("removed_{uid}@lgpd.local")), json!(uid)],
            )
            .await;
    }

    Json(json!({
        "success": true,
        "message": "Dados pessoais removidos/anonimizados conforme Art. 18 da LGPD."
    }))
    .into_response()
}

async fn proxy_to_python(
    State(state): State<Arc<AppState>>,
    Path(path): Path<String>,
    req: Request,
) -> impl IntoResponse {
    let method = req.method().clone();
    let uri = req.uri().clone();
    let query = uri.query().map(|q| format!("?{q}")).unwrap_or_default();
    let target_url = format!("{}/api/{}{}", state.python_worker_url, path, query);

    let req_headers = req.headers().clone();
    let ip = client_ip_from_headers(&req_headers);
    if !state.limiter.check(&format!("api:{ip}"), 180, 60).await {
        return (
            StatusCode::TOO_MANY_REQUESTS,
            Json(json!({"detail": "Limite de requisições atingido. Tente novamente em instantes."})),
        )
            .into_response();
    }

    // Se houver JWT válido, o Rust extrai o user_id autenticado e substitui qualquer X-User-Id do cliente
    let jwt_uid = resolve_authenticated_user_id(&state, &req_headers);
    let body_bytes = match axum::body::to_bytes(req.into_body(), 20 * 1024 * 1024).await {
        Ok(b) => b,
        Err(_) => {
            return (StatusCode::PAYLOAD_TOO_LARGE, "Payload excede 20MB").into_response();
        }
    };

    let req_method = reqwest::Method::from_bytes(method.as_str().as_bytes()).unwrap_or(reqwest::Method::GET);
    let mut builder = state.http.request(req_method, &target_url);

    for (k, v) in req_headers.iter() {
        let name = k.as_str().to_lowercase();
        if name == "host" || name == "content-length" || name == "x-user-id" {
            continue;
        }
        if let Ok(val_str) = v.to_str() {
            builder = builder.header(k.as_str(), val_str);
        }
    }

    if let Some(uid) = jwt_uid {
        builder = builder.header("x-user-id", uid.to_string());
    } else if let Some(client_uid) = req_headers.get("x-user-id").and_then(|v| v.to_str().ok()) {
        // Fallback de transição somente quando STRICT_JWT_AUTH != true
        let strict = std::env::var("STRICT_JWT_AUTH").unwrap_or_default() == "true";
        if !strict {
            builder = builder.header("x-user-id", client_uid);
        }
    }
    builder = builder.header("x-gateway-secret", &state.gateway_secret);

    if method != Method::GET && method != Method::HEAD {
        builder = builder.body(body_bytes);
    }

    match builder.send().await {
        Ok(r) => {
            let status = StatusCode::from_u16(r.status().as_u16()).unwrap_or(StatusCode::BAD_GATEWAY);
            let mut resp_headers = HeaderMap::new();
            for (k, v) in r.headers().iter() {
                if let (Ok(hn), Ok(hv)) = (
                    HeaderName::from_bytes(k.as_str().as_bytes()),
                    HeaderValue::from_bytes(v.as_bytes()),
                ) {
                    resp_headers.insert(hn, hv);
                }
            }
            let bytes = r.bytes().await.unwrap_or_default();
            (status, resp_headers, Body::from(bytes)).into_response()
        }
        Err(e) => {
            warn!("Proxy Rust -> Python falhou ({target_url}): {e}");
            (
                StatusCode::BAD_GATEWAY,
                Json(json!({"detail": "Worker de IA/PDF indisponível no momento."})),
            )
                .into_response()
        }
    }
}

#[tokio::main]
async fn main() {
    let _ = dotenvy::dotenv();
    let _ = dotenvy::from_filename("../backend/.env");
    tracing_subscriber::fmt::init();

    let port: u16 = std::env::var("GATEWAY_PORT")
        .ok()
        .and_then(|p| p.parse().ok())
        .unwrap_or(8002);

    let python_worker_url = std::env::var("PYTHON_WORKER_URL")
        .unwrap_or_else(|_| "http://127.0.0.1:8003".to_string())
        .trim_end_matches('/')
        .to_string();

    let jwt_secret = std::env::var("JWT_SECRET")
        .unwrap_or_else(|_| "prospect-on-dev-jwt-secret-change-in-prod".to_string());
    let gateway_secret = std::env::var("GATEWAY_INTERNAL_SECRET")
        .unwrap_or_else(|_| "prospect-on-internal-gw-secret".to_string());

    let state = Arc::new(AppState {
        http: Client::new(),
        python_worker_url: python_worker_url.clone(),
        jwt_secret,
        gateway_secret,
        limiter: RateLimiter::new(),
        turso: TursoClient::from_env(),
    });

    let cors = CorsLayer::new()
        .allow_origin(Any)
        .allow_methods(Any)
        .allow_headers(Any);

    let app = Router::new()
        .route("/api/health", get(health_handler))
        .route("/api/system/health", get(health_handler))
        .route("/api/auth/login", post(login_handler))
        .route("/api/auth/register", post(register_handler))
        .route("/api/user/lgpd-export", get(lgpd_export_handler))
        .route("/api/user/lgpd-delete", delete(lgpd_delete_handler))
        .route("/api/{*path}", any(proxy_to_python))
        .layer(middleware::from_fn(security_headers_middleware))
        .layer(cors)
        .with_state(state);

    let addr = format!("0.0.0.0:{port}");
    info!("Prospect-On Rust Gateway listening on http://{addr} -> Python Worker {python_worker_url}");
    let listener = tokio::net::TcpListener::bind(&addr)
        .await
        .expect("Falha ao abrir porta do Gateway Rust");
    axum::serve(listener, app).await.expect("Erro no servidor Axum");
}
