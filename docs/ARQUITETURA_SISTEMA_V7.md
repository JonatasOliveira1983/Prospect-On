# ARQUITETURA DE SISTEMA V7.2.0-CLOUD — PROSPECT-ON
**Plataforma Multi-Tenant de Inteligência em Licitações (PNCP + Portal de Compras Públicas), Oráculo IA (Hermes + Laya + Dr. Li), Cofre da Laura, Dossiê A4 Mobile/Desktop, Funil Resend, Checkout Asaas, OpenViking (`viking://`), Viking RAG, MCP & Controle de Capacidade Cloud**

> Versão: `7.2.0-CLOUD` • Atualizado em: 2026-12-09

---

## 1. Evolução Arquitetural (`v7.1.0-CLOUD` → `v7.2.0-CLOUD`)

| Camada | `v7.1.0-CLOUD` | **`v7.2.0-CLOUD` (Multi-Fonte + Funil Resend + Asaas + Mobile UX)** |
| :--- | :--- | :--- |
| **Fontes Públicas & Oráculo** | Apenas PNCP Oficial (`pncp.gov.br`) | **Oráculo Unificado** (`cloud_bidding_service.py`): busca simultânea no **PNCP Oficial** + **Portal de Compras Públicas** (`portaldecompraspublicas.com.br`) com rastreio explícito de origem (`source_portal`) na lista, planilha/Kanban e Dossiê A4 |
| **Empresa Participante & Cofre da Laura** | Empresa fixa no perfil | **Toggle Ativar/Desativar Empresa Participante** (`Empresas Participantes`): quando ativa, cruza atestados e certidões do **Cofre da Laura** no chat e no Dossiê A4; quando desativada, realiza busca neutra sem cruzamento |
| **Dossiê A4 (Desktop vs Mobile)** | Barra única com todos os botões | **Modo Desktop**: `Atualizar`, `Baixar PDF A4`, `Imprimir` e `WhatsApp` • **Modo Mobile (`< 840px`)**: barra limpa apenas com botão **Compartilhar** (envio direto via WhatsApp ou PDF A4 via `navigator.share`) |
| **Comercial, Vouchers & Checkout** | Links manuais | **Vouchers Promocionais (`/convite`)** com card dinâmico + cópia automática para WhatsApp, rastreio de resgates no Turso e **Checkout Asaas** com webhooks em produção |
| **Funil de E-mails (Resend)** | Sem automação de e-mail | **Pipeline de 5 Etapas** (`email_funnel_service.py` via `contato@prospect-on.com`): `D0`, `D+1`, `D+3`, `D+5` e `D+7` com template HTML responsivo, logomarca `Prospect-` e painel no `/admin` |
| **Telemetria & Sinal de Vida** | Métricas de Turso, Render e Cloudflare | **Painel `/admin` (Infra & Capacidade)** com **Sinal de Vida e Latência (ms)** de 6 APIs essenciais: **DeepSeek AI** (com saldo), **PNCP**, **Portal de Compras Públicas**, **BrasilAPI**, **Asaas** e **Resend** |
| **PWA & Experiência Visual** | Splash instantâneo | **Animação Orbital `ProspectLoader` (1,5s)**, botão de atualização forçada (`AppVersionButton` `v7.2.0`), menu `Config` unificado e sinalização `Em Breve` para módulos em refinamento |

---

## 2. Topologia de Nuvem (100% Operacional em Produção)

```mermaid
flowchart TD
    User["Usuário Web Desktop / App Mobile PWA + Conector Chrome (extension_pregao_connector/)"] -->|HTTPS prospect-on.com| CF["Cloudflare DNS + OpenNext Workers (Next.js Frontend)"]
    CF -->|/api/*| Render["Render Web Service (FastAPI Python 3.13 - prospect-on.onrender.com)"]
    Render -->|HTTPS LibSQL Pipeline| Turso["Turso Cloud (users, user_profiles, user_documents, vouchers, email_funnel_logs, bidding_searches, saved_opportunities)"]
    Render -->|HTTPS JSON + BytesIO PDF| PNCP["PNCP Oficial (pncp.gov.br) + Portal de Compras Públicas + Compras.gov"]
    Render -->|HTTPS JSON| DeepSeek["DeepSeek API (Hermes Factual + Hermes Jurídico + Laya)"]
    Render -->|HTTPS REST| Commerce["Asaas (Checkout + Webhooks) & Resend (Funil de E-mails)"]
    Render -->|In-Process| Engine["Laya + Viking RAG + OpenViking (viking://) + MCP v7.2.0-CLOUD"]
    Render -->|GET /api/admin/infra-telemetry| Telemetry["Platform APIs (Turso + Render + Cloudflare GraphQL + 6 APIs Health)"]
```

---

## 3. Persistência Multi-Tenant (`database.py`)
- `users`, `user_profiles`, `bidding_searches` (isolamento por `user_id` e `active_company_id`).
- `saved_opportunities`: inclui `source_portal` (`PNCP` | `Portal de Compras Públicas`), `pncp_url`, `pipeline_stage` (`ANALISANDO`, `HABILITACAO_OK`, `PROPOSTA_ENVIADA`, `EM_DISPUTA`, `GANHA`, `PERDIDA`), `bid_value` e `outcome_notes`.
- `user_documents`: cofre documental da Laura por `user_id`/`company_id` com cálculo automático de `validity_status` (`VALIDO`, `VENCE_EM_BREVE`, `VENCIDO`, `SEM_VALIDADE`).
- `vouchers` & `email_funnel_logs`: controle de convites promocionais (`/convite`) e histórico de disparos Resend.
