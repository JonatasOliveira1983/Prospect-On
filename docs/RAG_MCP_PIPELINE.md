# 🔌 GUIA TÉCNICO: VIKING RAG & MODEL CONTEXT PROTOCOL (MCP) PIPELINE
**Prospect-On Intelligence &bull; Versão 7.2.0-CLOUD**
*Sistema de Recuperação Factual ABNT + PNCP + Portal de Compras Públicas, Servidor MCP Padronizado (2024-11-05) e Context Loading em Camadas*

---

## 1. 📌 Visão Geral da Arquitetura RAG & MCP

O ecossistema **Prospect-On v7.2.0-CLOUD** implementa uma arquitetura híbrida de recuperação semântica e factual orientada a **engenharia predial e licitações públicas (Lei nº 14.133/2021)**, integrando busca unificada **PNCP + Portal de Compras Públicas**, cruzamento condicional com o **Cofre da Laura** (empresa participante ativa) e telemetria de APIs. Para eliminar qualquer risco de alucinação jurídica ou técnica em propostas de alto ticket, o sistema opera sobre dois pilares integrados:

1. **Viking RAG (Retrieval-Augmented Generation):** Motor de recuperação em camadas que combina busca textual lexical (Okapi BM25) com navegação determinística no sistema de arquivos virtual `viking://`. A cada resposta gerada, são anexadas citações canônicas de normas da ABNT, legislação de licitações e histórico de atas.
2. **Model Context Protocol (MCP) Server:** Servidor nativo compatível com a especificação internacional **Model Context Protocol (versão 2024-11-05)**, permitindo que LLMs locais e remotos invoquem ferramentas periciais, leiam recursos canônicos e executem fluxos de decisão automatizados via JSON-RPC.

---

## 2. 🔌 Especificação do Servidor MCP (`src/mcp/viking_mcp_server.py`)

O servidor MCP expõe as capacidades de inteligência do backend FastAPI (porta 8002) para qualquer cliente homologado (como o Antigravity IDE, Claude Code, Cursor ou agentes autônomos).

### 2.1. Endpoints de Integração no FastAPI

| Endpoint | Método | Descrição |
| :--- | :--- | :--- |
| `/api/mcp/status` | `GET` | Metadados do servidor, versão do protocolo e capabilities habilitadas |
| `/api/mcp/tools` | `GET` | Catálogo completo de ferramentas disponíveis com JSON Schema |
| `/api/mcp/call` | `POST` | Execução síncrona de uma ferramenta via payload JSON-RPC |
| `/api/viking/status` | `GET` | Telemetria do sistema OpenViking e subsistemas ativos |
| `/api/viking/tree` | `GET` | Estrutura em árvore de todos os nós virtuais `viking://` |
| `/api/viking/read` | `GET` | Leitura de recurso virtual em camadas (`uri` e `tier`) |
| `/api/viking/rag/query` | `POST` | Execução do Viking RAG contextual para geração de pareceres |

### 2.2. Metadados do Servidor (`GET /api/mcp/status`)

```json
{
  "name": "prospectone-viking-mcp",
  "version": "7.2.0-CLOUD",
  "protocol_version": "2024-11-05",
  "capabilities": {
    "tools": true,
    "resources": true,
    "prompts": true,
    "logging": true
  },
  "description": "Servidor MCP Prospect-On v7.2.0-CLOUD — Inteligência Unificada PNCP + Portal de Compras Públicas, Lei 14.133/2021, Cofre da Laura, Predição de Preços, Stop-Loss, RAG Factual, Funil Resend e Telemetria Cloud."
}
```

### 2.3. Catálogo de Ferramentas (MCP Tools)

#### 1. `generate_executive_pdf`
* **Descrição:** Gera o Dossiê Técnico Oficial em PDF de 9 folhas A4 com selo criptográfico SHA-256 e dados auditados (Zero Mock Data).
* **Schema:**
  ```json
  {
    "type": "object",
    "properties": {
      "lead_id": {
        "type": "string",
        "description": "ID ou slug único da oportunidade no banco de dados"
      }
    },
    "required": ["lead_id"]
  }
  ```

#### 2. `rag_engineering_search`
* **Descrição:** Executa busca factual via BM25 Okapi em normas ABNT (NBR 5674, NBR 16280, NR-35) e manuais de engenharia predial sem alucinação.
* **Schema:**
  ```json
  {
    "type": "object",
    "properties": {
      "query": { "type": "string", "description": "Pergunta ou termo de engenharia predial" },
      "top_k": { "type": "integer", "description": "Limite de trechos a retornar", "default": 3 }
    },
    "required": ["query"]
  }
  ```

