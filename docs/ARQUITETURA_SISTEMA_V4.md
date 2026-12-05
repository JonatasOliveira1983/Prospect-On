# 🏛️ ARQUITETURA DE SISTEMA V4.0.0-PRO — OTTO PINTURAS
**Plataforma de Inteligência Predial, Mineração de Demandas Verticais de Alto Ticket, OpenViking Context Database, Viking RAG & Model Context Protocol (MCP)**

---

## 1. 📌 Visão Geral & Atualização de Versão

A versão **v4.0.0-PRO** consolida a evolução do sistema Otto Pinturas para um ecossistema de inteligência comercial e técnica de padrão institucional. O sistema migrou de uma abordagem puramente relacional para uma **arquitetura de contexto em sistema de arquivos virtual (`viking://`)**, impulsionada pelo framework **OpenViking**, integração formal com o **Model Context Protocol (MCP)** e motor de recuperação semântica **Viking RAG**.

| Atributo | Versão Anterior (v3.2.0) | Nova Versão (v4.0.0-PRO) |
| :--- | :--- | :--- |
| **Arquitetura de Contexto** | Prompts planos e tabelas isoladas | **OpenViking Virtual Filesystem (`viking://`)** |
| **Camadas de Contexto** | Dados únicos sem hierarquia | **Carregamento em 3 Camadas: L0 (Resumo), L1 (Tático), L2 (Dossiê Profundo)** |
| **Motor RAG** | Inexistente / Busca textual simples | **Viking RAG Híbrido com Citações e Pareceres ABNT NBR 5674 / NR-35** |
| **Protocolo de Agentes** | APIs REST proprietárias | **Servidor MCP Padronizado (Tools, Resources e Prompts)** |
| **Fotos de Fachada** | URLs genéricas de banco de imagens | **Imagens Reais Baixadas Localmente em `/static/vistorias/` (100% Torres)** |
| **Precisão Cartográfica** | Snapping impreciso em logradouros fundos | **Coordenadas calibradas na portaria + Street View 360° sem desvios** |
| **Gestão de Frescor** | Sem visibilidade de prazo do síndico | **Controle de SLA, Solicitante Oficial e Janela de Cotação de 3 Propostas** |

---

## 2. 🏗️ Diagrama Geral de Arquitetura

```mermaid
flowchart TD
    subgraph Frontend["🖥️ FRONTEND (Next.js 16 + React 19 + Tailwind)"]
        UI_Cockpit["Cockpit Executivo & Métricas"]
        UI_Demandas["Painel Demandas Reais de Fachadas"]
        UI_CRM["Modal CRM & Dossiê do Condomínio"]
        UI_Viking["OpenViking RAG Copilot Widget"]
    end

    subgraph Backend["⚡ BACKEND (FastAPI + Python 3.12)"]
        API_Gateway["FastAPI Gateway (/api)"]
        
        subgraph OpenVikingCore["🧠 MOTOR OPENVIKING (viking://)"]
            VFS["viking:// Virtual Hierarchical Filesystem"]
            L0["Camada L0: Resumo Executivo (<100 tokens)"]
            L1["Camada L1: Dossiê Estruturado (~1.5k tokens)"]
            L2["Camada L2: Especificação de Engenharia Completa"]
            VFS --> L0
            VFS --> L1
            VFS --> L2
        end

        subgraph RAGCore["📚 VIKING RAG SERVICE"]
            RAG_Engine["Motor de Recuperação Híbrida"]
            Normas_KB["Base ABNT: NBR 5674 | NBR 16280 | NR-35"]
            Playbooks_KB["Playbooks Comerciais: Contorno de Objeções"]
            RAG_Engine --> Normas_KB
            RAG_Engine --> Playbooks_KB
            RAG_Engine --> VFS
        end

        subgraph MCPServer["🔌 MODEL CONTEXT PROTOCOL (MCP)"]
            MCP_Tools["MCP Tools: openviking_ls | read | rag_query | get_condo_dossier"]
            MCP_Resources["MCP Resources: viking://resources/normas/ | condos/"]
            MCP_Prompts["MCP Prompts: parecer_nbr_5674 | pitch_fechamento"]
        end

        subgraph MiningEnrichment["🕵️ MINERAÇÃO & OBSCURA STEALTH"]
            Miner["PrivateDemandMiner (CoteiBem / oHub / A.G.E.)"]
            Enricher["CondoEnricherService (Idade, CNPJ, Síndico, SLA)"]
            AssetDownloader["AssetDownloader (Fotos de Fachadas Reais)"]
        end

        subgraph Storage["💾 PERSISTÊNCIA LOCAL & ESTÁTICA"]
            DB_SQLite["SQLite / PostgreSQL (prospecton.db)"]
            Static_Vistorias["/static/vistorias/*.jpg (Fotos Reais)"]
            OpenViking_Memories["/data/openviking/user/memories/ (Memória Evolutiva)"]
        end
    end

    UI_Demandas --> API_Gateway
    UI_CRM --> API_Gateway
    UI_Viking --> API_Gateway

    API_Gateway --> OpenVikingCore
    API_Gateway --> RAGCore
    API_Gateway --> MCPServer
    API_Gateway --> MiningEnrichment

    MiningEnrichment --> DB_SQLite
    MiningEnrichment --> Static_Vistorias
    OpenVikingCore --> OpenViking_Memories
```

