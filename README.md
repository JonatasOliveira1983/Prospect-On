# Prospect-On `v6.0.0-CLOUD`
### Plataforma Multi-Tenant de Inteligência em Licitações Públicas (PNCP), Dossiês A4 (Hermes + Laya) & CRM de Prospecção

Sistema em nuvem projetado para operar gratuitamente com arquitetura **Cloudflare Pages + Render + Turso (LibSQL Cloud)**, suportando **1.000+ usuários isolados** em **qualquer nicho de mercado** em todo o Brasil.

---

## Novidades da Versão `v6.0.0-CLOUD`

1. **Arquitetura Cloud Gratuita (Cloudflare + Render + Turso):**
   - **Frontend:** Next.js 16 + React 19 + Tailwind CSS (hospedagem Cloudflare Pages / Vercel).
   - **Backend:** FastAPI (Python 3.11+) leve no Render (`ENABLE_PLAYWRIGHT=false` em produção para operar dentro dos 512 MB de RAM).
   - **Banco de Dados:** **Turso (LibSQL Cloud)** via cliente HTTP nativo (`backend/src/utils/turso_client.py`) com fallback automático para SQLite local em desenvolvimento.
2. **Isolamento Multi-Tenant (`user_id`):**
   - Cadastro gratuito (`/api/auth/register`), login (`/api/auth/login`), perfil/personificação isolada (`user_profiles`), histórico de buscas (`bidding_searches`) e planilha de oportunidades (`saved_opportunities`) por conta.
3. **Busca Global PNCP em Tempo Real (Qualquer Nicho / Brasil Todo):**
   - Filtros por **Nicho / Palavra-chave**, **Estado (UF) ou Brasil Todo**, **Cidade / Município**, **Período (Data Inicial e Final)** e **Modalidade** (Pregão Eletrônico, Dispensa, Concorrência, Inexigibilidade).
   - Retorno imediato com **link oficial do Portal PNCP** e **links diretos de download do Edital e todos os Anexos**.
4. **Obscura Cloud + Laya + Hermes + Folha A4:**
   - Leitura de PDF oficial **em memória RAM (`BytesIO` + `pypdf`)** sem gravar arquivos no disco do servidor.
   - Auditoria multi-nicho da **Laya** cruzando o edital com o perfil/empresa do usuário e emissão de selo SHA-256.
   - Análise factual do **Hermes** (DeepSeek + fallback determinístico PNCP) e exportação em **Folha A4** (PDF A4, Impressão e WhatsApp) tanto do **Dossiê Individual** quanto da **Planilha Consolidada**.
5. **Painel ADM Mestre (`/admin`) & Modo Desktop / Modo Aplicativo (PWA):**
   - Controle geral de usuários, redefinição de senhas, exportação CSV, monitoramento de buscas e telemetria do sistema.
   - Alternância instantânea entre **Modo Desktop** e **Modo Aplicativo** (drawer retrátil + barra inferior + `manifest.json` PWA).

---

## Documentação Técnica Atualizada (`docs/`)

- [Arquitetura do Sistema v6.0.0-CLOUD](docs/ARQUITETURA_SISTEMA_V6.md)
- [Motor PNCP Cloud & Leitura em Memória](docs/PNCP_CLOUD_ENGINE.md)
- [Viking RAG & Pipeline MCP](docs/RAG_MCP_PIPELINE.md)
- [Motor OpenViking (`viking://`)](docs/OPENVIKING_ENGINE.md)
- [Guia de Fine-Tuning (Hermes & Laya Multi-Nicho)](docs/FINE_TUNING_GUIDE.md)
- [Padrão de Dossiê Base Forte](docs/PADRAO_DOSSIE_BASE_FORTE.md)

---

## Execução Local

### 1. Backend FastAPI
```bash
cd backend
python -m uvicorn api:app --host 0.0.0.0 --port 8002
```

### 2. Frontend Next.js
```bash
cd frontend
npm run build
npm run start
```
Acesse em `http://localhost:3000`.
