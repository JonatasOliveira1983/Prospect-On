use reqwest::Client;
use serde_json::{json, Value};

#[derive(Clone)]
pub struct TursoClient {
    endpoint: String,
    token: String,
    http: Client,
}

impl TursoClient {
    pub fn from_env() -> Option<Self> {
        let raw_url = std::env::var("TURSO_DATABASE_URL").ok()?.trim().to_string();
        let token = std::env::var("TURSO_AUTH_TOKEN").ok()?.trim().to_string();
        if raw_url.is_empty() || token.is_empty() {
            return None;
        }
        let http_url = if let Some(rest) = raw_url.strip_prefix("libsql://") {
            format!("https://{rest}")
        } else {
            raw_url
        };
        let endpoint = format!("{}/v2/pipeline", http_url.trim_end_matches('/'));
        Some(Self {
            endpoint,
            token,
            http: Client::new(),
        })
    }

    pub async fn query_rows(&self, sql: &str, args: Vec<Value>) -> Result<Vec<serde_json::Map<String, Value>>, String> {
        let encoded_args: Vec<Value> = args
            .into_iter()
            .map(|v| match v {
                Value::Null => json!({"type": "null"}),
                Value::Bool(b) => json!({"type": "integer", "value": if b { "1" } else { "0" }}),
                Value::Number(n) => {
                    if n.is_i64() || n.is_u64() {
                        json!({"type": "integer", "value": n.to_string()})
                    } else {
                        json!({"type": "float", "value": n})
                    }
                }
                Value::String(s) => json!({"type": "text", "value": s}),
                other => json!({"type": "text", "value": other.to_string()}),
            })
            .collect();

        let payload = json!({
            "requests": [
                {
                    "type": "execute",
                    "stmt": {
                        "sql": sql,
                        "args": encoded_args
                    }
                },
                { "type": "close" }
            ]
        });

        let resp = self
            .http
            .post(&self.endpoint)
            .bearer_auth(&self.token)
            .json(&payload)
            .send()
            .await
            .map_err(|e| format!("Turso HTTP erro: {e}"))?;

        if !resp.status().is_success() {
            return Err(format!("Turso status {}", resp.status()));
        }

        let body: Value = resp
            .json()
            .await
            .map_err(|e| format!("Turso JSON erro: {e}"))?;

        let result_obj = &body["results"][0];
        if result_obj["type"] == "error" {
            return Err(result_obj["error"]["message"]
                .as_str()
                .unwrap_or("Erro SQL no Turso")
                .to_string());
        }

        let res = &result_obj["response"]["result"];
        let cols: Vec<String> = res["cols"]
            .as_array()
            .unwrap_or(&vec![])
            .iter()
            .map(|c| c["name"].as_str().unwrap_or("").to_string())
            .collect();

        let mut out = Vec::new();
        for row in res["rows"].as_array().unwrap_or(&vec![]) {
            let mut map = serde_json::Map::new();
            for (idx, cell) in row.as_array().unwrap_or(&vec![]).iter().enumerate() {
                if let Some(col_name) = cols.get(idx) {
                    let decoded = match cell["type"].as_str().unwrap_or("text") {
                        "null" => Value::Null,
                        "integer" => cell["value"]
                            .as_str()
                            .and_then(|s| s.parse::<i64>().ok())
                            .map(Value::from)
                            .unwrap_or(Value::Null),
                        "float" => cell["value"].clone(),
                        _ => cell["value"].clone(),
                    };
                    map.insert(col_name.clone(), decoded);
                }
            }
            out.push(map);
        }
        Ok(out)
    }
}