---

## 3. 🧠 Sistema de Arquivos Virtual OpenViking (`viking://`)

O **OpenViking** estrutura o conhecimento operacional e pericial da Otto Pinturas em um sistema de diretórios navegável por intenção:

```
viking://
├── resources/
│   ├── normas/
│   │   ├── nbr-5674          # ABNT NBR 5674: Ciclo quinquenal obrigatório & Art. 1.348 CC
│   │   ├── nbr-16280         # ABNT NBR 16280: Plano de reforma predial & ART obrigatória
│   │   ├── nr-35             # NR-35 / NR-18: Trabalho em balancins suspensos & linhas de vida
│   │   └── leis-fachadas     # Leis municipais (Lei 441/2001 Santos, Lei 10.518/88 SP)
│   ├── condos/
│   │   ├── alphaclub/        # Alpha Club Residencial (Barueri)
│   │   ├── lido/             # Edifício Lido Gonzaga (Santos)
│   │   ├── aquarius/         # Aquarius Tower (São José dos Campos)
│   │   ├── tiffany/          # Tiffany Residence (São Paulo / Jardins)
│   │   ├── goldenoffice/     # Edifício E-Tower (Vila Olímpia / SP)
│   │   └── ...               # Demais condomínios mapeados
│   └── playbooks/
│       ├── gatilho-sindico   # Argumentação contra pedreiros autônomos sem ART
│       └── fechamento-comissao# Pitch para aprovação de fundo de obras em assembleia
├── user/
│   └── memories/
│       └── {condo_key}.json  # Memória persistente de interações, objeções e atas de conselho
└── system/
    └── metadata              # Versão 4.0.0-PRO, capacidades e status dos subsistemas
```

### 3.1. Carregamento em Camadas (Tiered Context Loading)
* **L0 (~100 tokens):** Identificação ultra-rápida para filtragem e listagem em dashboards (Nome, torres, andares, ciclo NBR).
* **L1 (~1.500 tokens):** Dossiê tático utilizado no CRM e pelo VikingRAG (CNPJ, fundação, síndico, escopo técnico, argumento de venda, SLA e foto local).
* **L2 (Documento Completo):** Especificação completa de engenharia, memorial descritivo, laudo pericial preliminar, histórico de cotações e minuta de contrato de comissão.

---

## 4. 📚 Viking RAG (Retrieval-Augmented Generation)

O serviço de RAG da Otto Pinturas atua como um **Copiloto Pericial** para o vendedor:
1. **Identificação da Entidade:** O vendedor abre o CRM ou faz uma pergunta em linguagem natural sobre o condomínio.
2. **Coleta Contextual:** O motor recupera automaticamente a camada L1 do condomínio (`viking://resources/condos/{key}`), as normas regulamentadoras pertinentes (`viking://resources/normas/nbr-5674`, `nr-35`) e os playbooks de contorno de objeções.
3. **Síntese de Parecer:** É gerado um parecer técnico embasado juridicamente, pronto para ser copiado e enviado ao síndico por WhatsApp ou anexado à proposta comercial.

