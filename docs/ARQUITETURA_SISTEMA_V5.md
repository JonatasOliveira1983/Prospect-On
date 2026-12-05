# 🏛️ ARQUITETURA DE SISTEMA V5.0.0-PRO — PROSPECTONE & OTTO PINTURAS
**Plataforma Soberana de Inteligência Predial, Mineração de Licitações Públicas (PNCP), Tri-Agent Autonomous Engine, OpenViking Context Database (`viking://`), Viking RAG & Model Context Protocol (MCP)**

---

## 1. 📌 Visão Geral & Marco da Versão 5.0.0-PRO

A versão **v5.0.0-PRO** marca o amadurecimento institucional definitivo do ecossistema **ProspectOne / Otto Pinturas**. O sistema superou a camada puramente informativa para se tornar uma **plataforma autônoma de inteligência regulatória, pericial e de engenharia reversa de licitações públicas e contratos de alto ticket**.

O grande avanço da versão 5.0.0 reside na operacionalização integrada do ecossistema **Tri-Agent**, no isolamento criptográfico anti-contaminação cruzada auditado pelo motor **Laya Sovereign Auditor**, na geração dinâmica de dossiês executivos de 9 folhas A4 em conformidade estrita com a **Lei 14.133/2021** e normas **ABNT (NBR 5674, NBR 16280, NR-35)**, e no suporte nativo ao **Model Context Protocol (MCP)** com sistema de arquivos hierárquico virtual **OpenViking (`viking://`)**.

### Tabela Comparativa de Evolução

| Componente | v3.x (Legado) | v4.0.0-PRO | **v5.0.0-PRO (Atual)** |
| :--- | :--- | :--- | :--- |
| **Arquitetura de Agentes** | Script único monolítico | Agentes reativos desacoplados | **Tri-Agent Soberano: Obscura (Coleta) + Hermes (Engenharia/Preço) + Laya (Auditoria/Veto)** |
| **Integridade de Dados** | Mock tolerado para testes | Zero Mock Data em condomínios | **Zero Mock Data Universal + Veto Criptográfico Zero Contaminação Cruzada (Pureza 100%)** |
| **Dossiê Executivo** | PDF de 1 página sintético | Dossiê de 3 páginas simplificado | **Dossiê Oficial Forense de 9 Páginas A4 com DRE em 3 Cenários, BDI 24.87% e Selo SHA-256** |
| **Context Filesystem** | Inexistente (prompts soltos) | OpenViking inicial (`viking://`) | **OpenViking v5.0 com Carregamento em Camadas (L0/L1/L2) + Memórias Persistentes** |
| **Protocolo de IA (MCP)** | APIs proprietárias REST | MCP Server beta (Tools) | **MCP Server 2024-11-05 Completo (Tools, Resources, Prompts e Invocação JSON-RPC)** |
| **Engenharia Reversa** | Estimativa média por m² | Regras heurísticas de BDI | **Composição Paramétrica SINAPI/SICRO, DRE de 3 Cenários (Agressivo, Alvo, Máximo)** |
| **Pipeline de Coleta** | Scraping básico sem bypass | Obscura CDP isolado | **OpenViking Crawler + Obscura Rust Native (CDP Stealth 9222) + PNCP API Oficial** |
| **Auditoria Regulatória** | Manual | Verificação visual | **Laya Sovereign Auditor v5.0 com barreira de domínio (Pintura vs Telecom/Elétrica)** |

---

## 2. 🏗️ Topologia Arquitetural Geral

