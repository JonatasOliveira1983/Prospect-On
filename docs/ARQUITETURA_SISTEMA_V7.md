# ARQUITETURA DE SISTEMA V7.1.0-CLOUD — PROSPECT-ON
**Plataforma Multi-Tenant de Inteligência em Licitações (PNCP), IA no Edital (Pergunte ao Edital + Hermes Jurídico), Cofre de Certidões, Inteligência de Mercado, Sala de Disputa, OpenViking (`viking://`), Viking RAG, MCP & Controle de Capacidade Cloud**

> Versão: `7.1.0-CLOUD` • Atualizado em: 2026-12-08

---

## 1. Evolução Arquitetural (`v6.0.0-CLOUD` → `v7.0.0-CLOUD`)

| Camada | `v6.0.0-CLOUD` | **`v7.0.0-CLOUD` (Paridade ConLicitação + Soberania Factual)** |
| :--- | :--- | :--- |
| **IA no Edital** | Dossiê A4 único (`Hermes + Laya`) | **Pergunte ao Edital** (`/api/bidding/ask-edital`) com citação de página + **Hermes Jurídico** (`/api/bidding/petitions` — Esclarecimento, Impugnação, Recurso Lei 14.133/2021) |
| **Habilitação & Documentos** | Apenas texto de perfil | **Cofre de Certidões (`user_documents`)** com alertas de validade + cruzamento automático na **Laya** (`document_checklist`) |
| **Gestão & Alertas** | Planilha simples (`saved_opportunities`) | **Funil Kanban de Disputas**, **Meu Histórico** (taxa de vitória) e **Boletins Diários Automáticos** (`/api/bidding/digest/run`) |
| **Inteligência de Mercado** | Apenas busca PNCP pontual | **Predição de Preços** (média/mediana sem outliers), **Análise de Concorrentes**, **Contratos a Vencer** e **Consulta CATMAT/CATSER** |
| **Pregão ao Vivo** | Sem monitoramento | **Monitor de Chat** (`/api/bidding/monitor/*`), **Estratégia com Stop-Loss** (`/api/bidding/dispute/simulate`) e **Conector Chrome Client-Side** (`extension_pregao_connector/`) |
| **MCP & OpenViking** | `5.0.0-PRO` (normas ABNT + condos) | `7.1.0-CLOUD` com `viking://resources/normas/lei-14133`, `check_document_vault`, `bid_strategy_simulate` e `pncp_price_statistics` |
| **Controle de Infra & Capacidade** | Sem telemetria externa | **Painel `/admin` (Infra & Capacidade)** consumindo APIs oficiais do **Turso**, **Render** (`srv-dcc3g3qvcj2c73ddl7pg`) e **Cloudflare** (`prospect-on.com`) com medidores circulares para **1.000 / 2.000 / 10.000 usuários** |

---

## 2. Topologia de Nuvem (100% Gratuita)

```mermaid
flowchart TD
    User["Usuário Web Desktop / App PWA + Conector Chrome (extension_pregao_connector/)"] -->|HTTPS prospect-on.com| CF["Cloudflare DNS + OpenNext Workers (Next.js 16 Frontend)"]
    CF -->|/api/*| Render["Render Free (FastAPI Python 3.13 - 512MB RAM - prospect-on.onrender.com)"]
    Render -->|HTTPS LibSQL Pipeline| Turso["Turso Cloud (prospect-on: users, user_profiles, user_documents, bidding_searches, saved_opportunities)"]
    Render -->|HTTPS JSON + BytesIO PDF| PNCP["PNCP Oficial (pncp.gov.br) + Compras.gov CATMAT/CATSER"]
    Render -->|HTTPS JSON| DeepSeek["DeepSeek API (Hermes Factual + Hermes Jurídico)"]
    Render -->|In-Process| Engine["Laya + Viking RAG + OpenViking (viking://) + MCP v7.1.0-CLOUD"]
    Render -->|GET /api/admin/infra-telemetry| Telemetry["Platform APIs (Turso + Render + Cloudflare GraphQL)"]
```

---

## 3. Persistência Multi-Tenant (`database.py`)
- `users`, `user_profiles`, `bidding_searches` (isolamento por `user_id`).
- `saved_opportunities`: inclui `pipeline_stage` (`ANALISANDO`, `HABILITACAO_OK`, `PROPOSTA_ENVIADA`, `EM_DISPUTA`, `GANHA`, `PERDIDA`), `bid_value` e `outcome_notes`.
- `user_documents`: cofre documental por `user_id` com cálculo automático de `validity_status` (`VALIDO`, `VENCE_EM_BREVE`, `VENCIDO`, `SEM_VALIDADE`).