### Exemplo de Resposta do Viking RAG:
```markdown
### 🛡️ Parecer Técnico & Estratégia de Fechamento (Viking RAG)
**Edificação Analisada:** Condomínio Edifício Lido Gonzaga
**Interlocutor:** Dra. Cláudia Vasconcellos (Síndica Geral)
**Conformidade Regulatória:** Ciclo Crítico de Maresia — Pastilhas Descolando (28 anos)

1. Argumentação Legal Obrigatória (ABNT NBR 5674 & Art. 1.348 do Código Civil):
A repintura e conservação de fachadas deve ser executada a cada 5 anos. Conforme a Lei Municipal de Santos (Lei 441/2001), o síndico responde pessoalmente por danos a pedestres e veículos em caso de queda de revestimento.

2. Requisitos Técnicos Inegociáveis (NR-35):
Toda equipe da Otto Pinturas possui ASO apto para trabalho em altura, linhas de vida com laudo de ensaio e seguro de responsabilidade civil de R$ 500.000.

📌 Recursos Consultados no Sistema OpenViking:
- viking://resources/condos/lido (Camada L1)
- viking://resources/normas/nbr-5674 (Camada L1)
- viking://resources/normas/nr-35 (Camada L1)
```

---

## 5. 🔌 Especificação do Servidor MCP (Model Context Protocol)

O servidor MCP padroniza as ferramentas para consumo por agentes autônomos internos e modelos de linguagem externos:

### 5.1. Ferramentas (Tools)
* `openviking_ls(path)`: Lista pastas e nós virtuais no sistema `viking://`.
* `openviking_read(uri, tier)`: Lê recursos em camadas L0, L1 ou L2.
* `openviking_rag_query(query, condo_key, tier)`: Consulta o Viking RAG com cruzamento de normas e histórico.
* `openviking_get_condo_dossier(condo_name_or_key)`: Retorna o dossiê pericial do condomínio.
* `openviking_commit_memory(condo_key, feedback_data)`: Persiste histórico de reuniões de conselho e feedbacks.

### 5.2. Recursos (Resources)
* `viking://resources/normas/nbr-5674`: Documento canônico da ABNT sobre manutenção periódica.
* `viking://resources/normas/nbr-16280`: Requisitos para reformas estruturais em condomínios.
* `viking://resources/normas/nr-35`: Segurança do trabalho em andaimes suspensos e fachadas.

### 5.3. Endpoints de Integração no FastAPI
* `GET /api/viking/status`: Healthcheck e telemetria do sistema OpenViking.
* `GET /api/viking/tree`: Estrutura hierárquica do sistema de arquivos virtual.
* `GET /api/viking/read?uri={uri}&tier={tier}`: Leitura em camadas.
* `POST /api/viking/rag/query`: Entrada de perguntas para o Viking RAG.
* `GET /api/mcp/status`: Metadados compatíveis com o protocolo MCP.
* `GET /api/mcp/tools`: Catálogo de ferramentas MCP.
* `POST /api/mcp/call`: Execução de ferramentas MCP via JSON-RPC.

---

## 6. 📸 Pipeline de Ativos Visuais e Cartografia

* **Armazenamento de Fotos:** Salvas localmente em `backend/static/vistorias/`.
* **Zero Mock:** 100% dos condomínios exibem fotos autênticas de edifícios verticais e torres residenciais, sem imagens de casas térreas ou interiores.
* **Calibração de Satélite e Street View:** Coordenadas ajustadas na frente da guarita principal do condomínio, evitando qualquer desvio de câmera para estabelecimentos vizinhos.

---

## 7. 🚀 Conclusão

Com a versão **v4.0.0-PRO**, o sistema Otto Pinturas passa a contar com uma infraestrutura de IA corporativa com rastreabilidade, context loading eficiente, embasamento legal automatizado pela ABNT e compatibilidade com o ecossistema de agentes MCP.