```mermaid
flowchart TD
    subgraph ClientLayer["🖥️ CAMADA DE APRESENTAÇÃO & CLIENTES EXTERNOS"]
        NextJS["Next.js 16 + React 19 + Tailwind Cockpit"]
        AgentsExt["Agentes Externos / LLMs via Model Context Protocol (MCP)"]
        CLI["Antigravity CLI / Shell Operacional"]
    end

    subgraph APIGateway["⚡ GATEWAY FASTAPI (Port 8002)"]
        FastAPI_Core["FastAPI 0.115+ Gateway"]
        AuthMiddleware["CORS, Rate-Limiting & Audit Headers"]
        Endpoint_Viking["/api/viking/* (Tree, Read L0/L1/L2, Status)"]
        Endpoint_MCP["/api/mcp/* (Status, Tools Catalog, JSON-RPC Call)"]
        Endpoint_Leads["/api/leads & /api/leads_quentes"]
        Endpoint_Dossier["/api/edital/download-pdf-dossier & /api/edital/generate-dossier"]
        Endpoint_Mine["/api/mine (Disparo Assíncrono PNCP)"]
    end

    subgraph TriAgentEngine["🤖 ECOSSISTEMA TRI-AGENT SOBERANO"]
        subgraph ObscuraAgent["🕷️ Agente OBSCURA (Stealth & PNCP)"]
            Obscura_Rust["obscura.exe (Rust CDP Port 9222)"]
            PNCP_Collector["real_demands_collector.py (PNCP API Oficial)"]
            Cache_Edital["Edital & Anexo Caching (/data/edital_cache/)"]
        end

        subgraph HermesAgent["📐 Agente HERMES (Engenharia & Preços)"]
            Hermes_Reverse["Engenharia Reversa de Escopo & Quantitativos"]
            Hermes_SINAPI["Composição Paramétrica SINAPI & BDI 24.87%"]
            Hermes_DRE["DRE de 3 Cenários (Agressivo 18%, Alvo 25%, Teto 32%)"]
            Hermes_Docs["bidding_documents_engine.py (Pacote Jurídico Completo)"]
        end

        subgraph LayaAgent["🛡️ Agente LAYA (Auditor Soberano & Veto)"]
            Laya_Router["laya_router.py (Classificador de Intenção CPU <1ms)"]
            Laya_CrossAudit["Veto de Contaminação Cruzada (Pintura vs Telecom)"]
            Laya_FormatAudit["Auditor de 9 Páginas A4 & Selos Criptográficos"]
        end
    end

    subgraph OpenVikingStorage["🧠 MOTOR OPENVIKING & BASE CONTEXTUAL (viking://)"]
        VFS["OpenViking Virtual Filesystem"]
        VFS_Normas["viking://resources/normas/ (NBR 5674, NBR 16280, NR-35)"]
        VFS_Condos["viking://resources/condos/{key} (L0, L1, L2)"]
        VFS_Licitacoes["viking://resources/licitacoes/{id} (L0, L1, L2)"]
        VFS_Playbooks["viking://resources/playbooks/ (Gatilhos de Síndico e A.G.E.)"]
        VFS_Memories["viking://user/memories/ (Persistência Evolutiva de Interações)"]
        Viking_RAG["VikingRAGService (Busca Híbrida BM25 + Citations Estruturadas)"]
    end

    subgraph PersistenceLayer["💾 CAMADA DE DADOS & ARQUIVOS LOCAIS"]
        DB_SQLite["backend/data/prospecton.db (SQLite WAL Mode)"]
        PDF_Cache["backend/data/edital_cache/*.pdf (Dossiês 9 Páginas)"]
        Static_Vistorias["backend/static/vistorias/ (Fotos Reais de Fachadas)"]
    end

    ClientLayer --> FastAPI_Core
    FastAPI_Core --> Endpoint_Viking
    FastAPI_Core --> Endpoint_MCP
    FastAPI_Core --> Endpoint_Leads
    FastAPI_Core --> Endpoint_Dossier
    FastAPI_Core --> Endpoint_Mine

    Endpoint_Mine --> ObscuraAgent
    Endpoint_Dossier --> HermesAgent
    Endpoint_Dossier --> LayaAgent
    Endpoint_MCP --> OpenVikingStorage

    ObscuraAgent --> DB_SQLite
    ObscuraAgent --> Cache_Edital
    HermesAgent --> OpenVikingStorage
    LayaAgent --> HermesAgent
    HermesAgent --> PDF_Cache

    OpenVikingStorage --> DB_SQLite
    OpenVikingStorage --> Static_Vistorias
```

---

## 3. 🤖 O Ecossistema Tri-Agent Soberano

A inteligência da plataforma ProspectOne v5.0.0-PRO opera fundamentada na especialização de três agentes coordenados:

### 3.1. Agente Obscura (Coleta Factual & Ingestão PNCP)
* **Binário Base:** `tools/obscura/obscura.exe` (Rust nativo de alta performance com interface CDP em `127.0.0.1:9222`).
* **Finalidade:** Bypass de restrições anti-bot (Cloudflare, Akamai, captchas comportamentais) em portais estaduais/municipais (BEC-SP, Compras.gov.br) e consumo direto da API REST pública do **Portal Nacional de Contratações Públicas (PNCP)**.
* **Saída:** Objetos estruturados gravados em `backend/data/prospecton.db` com extração direta de Termos de Referência, Editais e Anexos em cache local.