#### 3. `laya_classify`
* **Descrição:** Classifica em CPU (<1ms) a intenção de uma mensagem do operador (buscar lead, consultar norma, gerar PDF, dúvida técnica).
* **Schema:**
  ```json
  {
    "type": "object",
    "properties": {
      "message": { "type": "string", "description": "Mensagem ou comando do usuário" }
    },
    "required": ["message"]
  }
  ```

#### 4. `search_real_leads`
* **Descrição:** Consulta certames e condomínios reais georreferenciados no banco SQLite oficial (`data/prospecton.db`).
* **Schema:**
  ```json
  {
    "type": "object",
    "properties": {
      "query": { "type": "string", "description": "Termo de busca, cidade ou órgão contratante" },
      "limit": { "type": "integer", "description": "Limite de resultados", "default": 5 }
    },
    "required": ["query"]
  }
  ```

#### 5. `openviking_ls`
* **Descrição:** Lista nós e pastas virtuais no namespace `viking://`.
* **Schema:**
  ```json
  {
    "type": "object",
    "properties": {
      "path": { "type": "string", "description": "Caminho virtual (ex: 'viking://resources/normas/')" }
    },
    "required": ["path"]
  }
  ```

#### 6. `openviking_read`
* **Descrição:** Lê o conteúdo contextual de um nó virtual respeitando o orçamento de tokens da camada selecionada (`L0`, `L1` ou `L2`).
* **Schema:**
  ```json
  {
    "type": "object",
    "properties": {
      "uri": { "type": "string", "description": "URI do recurso virtual (ex: 'viking://resources/normas/nbr-5674')" },
      "tier": { "type": "string", "enum": ["L0", "L1", "L2"], "default": "L1" }
    },
    "required": ["uri"]
  }
  ```

#### 7. `openviking_rag_query`
* **Descrição:** Executa a síntese de parecer técnico comercial para suporte a fechamento de contratos de alta rentabilidade.
* **Schema:**
  ```json
  {
    "type": "object",
    "properties": {
      "question": { "type": "string", "description": "Pergunta ou dúvida técnica do operador" },
      "condo_key": { "type": "string", "description": "Chave da oportunidade ou condomínio (opcional)" },
      "tier": { "type": "string", "enum": ["L0", "L1", "L2"], "default": "L1" }
    },
    "required": ["question"]
  }
  ```

#### 8. `openviking_commit_memory`
* **Descrição:** Persiste atas de conselho, objeções levantadas pelo síndico ou pregoeiro no diretório permanente `data/openviking/user/memories/`.
* **Schema:**
  ```json
  {
    "type": "object",
    "properties": {
      "condo_key": { "type": "string", "description": "Identificador único da oportunidade" },
      "memory_data": { "type": "object", "description": "Dados estruturados de feedback e interação" }
    },
    "required": ["condo_key", "memory_data"]
  }
  ```

---

## 3. 📚 Viking RAG: Mecanismo de Recuperação Híbrida

O motor `VikingRAGService` opera através de uma esteira determinística em 5 etapas:

```mermaid
sequenceDiagram
    autonumber
    actor Operador as Operador / Agente LLM
    participant API as FastAPI Gateway
    participant RAG as VikingRAGService
    participant VFS as OpenViking Virtual FS (viking://)
    participant BM25 as RAGService (Okapi BM25)
    participant Memory as User Memories Store

    Operador->>API: POST /api/viking/rag/query
    API->>RAG: query(question, entity_key, tier="L1")
    RAG->>RAG: Resolução de Entidade (Condomínio / Órgão Público)
    RAG->>VFS: Ler Dossiê da Entidade (viking://resources/.../key)
    RAG->>VFS: Ler Normas ABNT Incidentes (NBR 5674 / 16280 / NR-35)
    RAG->>BM25: Busca lexical por termos específicos da pergunta
    RAG->>Memory: Carregar histórico de memórias da entidade
    RAG->>RAG: Sintetizar Parecer Estruturado com Citações Canônicas
    RAG-->>API: Resposta JSON (answer, citations, tier, metadata)
    API-->>Operador: Retorno de Alta Precisão (Zero Alucinação)
```

### 3.1. Orçamento e Granularidade em Camadas (Tiered Context Loading)

Para conciliar a economia de tokens com a profundidade pericial exigida em certames públicos, a leitura do conhecimento se dá em 3 níveis:

| Camada | Volume Médio | Finalidade | Tempo Resposta |
| :--- | :--- | :--- | :--- |
| **L0 (Resumo)** | `< 100 tokens` | Filtros rápidos em tabelas, dashboards e verificação de SLA | `< 2 ms` |
| **L1 (Tático)** | `~1.500 tokens` | Apoio a reuniões de fechamento, CRM, respostas para WhatsApp e chat com síndico | `< 15 ms` |
| **L2 (Profundo)** | `5.000 a 15.000 tokens` | Elaboração de propostas completas, laudo de ancoragem, memoriais descritivos | `< 50 ms` |

---

## 4. 🏛️ Bases Canônicas de Conhecimento

As seguintes bases de conhecimento estão permanentemente compiladas na memória do sistema:

1. **ABNT NBR 5674 (Manutenção de Edificações):**
   - Ciclo obrigatório de 5 anos para inspeção e repintura de fachadas.
   - Responsabilidade pessoal do síndico (Artigo 1.348, V do Código Civil).
   - Tipologia de patologias: eflorescência, carbonatação do concreto e desplacamento de pastilhas.

2. **ABNT NBR 16280 (Reforma em Edificações):**
   - Exigência prévia de Plano Formal de Reforma e emissão de ART/CREA por engenheiro civil habilitado.
   - Proibição de contratação de mão de obra informal sem cobertura de responsabilidade técnica.

3. **Normas Regulamentadoras NR-35 e NR-18:**
   - Trabalho em altura e operação de balancins elétricos suspensos.
   - Linha de vida independente, trava-quedas, ponto de ancoragem ensaiado e Atestado de Saúde Ocupacional (ASO) específico para altura.

4. **Lei Federal nº 14.133/2021 (Nova Lei de Licitações):**
   - Regimes de execução (Empreitada por Preço Unitário e Global).
   - Critérios de julgamento (Menor Preço Global).
   - Regras de dispensa e exigibilidade de Certidão de Acervo Técnico (CAT).

---

## 5. 🚀 Exemplo Prático de Invocação via cURL

```bash
# Executar consulta pericial ao Viking RAG
curl -X POST "http://localhost:8002/api/viking/rag/query" \
     -H "Content-Type: application/json" \
     -d '{
       "query": "Qual a fundamentação jurídica para convencer o síndico a aprovar a repintura da fachada agora?",
       "condo_key": "alphaclub",
       "tier": "L1"
     }'
```

```bash
# Invocar ferramenta MCP via POST
curl -X POST "http://localhost:8002/api/mcp/call" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "generate_executive_pdf",
       "arguments": {
         "lead_id": "05587823000189-1-000116/2026"
       }
     }'
```

---

*ProspectOne Intelligence &bull; Viking RAG & MCP Pipeline Documentation v5.0.0-PRO*


---

## Atualização `v6.0.0-CLOUD` — RAG, MCP & Multi-Tenancy no Turso

Na versão `v6.0.0-CLOUD`, o pipeline **Viking RAG + MCP** passa a coexistir com a camada multi-tenant em nuvem (**Turso LibSQL** + **PNCP Cloud**):
- **Contexto Isolado por Usuário:** As preferências, nicho, empresa e atestados de cada usuário em `user_profiles` alimentam os prompts factuais do **Hermes** e a auditoria da **Laya** sem vazamento de contexto entre contas.
- **Prova de Origem em Memória:** Além dos chunks ABNT locais do `rag_service.py` (Okapi BM25), o `cloud_bidding_service.py` realiza extração em memória (`BytesIO` + `pypdf`) diretamente dos PDFs oficiais do PNCP, citando página e URL de origem no Dossiê A4.
- **Compatibilidade MCP:** Os endpoints `/api/mcp/*` e `/api/v1/mcp/*` permanecem ativos no FastAPI para agentes externos.


---

## Atualização `v7.0.0-CLOUD` — Novas Ferramentas MCP & RAG Jurídico
- **Versão MCP:** `7.0.0-CLOUD` (`backend/src/mcp/viking_mcp_server.py`).
- **Novas Tools Expostas:**
  - `check_document_vault(user_id)`: consulta certidões e status de validade do Cofre Documental.
  - `bid_strategy_simulate(...)`: calcula próximo lance seguro respeitando trava Stop-Loss.
  - `pncp_price_statistics(values, estimated_value)`: média, mediana, mínimo e máximo com tratamento de outliers.
- **Novo Recurso MCP & RAG:** `viking://resources/normas/lei-14133` integrado ao `VikingRAGService` para consultas de licitação, prazos de impugnação/recurso e habilitação.
