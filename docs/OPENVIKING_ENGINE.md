# 🧠 GUIA TÉCNICO: MOTOR OPENVIKING & PIPELINE DE INGESTÃO CRAWLER
**Prospect-On Intelligence &bull; Versão 7.2.0-CLOUD**
*Sistema de Arquivos Virtual Hierárquico (`viking://`), Carregamento em Camadas (L0/L1/L2) e Coletor Unificado PNCP + Portal de Compras Públicas*

---

## 1. 📌 O Paradigma OpenViking (`viking://`)

O **OpenViking** é a camada central de gerenciamento contextual da **ProspectOne**, inspirada no paradigma de sistemas de arquivos contextuais virtuais de alta eficiência.

Em sistemas convencionais de inteligência artificial aplicados a negócios, informações críticas (como especificações de editais, normas regulatórias da ABNT, fotos de vistorias e históricos de negociação) costumam ser armazenadas de forma dispersa em bancos SQL, pastas soltas ou prompts gigantescos. Isso gera **alto custo de tokens, lentidão de inferência e alucinações**.

O OpenViking resolve esse problema estruturando todo o conhecimento sob um **namespace virtual unificado (`viking://`)**, permitindo que tanto operadores humanos quanto agentes autônomos naveguem, leiam e injetem dados de acordo com a precisão exigida pela tarefa.

---

## 2. 🌳 Árvore de Diretórios Virtuais (`viking://`)

```
viking://
├── resources/
│   ├── normas/
│   │   ├── nbr-5674/              # Gestão da manutenção predial e ciclo quinquenal
│   │   ├── nbr-16280/             # Normas de reformas em áreas comuns e exigência de ART
│   │   ├── nr-35/                 # Trabalho em altura, balancins suspensos e laudos de ancoragem
│   │   ├── lei-14133/             # Nova Lei de Licitações e Contratos Administrativos
│   │   └── leis-fachadas/         # Legislação municipal de autovistoria predial (SP, Santos, RJ)
│   ├── licitacoes/
│   │   ├── {processo_pncp}/       # Dados consolidados PNCP + Portal de Compras Públicas (Edital, TR, Planilhas)
│   │   └── ...
│   ├── condos/
│   │   ├── alphaclub/             # Alpha Club Residencial (Barueri)
│   │   ├── lido/                  # Edifício Lido Gonzaga (Santos)
│   │   ├── aquarius/              # Aquarius Tower (São José dos Campos)
│   │   ├── tiffany/               # Tiffany Residence (São Paulo / Jardins)
│   │   └── ...                    # Demais condomínios mapeados com fotos reais
│   └── playbooks/
│       ├── gatilho-sindico/       # Argumentação contra mão de obra informal sem ART
│       ├── fechamento-comissao/   # Aprovação de fundos de obras e taxas extras em A.G.E.
│       └── defesa-licitacao/      # Minutas prontas para impugnação e pedidos de esclarecimento
├── user/
│   └── memories/
│       └── {entity_key}.json      # Memória persistente de interações, atas e feedbacks
└── system/
    └── metadata                   # Versão 7.2.0-CLOUD, status dos nós, 6 APIs Health e telemetria
```

---

## 3. 🎯 Carregamento em Camadas (Tiered Context Loading)

O OpenViking estabelece uma política estrita de três camadas de contexto, controlando o tráfego de dados para modelos de linguagem:

```mermaid
flowchart LR
    A["Requisição do Agente / UI"] --> B{"Nível de Contexto"}
    B -->|"L0 (<100 tokens)"| C["Camada L0: Triagem & Filtro Rápido"]
    B -->|"L1 (~1.5k tokens)"| D["Camada L1: Suporte Comercial & RAG"]
    B -->|"L2 (Doc Completo)"| E["Camada L2: Engenharia Forense & Minuta"]

    C --> F["Listagens de Tabelas, KPIs do Cockpit, Alertas de SLA"]
    D --> G["Síntese de Propostas, CRM, WhatsApp com Síndico"]
    E --> H["Dossiê 9 Folhas, Planilha SINAPI, Contestação Judicial"]
```

### 3.1. Especificação das Camadas