### 3.2. Agente Hermes (Engenharia de Custos, SINAPI & Estratégia de Lance)
* **Módulos:** `pricing.py`, `bidding_documents_engine.py`, `opportunity_pdf_engine.py`.
* **Finalidade:** 
  1. Desmembrar o escopo de cada certame em itens unitários fidedignos com quantitativos e custos de referência.
  2. Aplicar BDI analítico padronizado de **24,87%** (conforme acórdãos do TCU para serviços de engenharia e manutenção predial).
  3. Calcular o **DRE Gerencial em 3 Cenários Competitivos**:
     - *Cenário Agressivo:* Margem líquida de ~18%, desconto de 15% a 20% para arrematação de alta concorrência.
     - *Cenário Alvo (Recomendado):* Margem líquida de ~25%, proposta balanceada com alta rentabilidade.
     - *Cenário Teto:* Margem líquida de ~30-32%, limite orçamentário do órgão sem deságio expressivo.
  4. Produzir a minuta contratual, carta de apresentação e declarações de habilitação.

### 3.3. Agente Laya Sovereign Auditor (Auditoria de Domínio & Veto Zero)
* **Módulos:** `laya_auditor.py`, `laya_router.py`, `opportunity_pdf_engine.py`.
* **Diretriz Soberana:** **Pureza de Domínio 100% — Veto a qualquer contaminação cruzada**.
* **Mecanismos de Bloqueio:**
  - *Barreira Semântica:* Oportunidades de **Pintura Predial / Civil** são expressamente impedidas de conter qualquer termo de Telecomunicações/Fibra/Redes (e.g. *patch panel, fusão de fibra, UTP Cat6, switches*).
  - *Barreira Reversa:* Oportunidades de **Telecom / Elétrica** não podem receber itens de pintura acrílica, impermeabilização de fachadas ou lavagem por hidrojateamento.
  - *Verificação em Tempo de Execução:* Se o gerador de PDF tentar renderizar um template estático residual, o pipeline de renderização é interceptado, emitindo alerta e regenerando o documento com base nas variáveis dinâmicas fidedignas do certame.

---

## 4. 📄 Motor de Dossiês Executivos de 9 Folhas A4 (`opportunity_pdf_engine.py`)

O gerador de dossiês v5.0.0-PRO produz cadernos técnicos estruturados no padrão internacional A4, desenhados para apresentação formal a conselhos, secretarias municipais e pregoeiros.

### Estrutura das 9 Folhas Canônicas:

```
CADERNO EXECUTIVO PROSPECTONE (9 FOLHAS A4)
├── Folha 1: Emissão Oficial, Dados PNCP, Prazos de Envio, Síntese do Objeto e Habilitação
├── Folha 2: Condições Trabalhistas (CLT), Enquadramento CREA/CAT, Endereço e Síntese Orçamentária
├── Folha 3: Análise Forense de Riscos, Matriz de Julgamento, Impugnações e Parecer ProspectOne
├── Folha 4: Relação Territorial de Imóveis Beneficiados (Lotes, Secretarias e Prédios Públicos)
├── Folha 5: Diretrizes de Execução, Logística Operacional, NR-10/NR-35 e Cronograma
├── Folha 6: Engenharia Reversa de Custos (Desdobramento SINAPI: Materiais, Mão de Obra e BDI)
├── Folha 7: DRE Gerencial de 3 Cenários (Agressivo, Alvo e Teto) com Lucro Líquido Projetado
├── Folha 8: Estratégias Contratuais, Garantia de Proposta, Seguros e Mitigação de Glosas
└── Folha 9: Blindagem Jurídica, Checklist de Habilitação e Assinatura de Responsabilidade
```

### Características Técnicas de Emissão:
* **Renderização:** HTML5 + CSS Paged Media (`@page { size: A4 portrait; margin: 0; }`) compilado via Playwright / Chromium headless com viewport exata de 794x1123 pixels por página.
* **Selo Criptográfico SHA-256:** Cada documento recebe um hash SHA-256 gerado a partir do seu conteúdo JSON bruto antes da compilação visual.
* **Totalmente Dinâmico:** Folhas 1 a 9 utilizam strings formatadas em Python a partir dos dados do lead no banco de dados SQLite (`data/prospecton.db`), eliminando textos fixos hardcoded.

