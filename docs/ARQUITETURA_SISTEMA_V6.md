# ARQUITETURA DE SISTEMA V6.0.0-CLOUD — PROSPECT-ON
**Plataforma Multi-Tenant de Inteligência em Licitações (PNCP), Dossiês A4 (Hermes + Laya), OpenViking (`viking://`), Viking RAG & MCP**

> Versão: `6.0.0-CLOUD` • Atualizado em: 2026-12-05

---

## 1. Evolução Arquitetural (`v5.0.0-PRO` -> `v6.0.0-CLOUD`)

| Camada | `v5.0.0-PRO` (Legado Local/Single) | **`v6.0.0-CLOUD` (Produção Gratuita Multi-Tenant)** |
| :--- | :--- | :--- |
| **Hospedagem Frontend** | Local / Railway | **Cloudflare Pages** (Next.js 16 + PWA `manifest.json` + Modo Desktop / App) |
| **Hospedagem Backend** | FastAPI + Playwright Chromium + `obscura.exe` | **Render Free** (FastAPI leve, `ENABLE_PLAYWRIGHT=false`, sem Chromium no servidor) |
| **Banco de Dados** | SQLite local único (sem `user_id` nas buscas) | **Turso (LibSQL Cloud)** via `turso_client.py` com isolamento por `user_id` |
| **Escopo de Nicho** | Fixo em Pintura & Telecom (Otto / Base Forte) | **Qualquer Nicho** via `user_profiles` (personificação por usuário) |
| **Coleta PNCP** | Scripts locais + gravação de PDFs no disco | **PNCP Cloud (`cloud_bidding_service.py`)** + links oficiais + leitura PDF em RAM (`BytesIO`) |
| **Dossiê A4** | Playwright headless no backend | **Folha A4 no Frontend (`CloudDossierA4Modal.tsx`)** com PDF (`jspdf`), Impressão e WhatsApp |
| **Administração** | Apenas `/usuarios` | **Painel ADM Mestre (`/admin`)** com telemetria, reset de senha, CSV e buscas globais |

---

## 2. Topologia de Nuvem (100% Gratuita)

```mermaid
flowchart TD
    User["Usuário Web Desktop / App PWA (Modo Desktop & Modo App)"] -->|HTTPS| CF["Cloudflare Pages (Next.js 16 Frontend)"]
    CF -->|/api/*| Render["Render Web Service (FastAPI Python 3.11+)"]
    Render -->|HTTPS LibSQL Pipeline| Turso["Turso Cloud (users, user_profiles, bidding_searches, saved_opportunities)"]
    Render -->|HTTPS JSON + BytesIO PDF| PNCP["Portal Nacional de Contratações Públicas (pncp.gov.br)"]
    Render -->|HTTPS JSON| DeepSeek["DeepSeek API (Agente Hermes)"]
    Render -->|Local / In-Process| Laya["Laya Multi-Nicho + Viking RAG (BM25) + OpenViking (viking://) + MCP"]
```

---

## 3. Isolamento Multi-Tenant no Turso Cloud

Implementado em `backend/src/utils/database.py` e `backend/src/utils/turso_client.py`:
- **`users`**: Cadastro gratuito (`POST /api/auth/register`), login (`POST /api/auth/login`) e roles (`user`, `admin`).
- **`user_profiles`**: Personificação isolada por `user_id` (`niche`, `company_name`, `cnpj`, `cnaes`, `target_ufs`, `target_cities`, `capacity_notes`, `min_margin`).
- **`bidding_searches`**: Histórico de pesquisas PNCP por `user_id` com filtros aplicados.
- **`saved_opportunities`**: Planilha individual de oportunidades salvas (`id = "{user_id}:{pncp_id}"`), incluindo `edital_links_json` (links oficiais PNCP + anexos) e `dossier_json` gerado pelo Hermes + Laya.

---

## 4. Segurança e Controle Administrativo (`/admin`)

- Todas as rotas multi-tenant exigem `X-User-Id` validado no backend (`_require_user_id`).
- Rotas `/api/admin/overview` e `/api/admin/users/{id}/password` validam `role == "admin"`.
- O frontend protege `/admin` e `/usuarios` no `SystemLayout` e alterna livremente entre **Modo Desktop** e **Modo Aplicativo** (drawer retrátil + barra inferior + `manifest.json` PWA).