* **Camada L0 (Ultra-Concisa — `< 100 tokens`):**
  - Contém unicamente os dados vitais para indexação: Nome da entidade, valor de referência, data-limite de envio, tipo de contratação e enquadramento regulatório.
  - *Tempo de recuperação:* `< 2 ms`.

* **Camada L1 (Tática Estruturada — `~1.500 tokens`):**
  - Contém o resumo executivo, dados cadastrais (CNPJ, fundação, síndico/pregoeiro), síntese orçamentária dos principais itens, riscos de sinistro e argumentos-chave de venda.
  - *Tempo de recuperação:* `< 15 ms`.

* **Camada L2 (Pericial Completa — `Documento Integral`):**
  - Contém a totalidade do memorial descritivo, tabela de composição de custos SINAPI, histórico completo de atas de assembleia, memorial de cálculo de BDI e texto integral das normas regulamentadoras.
  - *Tempo de recuperação:* `< 50 ms`.

---

## 4. 🕷️ Pipeline de Coleta e Ingestão OpenViking Crawler

O pipeline de dados do sistema ProspectOne opera de forma contínua através de dois motores de mineração:

```mermaid
flowchart TD
    subgraph ScrapingCore["🕷️ MOTORES DE CAPTURA & INGESTÃO"]
        Rust_Obscura["obscura.exe (Rust Stealth Engine)"]
        PNCP_Scraper["cloud_bidding_service.py (PNCP + Portal de Compras Públicas)"]
    end

    subgraph DefenseBypass["🛡️ CAMADA DE CONTORNO ANTI-BOT"]
        CDP_Server["Chrome DevTools Protocol (Port 9222)"]
        StealthFlags["--stealth | --allow-private-network"]
        AntiFingerprint["Rotação de User-Agents, Canvas & WebGL Spoofing"]
    end

    subgraph DataNormalization["⚙️ PROCESSAMENTO & NORMALIZAÇÃO"]
        TR_Extractor["Extrator de Termo de Referência & Edital"]
        SINAPI_Normalizer["Normalizador de Preços & Quantitativos"]
        DomainRouter["Classificador de Domínio (Pintura vs Telecom/Elétrica)"]
    end

    subgraph OpenVikingNodes["💾 PERSISTÊNCIA EM viking://"]
        DB_Insert["Inserção em backend/data/prospecton.db"]
        Cache_Edital["Armazenamento de PDFs em data/edital_cache/"]
        VFS_Sync["Atualização dos nós virtuais viking://resources/"]
    end

    Rust_Obscura --> CDP_Server
    CDP_Server --> StealthFlags
    StealthFlags --> AntiFingerprint
    AntiFingerprint --> TR_Extractor

    PNCP_Scraper --> TR_Extractor
    TR_Extractor --> SINAPI_Normalizer
    SINAPI_Normalizer --> DomainRouter
    DomainRouter --> DB_Insert
    DomainRouter --> Cache_Edital
    DB_Insert --> VFS_Sync
```

### 4.1. Motor Obscura em Rust (`tools/obscura/obscura.exe`)
* Desenvolvido para atuar onde requisições HTTP comuns falham devido a bloqueios de WAF (Cloudflare, Akamai, PerimeterX).
* O binário inicializa um servidor CDP (Chrome DevTools Protocol) na porta local `9222` operando em modo invisível (*stealth*), garantindo que capturas de telas e extrações de HTML reflitam a renderização real de navegadores humanos.

### 4.2. Ingestor PNCP (`src/engine/real_demands_collector.py`)
* Monitora as publicações de compras públicas de obras civis e serviços de engenharia predial no Portal Nacional de Contratações Públicas.
* Extrai metadados completos:
  - Número de controle PNCP
  - CNPJ e denominação oficial do órgão contratante
  - Modalidade da contratação (Dispensa Eletrônica, Pregão Eletrônico, Concorrência)
  - Valor total estimado e planilha de itens unitários
  - URLs de download dos cadernos de edital e anexos técnicos

---

## 5. 💾 Persistência de Memórias do Usuário (`viking://user/memories/`)

