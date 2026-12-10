# Arquitetura, Performance e Memória — Prospect-On v8

Este documento registra a arquitetura atual de produção e desenvolvimento do **Prospect-On**, as otimizações de latência aplicadas no backend/frontend e a integração do **Codebase Memory Graph** com a **Memória Operacional Viva** no Painel Master Admin (`/admin`).

---

## 1. Camadas da Arquitetura

| Camada | Tecnologia | Localização | Papel Atual |
| :--- | :--- | :--- | :--- |
| **Frontend Web** | Next.js (App Router) + Tailwind | `frontend/` | Centro de Comando (`/painel`), Workspace PNCP/Kanban, Dossiê A4, Cofre Laura e Painel Admin (`/admin`). |
| **Gateway Rust** | Rust + Axum | `backend-rust/` | Gateway de alta performance (LGPD, proxy, rate-limit e cache) pronto para deploy Docker multi-stage. |
| **API Core** | Python FastAPI (`uvicorn`) | `backend/api.py` | Orquestração dos agentes IA (`Argos`, `Dr. Li`, `Laura`, `Atlas`), SSE streaming do Oráculo, PDFs e rotas administrativas. |
| **Banco de Dados** | Turso Cloud (LibSQL HTTP Pipeline) | `backend/src/utils/turso_client.py` | Persistência multi-tenant (usuários, empresas, certidões, oportunidades salvas, dossiês, vouchers e memórias). |
| **Portais & IA** | PNCP, Portal de Compras, IBGE, DeepSeek, Resend, Asaas | Serviços externos | Captação real de editais, malha geográfica oficial do Brasil (27 UFs), raciocínio jurídico e notificações. |

> **Nota sobre Rust em produção:** O serviço atual no Render executa `uvicorn api:app` (Python). O código do `backend-rust/` está versionado e testado para ser ativado na frente do FastAPI via Docker multi-stage quando desejado.

---

## 2. Otimizações de Performance (De 7–8s para Sub-Segundo)

Para eliminar a lentidão percebida no `/admin` e tornar a navegação entre telas imediata:

1. **Pool HTTP Keep-Alive Compartilhado no Turso (`backend/src/utils/turso_client.py`):**
   - Antes: cada conexão abria um novo `httpx.Client()` e encerrava o socket ao final, repetindo o handshake TLS Brasil ↔ Turso Cloud dezenas de vezes por tela.
   - Agora: todas as instâncias de `TursoConnection` compartilham um único pool `httpx.Client` Keep-Alive (`max_keepalive_connections=20`, `max_connections=40`, `keepalive_expiry=60s`).

2. **Eliminação de Queries N+1 + Batch Pipeline (`backend/src/utils/database.py`):**
   - Antes: `get_admin_overview()` executava 5 `COUNT(*)` separados + 2 queries por usuário dentro de um loop `for` (~25–30 round-trips HTTP sequenciais).
   - Agora: as contagens foram consolidadas em 3 queries agregadas com `LEFT JOIN ... GROUP BY user_id` enviadas em **1 único `POST /v2/pipeline`** via `conn.execute_batch(...)`.

3. **Cache TTL em RAM no Backend (`backend/api.py`):**
   - `/api/admin/overview` (TTL 20s), `/api/admin/infra-telemetry` (TTL 30s) e `/api/admin/architecture-memory` (TTL 30s) servem respostas em **< 20 ms** em cache hit, com invalidação automática em qualquer mutação administrativa (criar/alterar usuário, resetar senha, criar/alternar/excluir voucher) ou via `?force=true`.

4. **Carregamento Sob Demanda + SWR Cache 0ms no Frontend (`frontend/lib/swrCache.ts`):**
   - `/painel` e `/admin` hidratam instantaneamente (0 ms) a partir do cache SWR (`memCache` + `sessionStorage`) e revalidam silenciosamente em segundo plano.
   - As abas pesadas do `/admin` (`Infra & Capacidade`, `Memória & Arquitetura`, `Funil de E-mails`) agora carregam sob demanda ao serem selecionadas, em vez de competir com a abertura inicial da página.

---

## 3. Memória & Arquitetura no Painel Admin (`/admin` → aba "Memória & Arquitetura")

A nova aba unifica duas visões complementares alimentadas por `GET /api/admin/architecture-memory` (`backend/src/utils/architecture_memory.py`):

1. **Codebase Memory Graph (Grafo Estrutural do Código):**
   - Snapshot estrutural gerado a partir dos módulos reais do repositório (`codebase_memory_snapshot.json`), mapeando nós por camada (`Frontend`, `Rust Gateway`, `FastAPI Core`, `Agentes IA`, `Turso Cloud`, `Portais Externos`), arestas (`HTTP_CALLS`, `CALLS`, `READS_WRITES`, `USES_AI`), funções-chave e métricas reais (rotas FastAPI, arquivos e linhas indexadas).
   - Visualizador SVG interativo nativo (`frontend/components/AdminMemoryGraphPanel.tsx`) com filtro por camada, busca por símbolo/módulo e inspetor lateral de impacto (*"Quem chama"* e *"O que chama"*).

2. **Memória Operacional Viva (Turso Cloud):**
   - Contadores em tempo real (`user_trial_memories`, `user_activity_logs`, `saved_opportunities`, `user_companies`) e feed cronológico das memórias mais recentes gravadas pela operação dos agentes.
