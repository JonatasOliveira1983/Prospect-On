use argon2::{
    password_hash::{rand_core::OsRng, PasswordHash, PasswordHasher, PasswordVerifier, SaltString},
    Argon2,
};
use axum::{
    extract::Request,
    http::{HeaderMap, HeaderValue, StatusCode},
    middleware::Next,
    response::Response,
};
use chrono::{Duration, Utc};
use jsonwebtoken::{decode, encode, DecodingKey, EncodingKey, Header, Validation};
use serde::{Deserialize, Serialize};
use std::{
    collections::HashMap,
    net::IpAddr,
    sync::Arc,
    time::Instant,
};
use tokio::sync::Mutex;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct JwtClaims {
    pub sub: i64,
    pub email: String,
    pub role: String,
    pub plan_tier: String,
    pub exp: usize,
    pub iat: usize,
}

pub fn hash_password(plain: &str) -> Result<String, String> {
    let salt = SaltString::generate(&mut OsRng);
    let argon2 = Argon2::default();
    argon2
        .hash_password(plain.as_bytes(), &salt)
        .map(|h| h.to_string())
        .map_err(|e| format!("Erro ao gerar hash Argon2id: {e}"))
}

pub fn verify_password(plain: &str, stored: &str) -> bool {
    let trimmed = stored.trim();
    if trimmed.starts_with("$argon2") {
        if let Ok(parsed) = PasswordHash::new(trimmed) {
            return Argon2::default()
                .verify_password(plain.as_bytes(), &parsed)
                .is_ok();
        }
        return false;
    }
    // Compatibilidade com senhas legadas antes da migração automática para Argon2id
    plain == trimmed
}

pub fn validate_strong_password(pwd: &str) -> Result<(), String> {
    let p = pwd.trim();
    if p.len() < 8 {
        return Err("A senha deve ter pelo menos 8 caracteres.".into());
    }
    if !p.chars().any(|c| c.is_ascii_uppercase()) {
        return Err("A senha deve conter pelo menos 1 letra maiúscula.".into());
    }
    if !p.chars().any(|c| c.is_ascii_lowercase()) {
        return Err("A senha deve conter pelo menos 1 letra minúscula.".into());
    }
    if !p.chars().any(|c| c.is_ascii_digit()) {
        return Err("A senha deve conter pelo menos 1 número.".into());
    }
    if !p.chars().any(|c| !c.is_ascii_alphanumeric()) {
        return Err("A senha deve conter pelo menos 1 caractere especial (ex.: !@#$%).".into());
    }
    Ok(())
}

pub fn sign_jwt(
    secret: &str,
    user_id: i64,
    email: &str,
    role: &str,
    plan_tier: &str,
) -> Result<String, String> {
    let now = Utc::now();
    let exp = (now + Duration::days(7)).timestamp() as usize;
    let claims = JwtClaims {
        sub: user_id,
        email: email.to_string(),
        role: role.to_string(),
        plan_tier: plan_tier.to_string(),
        exp,
        iat: now.timestamp() as usize,
    };
    encode(
        &Header::default(),
        &claims,
        &EncodingKey::from_secret(secret.as_bytes()),
    )
    .map_err(|e| format!("Erro ao assinar JWT: {e}"))
}

pub fn decode_jwt(secret: &str, token: &str) -> Option<JwtClaims> {
    let mut validation = Validation::default();
    validation.validate_exp = true;
    decode::<JwtClaims>(
        token,
        &DecodingKey::from_secret(secret.as_bytes()),
        &validation,
    )
    .ok()
    .map(|data| data.claims)
}

pub fn extract_bearer_token(headers: &HeaderMap) -> Option<String> {
    let auth = headers.get("authorization")?.to_str().ok()?;
    let stripped = auth.strip_prefix("Bearer ").or_else(|| auth.strip_prefix("bearer "))?;
    let t = stripped.trim();
    if t.is_empty() {
        None
    } else {
        Some(t.to_string())
    }
}

#[derive(Clone)]
pub struct RateLimiter {
    buckets: Arc<Mutex<HashMap<String, Vec<Instant>>>>,
}

impl RateLimiter {
    pub fn new() -> Self {
        Self {
            buckets: Arc::new(Mutex::new(HashMap::new())),
        }
    }

    pub async fn check(&self, key: &str, max_requests: usize, window_secs: u64) -> bool {
        let mut map = self.buckets.lock().await;
        let now = Instant::now();
        let entry = map.entry(key.to_string()).or_default();
        entry.retain(|t| now.duration_since(*t).as_secs() < window_secs);
        if entry.len() >= max_requests {
            return false;
        }
        entry.push(now);
        true
    }
}

pub fn client_ip_from_headers(headers: &HeaderMap) -> String {
    if let Some(xff) = headers.get("x-forwarded-for").and_then(|v| v.to_str().ok()) {
        if let Some(first) = xff.split(',').next() {
            let trimmed = first.trim();
            if trimmed.parse::<IpAddr>().is_ok() {
                return trimmed.to_string();
            }
        }
    }
    "local".to_string()
}

pub async fn security_headers_middleware(req: Request, next: Next) -> Result<Response, StatusCode> {
    let mut res = next.run(req).await;
    let h = res.headers_mut();
    h.insert(
        "x-content-type-options",
        HeaderValue::from_static("nosniff"),
    );
    h.insert("x-frame-options", HeaderValue::from_static("DENY"));
    h.insert(
        "referrer-policy",
        HeaderValue::from_static("strict-origin-when-cross-origin"),
    );
    h.insert(
        "permissions-policy",
        HeaderValue::from_static("camera=(), geolocation=()"),
    );
    Ok(res)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_argon2_and_jwt_roundtrip() {
        let hash = hash_password("Prospect@2026").expect("hash ok");
        assert!(hash.starts_with("$argon2"));
        assert!(verify_password("Prospect@2026", &hash));
        assert!(!verify_password("WrongPass!", &hash));

        let tok = sign_jwt("secret_key_test", 42, "teste@empresa.com", "user", "TRIAL_15D")
            .expect("jwt ok");
        let claims = decode_jwt("secret_key_test", &tok).expect("decode ok");
        assert_eq!(claims.sub, 42);
        assert_eq!(claims.plan_tier, "TRIAL_15D");
    }

    #[test]
    fn test_password_strength() {
        assert!(validate_strong_password("1234").is_err());
        assert!(validate_strong_password("abcdefgh").is_err());
        assert!(validate_strong_password("Abcdefg1").is_err());
        assert!(validate_strong_password("Abcdefg1!").is_ok());
    }
}