---

## 5. 🧠 Arquitetura OpenViking Virtual Filesystem (`viking://`)

O **OpenViking** desacopla o armazenamento físico do consumo semântico de contexto por modelos de linguagem, organizando a informação em um sistema de nós hierárquicos:

```
viking://
├── resources/
│   ├── normas/
│   │   ├── nbr-5674            # ABNT NBR 5674: Gestão da manutenção predial e ciclo quinquenal
│   │   ├── nbr-16280           # ABNT NBR 16280: Plano de reforma e exigência de ART
│   │   ├── nr-35               # NR-35 / NR-18: Trabalho em altura, balancins e linhas de vida
│   │   ├── lei-14133           # Lei 14.133/2021: Nova Lei de Licitações e Contratos Administrativos
│   │   └── leis-fachadas       # Legislação municipal de autovistoria predial (SP, Santos, RJ)
│   ├── licitacoes/
│   │   ├── {processo_id}/      # Oportunidade minerada com dados do PNCP (L0, L1, L2)
│   │   └── ...
│   ├── condos/
│   │   ├── alphaclub/          # Dossiê de condomínio residencial privado
│   │   ├── lido/               # Edifício Lido Gonzaga
│   │   └── ...
│   └── playbooks/
│       ├── gatilho-sindico     # Playbook contra pedreiros autônomos sem ART e responsabilidade civil
│       ├── fechamento-comissao # Estratégia de aprovação de fundos de obras em assembleias
│       └── defesa-licitacao    # Modelos de impugnação contra exigências ilegais de CAT
├── user/
│   └── memories/
│       └── {entity_key}.json   # Histórico evolutivo de propostas, contatos e objeções
└── system/
    └── metadata                # Telemetria, versão 5.0.0-PRO e catálogo de ferramentas
```

### Carregamento de Contexto em Camadas (Tiered Context Loading):
* **L0 — Resumo Executivo (<100 tokens):** Identificação ultra-rápida de metadados, valores de referência e data de abertura. Utilizado em tabelas de monitoramento e loops de triagem.
* **L1 — Dossiê Tático (~1.500 tokens):** Contexto completo para suporte à venda e RAG (dados cadastrais, síntese de escopo, riscos críticos, argumentos regulatórios e DRE resumido).
* **L2 — Especificação de Engenharia Completa (Documento Integral):** Planilha orçamentária item a item, memorial descritivo, cláusulas do edital e parâmetros completos de sinistro.

---

## 6. 🔌 Model Context Protocol (MCP) Standard Server

A ProspectOne v5.0.0-PRO implementa nativamente a especificação do **Model Context Protocol (MCP)** versão `2024-11-05`, permitindo que agentes de qualquer ecossistema (Claude Code, Gemini CLI, Cursor, Antigravity) interajam diretamente com o backend:

### Catálogo de Ferramentas (MCP Tools):
1. `generate_executive_pdf`: Gera o Dossiê Técnico Oficial em PDF de 9 folhas com selo SHA-256 e pureza 100%.
2. `rag_engineering_search`: Realiza busca factual híbrida (BM25 Okapi) em normas ABNT e manuais de engenharia.
3. `laya_classify`: Classificador em CPU (<1ms) para direcionamento de intenções sem custo de LLM.
4. `search_real_leads`: Consulta leads e certames no banco SQLite auditado.
5. `openviking_ls`: Navega em diretórios virtuais do esquema `viking://`.
6. `openviking_read`: Lê dados de nós em camadas L0, L1 ou L2.
7. `openviking_rag_query`: Executa RAG contextual com cruzamento de normas e playbooks.
8. `openviking_commit_memory`: Salva feedback e atas de negociação na memória persistente.

---

## 7. 💾 Camada de Persistência e Infraestrutura de Dados

* **Banco Principal:** `backend/data/prospecton.db` (SQLite operando em modo WAL — *Write-Ahead Logging* para concorrência de leitura e escrita sem locks).
* **Tabelas Centrais:**
  - `leads`: Oportunidades brutas e enriquecidas mineradas via PNCP e setor privado.
  - `leads_quentes`: Oportunidades aprovadas pela triagem executiva para disputa imediata.
  - `edital_cache`: Metadados e arquivos de editais baixados e auditados.
