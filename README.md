# Prospect-On `v9.1.0-CLOUD`
### Plataforma Multi-Tenant de Inteligência em Licitações Públicas (PNCP), IA no Edital, Cofre Documental, Mercado, Sala de Disputa & Controle de Infraestrutura Cloud

Sistema em nuvem projetado para operar gratuitamente com arquitetura **Cloudflare (Workers/OpenNext + DNS `prospect-on.com`) + Render (`prospect-on.onrender.com`) + Turso (`prospect-on` LibSQL Cloud)**, suportando **1.000+ usuários isolados** em **qualquer nicho de mercado** em todo o Brasil, com painel administrativo de telemetria e capacidade em tempo real (`/admin`).

---

## Novidades da Versão `v9.1.0-CLOUD` (Nova Identidade Visual, Hero WebGL & Landing Editorial)

1. **Hero 3D Oceano de Partículas em WebGL Nativo (`frontend/components/OceanParticlesCanvas.tsx` + `EnterpriseHero.tsx`):**
   - Motor gráfico **WebGL puro na GPU (zero dependências externas)** em **2 passos sincronizados**:
     - **Passo 1 (`OCEAN`):** malha sólida líquida escura (~30% swells amplos com `domain-warp` + ~70% marolas finas) com brilho úmido Fresnel e **oclusão real via Z-buffer**.
     - **Passo 2 (`FOAM`):** partículas cintilantes com veios orgânicos (`fbmFoam`) em branco-pérola e halo vermelho Prospect-On nas cristas.
   - **Carrossel calmo de 5 frases em duas cores** (*"Vitória previsível."*, *"Navegue sem tempestades."*, *"Domine esse oceano."*, *"Habilitação blindada."*, *"Disputa sob controle."*) alternando a cada 6,5s com transição blur/fade e pausa no hover, sincronizado com os **4 pilares interativos na base** (`27 UFs`, `944`, `16+`, `100%`) que remodelam as ondas em tempo real.
2. **Nova Logomarca Toggle Switch "On" & Brand Kit Obsidiana (`frontend/components/ProspectLogo.tsx`):**
   - Emblema proprietário **Botão Toggle Switch "On"** unindo o ícone Power (`O`) e o `n` geométrico em pílula vermelha compacta, com 3 variantes (`full`, `icon` e `tile` 1:1 com **Fundo Obsidiana**).
   - Atualização completa dos SVGs oficiais (`app/icon.svg`, `public/logo-prospect-on.svg`, `public/logomarca-prospect-on*.svg`), favicons (`favicon.ico`, `16×16`, `32×32`), ícones PWA (`180×180`, `192×192`, `512×512`) e `manifest.json` (`?v=10`).
3. **Landing Page Editorial & Vitrine Harmonizada (`frontend/app/page.tsx` + `ToolsBrandCarousel.tsx`):**
   - Vitrine `#vitrine` harmonizada para obsidiana `#090A0E` + vermelho Prospect-On + CTA pílula branco.
   - Tipografia display unificada em `Plus Jakarta Sans`, espaçamento editorial amplo (`py-24 lg:py-32`), cabeçalhos centralizados por capítulo (`Ecossistema Ciclo 360º`, `Arquitetura Operacional`, `Suíte Legislativa & IA 2026`), grade de pontos arquitetônica sutil em `#recursos` e glow radial discreto em `#teste-gratis`.

---

## Histórico — Versão `v7.0.0-CLOUD` / `v7.1.0-CLOUD`

1. **Onda 1 — Core Operacional & IA no Edital:**
   - **Pergunte ao Edital** (`/api/bidding/ask-edital`): Q&A factual em memória RAM citando página oficial.
   - **Hermes Jurídico** (`/api/bidding/petitions`): minutas de Esclarecimento, Impugnação e Recurso (Lei nº 14.133/2021).
   - **Cofre de Certidões** (`/api/user/documents`): controle de validade cruzado automaticamente pela **Laya**.
   - **Kanban de Disputas, Meu Histórico & Boletim Diário** (`/api/bidding/my-history`, `/api/bidding/digest/run`).
2. **Onda 2 — Inteligência de Mercado & Dados Abertos:**
   - **Predição de Preços** (`/api/bidding/price-benchmark`), **Análise de Concorrentes & Contratos a Vencer** (`/api/bidding/market/competitors`) e **Consulta CATMAT/CATSER** (`/api/bidding/catalog/search`).
3. **Onda 3 — Sala de Disputa & Conector Client-Side:**
   - **Monitor de Chat do Pregão** (`/api/bidding/monitor/*`), **Robô Assistido com Trava Stop-Loss** (`/api/bidding/dispute/simulate`) e **Extensão Conector** (`extension_pregao_connector/`).
4. **Engenharia Reversa Local (REA):**
   - Repositório `morluto/rea` disponível em `tools/rea/`.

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

- [Arquitetura do Sistema v7.0.0-CLOUD](docs/ARQUITETURA_SISTEMA_V7.md)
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