O OpenViking possui uma camada evolutiva de persistência localizada em:
`backend/data/openviking/user/memories/{entity_key}.json`

Quando um operador insere feedbacks em uma negociação (por exemplo: *"O síndico solicitou incluir lavagem prévia por hidrojateamento antes do emassamento"*), essa informação é salva de forma atômica no arquivo JSON correspondente.

Na próxima consulta ao Viking RAG ou ao gerar um novo Dossiê, essa memória é recuperada automaticamente e anexada às diretrizes da proposta, impedindo a repetição de erros ou perda de alinhamentos comerciais.

---

*ProspectOne Intelligence &bull; OpenViking Context Engine Documentation v5.0.0-PRO*


---

## 8. 🧪 PROTOCOLO OPENVIKING: DECODIFICAÇÃO QUÍMICA & DEFESA DE SIMILARIDADE (FOLHA 9)
`viking://rules/compliance/decodificacao_quimica_tintas.md`

### 8.1 Diagnóstico do Direcionamento Velado por Parâmetros Químicos
Quando a Administração Pública licita fornecimento de tintas ou materiais de pintura predial, o **Artigo 41 da Lei nº 14.133/2021** veda expressamente a indicação de marca comercial.
Para burlar essa vedação e favorecer fornecedores habituais, os órgãos transcrevem grandezas físico-químicas microscópicas da FISPQ ou Boletim Técnico da marca de preferência (ex: *Suvinil, Coral, Sherwin-Williams ou Vedacit*):
1. **Viscosidade Krebs-Stormer (KU) e Sólidos (%):** Fixação de janelas ultra-estreitas (ex: viscosidade 74 a 82 KU; sólidos em peso 52 a 62%).
2. **Polímeros e Resinas:** Discriminação de formulação química proprietária (resina alquídica de média viscosidade, emulsão acrílica estirenada com coalescentes específicos).
3. **Compostos Orgânicos Voláteis (VOC):** Limites restritivos de voláteis (ex: VOC ≤ 14 g/L).

### 8.2 Blindagem Jurídica e Operacional (Art. 42 da Lei 14.133/21)
O OpenViking estabelece como regra gravada em pedra:
* **Exigência de Faixas da ABNT:** A NBR 11.702 e NBR 15.079 da ABNT/ABRAFATI não impõem pontos fixos, mas sim classes de desempenho (Standard / Premium, lavabilidade, cobertura e rendimento).
* **Direito à Similaridade Equivalente:** Pelo Art. 42, § 1º da Lei 14.133/21 e Súmula 29 do TCU, a Administração é obrigada a aceitar qualquer marca que comprove equivalência técnica através de **Boletim Técnico Oficial** e **FISPQ** assinados por Responsável Técnico Químico (CRQ).
* **Ação Imediata da Base Forte:** Solicitar prévia e obrigatoriamente do distribuidor conveniado os PDFs do Boletim Técnico e FISPQ das marcas ofertadas para junção imediata no chat da sessão pública caso haja qualquer tentativa de desclassificação.


---

## Atualização `v6.0.0-CLOUD` — OpenViking na Nuvem (Render + Turso)

Na versão `v6.0.0-CLOUD`:
- **Modo Cloud Leve (`ENABLE_PLAYWRIGHT=false`):** O carregamento do `OpenVikingEngine` (`viking://`) mantém a base hierárquica L0/L1/L2 de normas e playbooks em memória sem depender do binário local `obscura.exe` (Windows-only).
- **Memória Persistente Multi-Usuário:** A persistência de buscas e oportunidades de cada usuário foi elevada para o **Turso Cloud** (`user_profiles`, `bidding_searches`, `saved_opportunities`), garantindo que nenhum dado seja perdido em reinícios efêmeros do Render Free.


---

## Atualização `v7.0.0-CLOUD` — Expansão `viking://`
- Adicionado nó `viking://resources/normas/lei-14133` com camadas **L0**, **L1** e **L2** cobrindo Arts. 9º, 28, 55 §1º, 62-70, 74, 75, 164, 165 e 174 da Lei nº 14.133/2021.
- `tree()` atualizado para reportar versão `7.0.0-CLOUD`.