* **Diretório de Cache:**
  - `backend/data/edital_cache/`: PDFs originais e dossiês de 9 folhas gerados.
  - `backend/static/vistorias/`: Fotografias reais geolocalizadas de fachadas e prédios públicos.
  - `backend/data/openviking/user/memories/`: JSONs de memórias do operador.

---

## 8. 🛡️ Segurança, Compliance & Zero Alucinação

1. **Princípio Zero Mock Data:** Todas as oportunidades contêm dados fiscais verídicos (CNPJ do contratante, ID PNCP, número de processo e publicação no Diário Oficial).
2. **Isolamento de Processos:** Servidor FastAPI isolado na porta 8002; motor de renderização executado em instâncias isoladas com limites de timeout.
3. **Imutabilidade Forense:** Cada Dossiê emitido é congelado com timestamp, versão do auditor (LAYA v5.0) e hash criptográfico, servindo como documento comprobatório para departamentos jurídicos e diretorias.

---

## 9. 🏛️ Repositório Físico de Auditoria Forense & Protocolo Inviolável

A versão **v5.0.0-PRO** padronizou a gestão física de certames no diretório corporativo:
`C:\Users\jonat\Desktop\Oportunidades\Auditadas`

### 9.1 Segregação Arquitetural de Pastas
O diretório é estritamente particionado em duas divisões operacionais:
* `📁 PINTURA/`: Oportunidades puras de pintura predial, lavagem, tratamento de trincas e impermeabilização (CNAE 4330-4/04).
* `📁 TELECOM-ELÉTRICA/`: Oportunidades puras de cabeamento estruturado, infraestrutura de redes e TIC (CNAEs 4321-5/00 e 6190-6/01).

### 9.2 As 5 Cláusulas Pétreas do Protocolo Inviolável
1. **Cláusula 1 — Tempo Hábil & Disputa Estritamente Futura:** Apenas editais com data de disputa futura (`data_disputa > hoje`) e intervalo mínimo de preparação documental (7 a 30 dias corridos) são admitidos.
2. **Cláusula 2 — Caderno Oficial Prévio Obrigatório:** Proibida a emissão de qualquer dossiê sem a presença do arquivo autêntico original do pregoeiro (`02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf`) baixado diretamente do PNCP.
3. **Cláusula 3 — Pureza de Domínio:** Expurgadas licitações de asseio/limpeza terceirizada ("auxiliar de limpeza") e compras de materiais isolados.
4. **Cláusula 4 — Habilitação Blindada sem CREA/CAT:** Embasamento obrigatório na jurisprudência vinculante:
   - **STJ REsp 1.722.957/SP:** Pintura predial como serviço comum não privativo de engenharia.
   - **TCU Acórdão 2.898/2012 - Plenário:** Ilegalidade de CAT de engenheiro que restrinja ampla concorrência.
   - **TCESP Súmula 23:** Comprovação de capacitação técnico-operacional limitada à pessoa jurídica (PJ).
5. **Cláusula 5 — Engenharia Financeira & Preservação de Caixa:**
   - **Folha 7 do Dossiê:** DRE gerencial completa em 3 cenários de lances (Teto, Alvo, Piso Stop-Loss).
   - **Folha 8 do Dossiê:** Estudo do Seguro-Garantia (*Performance Bond* 5% da obra - Art. 96 Lei 14.133/21) evitando imobilização de capital de giro + Declaração de Conhecimento do Local (Art. 67).

Consulte os documentos normativos:
- [Protocolo Inviolável de Auditoria](file:///C:/Users/jonat/Desktop/Oportunidades/Auditadas/PROTOCOLO_INVIOLAVEL_DE_AUDITORIA.md)
- [Índice Geral de Oportunidades Auditadas](file:///C:/Users/jonat/Desktop/Oportunidades/Auditadas/INDICE_GERAL_OPORTUNIDADES_AUDITADAS.md)
- [Guia Operacional de Licitações](file:///C:/Users/jonat/Desktop/Sistemas%202026/12%20-OttoPinturas-main/docs/GUIA_OPERACIONAL_LICITACOES_AUDITADAS.md)

---

*ProspectOne Intelligence &bull; Documento Técnico de Arquitetura Institucional v5.0.0-PRO*
