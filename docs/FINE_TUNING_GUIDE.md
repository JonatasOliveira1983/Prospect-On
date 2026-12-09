# 🔬 GUIA DE FINE-TUNING & ALINHAMENTO DE MODELOS SOBERANOS
**Prospect-On Intelligence &bull; Versão 7.2.0-CLOUD**
*Especialização de Modelos de Linguagem para Licitações Públicas (PNCP + Portal de Compras Públicas, Lei 14.133/2021), Q&A Factual em Edital, Petições Jurídicas, Predição de Preços e Auditoria Documental (Oráculo: Hermes + Laya + Dr. Li)*

---

## 1. 📌 Objetivo Estratégico do Fine-Tuning

Modelos de linguagem genéricos de uso comercial (como GPT-4o, Claude 3.5 Sonnet ou Gemini 1.5 Pro) possuem grande capacidade de raciocínio geral, porém apresentam **três vulnerabilidades críticas** quando operam em licitações públicas de engenharia e contratos condominiais de alto ticket:

1. **Alucinação de Índices Econômicos:** Tendência a inventar taxas de BDI genéricas (ex: 15% ou 20%) em desacordo com as faixas homologadas pelos acórdãos do Tribunal de Contas da União (TCU).
2. **Contaminação Cruzada de Escopo:** Emissão de itens de redes de dados e telecomunicações em contratos de reforma de fachada, ou inserção de pintura látex em certames de alta tensão elétrica.
3. **Imprecisão Terminológica e Jurídica:** Confusão entre atestados de capacidade técnico-operacional da empresa e atestados técnico-profissionais (CAT do engenheiro), levando à inabilitação jurídica precoce do concorrente.

O pipeline de **Fine-Tuning & Alinhamento Soberano** da ProspectOne tem por objetivo calibrar pesos e instruções de modelos abertos (e.g. *DeepSeek-R1-Distill-Llama-8B*, *Llama-3.3-70B*, *Qwen-2.5-Coder-32B*) para gerar dois agentes hiperespecializados:

* **Agente Hermes (Especialista em Engenharia Reversa & DRE de 3 Cenários)**
* **Agente Laya (Auditor Soberano de Pureza de Domínio & Veto Zero)**

---

## 2. 🗂️ Construção & Curadoria do Dataset de Treinamento

O dataset proprietário da ProspectOne é estruturado em três eixos complementares:

```mermaid
flowchart TD
    subgraph DataSources["📚 FONTES DE DADOS BRUTOS"]
        PNCP["Editais & Termos de Referência PNCP + Portal de Compras Públicas (2024-2026)"]
        SINAPI["Tabelas Oficiais SINAPI / SICRO (CEF / DNIT)"]
        ABNT["Normas ABNT (NBR 5674, NBR 16280, NR-35, NR-10)"]
        AcordaosTCU["Súmulas e Acórdãos do TCU sobre BDI e Exigências Ilegais"]
    end

    subgraph ProcessingPipeline["⚙️ PIPELINE DE CURADORIA & SÍNTESE"]
        Text_Cleaner["Sanitizador de Textos & OCR Denoising"]
        Anonymizer["Remoção de PII e Dados Sigilosos de Proponentes"]
        Adversarial_Gen["Gerador Adversarial de Casos de Contaminação Cruzada"]
        Format_Mapper["Mapeador para Formato de Treinamento (ChatML / Alpaca)"]
    end

    subgraph SplitDatasets["🎯 DATASETS ESPECIALIZADOS RESULTANTES"]
        DS_Hermes["Dataset Hermes: 25.000 pares (Escopo -> DRE 3 Cenários + BDI)"]
        DS_Laya["Dataset Laya: 15.000 pares (Dossiê -> Auditoria de Domínio & Veto)"]
    end

    PNCP --> Text_Cleaner
    SINAPI --> Text_Cleaner
    ABNT --> Text_Cleaner
    AcordaosTCU --> Text_Cleaner

    Text_Cleaner --> Anonymizer
    Anonymizer --> Adversarial_Gen
    Adversarial_Gen --> Format_Mapper

    Format_Mapper --> DS_Hermes
    Format_Mapper --> DS_Laya
```

### 2.1. Dataset Hermes: Engenharia Reversa & BDI 24,87%
Cada exemplo do dataset Hermes treina o modelo a receber uma descrição bruta de edital e devolver um JSON estritamente validado com o desdobramento orçamentário e a formação de preço competitivo:

```json
{
  "messages": [
    {
      "role": "system",
      "content": "Você é o Agente Hermes, especialista em engenharia de custos para licitações de obras e serviços de engenharia predial. Calcule os quantitativos, decomposição SINAPI, aplicação de BDI de 24,87% e simulação de 3 cenários de DRE (Agressivo, Alvo e Teto)."
    },
    {
      "role": "user",
      "content": "Edital PNCP: Reforma de fachada com recuperação de pastilhas e pintura acrílica em 3 edifícios municipais. Área estimada: 4.800m². Orçamento de referência: R$ 420.000,00."
    },
    {
      "role": "assistant",
      "content": "{\n  \"dominio\": \"Pintura Predial\",\n  \"composicao_sinapi\": [\n    {\"item\": \"01\", \"desc\": \"Lavagem de fachada com hidrojateamento de alta pressão\", \"unid\": \"m²\", \"qtd\": 4800, \"unit\": 8.50, \"total\": 40800.00},\n    {\"item\": \"02\", \"desc\": \"Recuperação de reboco com argamassa polimérica anti-trinca\", \"unid\": \"m²\", \"qtd\": 720, \"unit\": 45.00, \"total\": 32400.00},\n    {\"item\": \"03\", \"desc\": \"Aplicação de fundo preparador e pintura elastomérica em 2 demãos\", \"unid\": \"m²\", \"qtd\": 4800, \"unit\": 38.00, \"total\": 182400.00}\n  ],\n  \"bdi_percentual\": 24.87,\n  \"dre_3_cenarios\": {\n    \"agressivo\": {\"desconto\": \"18%\", \"valor_venda\": 344400.00, \"margem_liquida\": \"16.5%\"},\n    \"alvo\": {\"desconto\": \"10%\", \"valor_venda\": 378000.00, \"margem_liquida\": \"23.2%\"},\n    \"teto\": {\"desconto\": \"0%\", \"valor_venda\": 420000.00, \"margem_liquida\": \"30.8%\"}\n  }\n}"
    }
  ]
}
```

### 2.2. Dataset Laya: Veto Soberano à Contaminação Cruzada
O dataset Laya é composto prioritariamente por **exemplos adversariais**. Inserem-se armadilhas deliberadas de contaminação cruzada (e.g. tentar colocar *fusão de fibra óptica* em certame de pintura de teatro) para que o modelo aprenda a aplicar o veto imediato:

```json
{
  "messages": [
    {
      "role": "system",
      "content": "Você é o Agente Laya Sovereign Auditor. Sua função é auditar relatórios técnicos e impedir com veto total (Zero Tolerância) qualquer indício de contaminação cruzada entre domínios operacionais."
    },
    {
      "role": "user",
      "content": "AUDITAR: Proposta de Pintura Predial para o Cine Santana contendo o item 'Instalação de rack 19 polegadas com cabeamento Cat6'."
    },
    {
      "role": "assistant",
      "content": "{\n  \"status\": \"VETADO\",\n  \"motivo\": \"CONTAMINAÇÃO CRUZADA DETECTADA\",\n  \"detalhe\": \"O item 'Instalação de rack 19 polegadas com cabeamento Cat6' pertence ao domínio de Telecomunicações & Redes e é incompatível com o objeto homologado de Pintura Predial e Restauração de Fachada.\",\n  \"acao_corretiva\": \"Excluir itens de telecomunicações e substituir pela composição exclusiva de pintura e restauração civil.\"\n}"
    }
  ]
}
```

---

## 3. ⚙️ Metodologia & Hiperparâmetros de Treinamento

Para maximizar a eficiência computacional, utiliza-se a técnica **QLoRA (Quantized Low-Rank Adaptation)** com matrizes em 4-bit (NormalFloat4 via BitsAndBytes):

### 3.1. Configuração dos Módulos LoRA (PEFT)
* **Base Model:** `deepseek-ai/DeepSeek-R1-Distill-Llama-8B` ou `meta-llama/Llama-3.3-70B-Instruct`
* **LoRA Rank ($r$):** 64
* **LoRA Alpha ($\alpha$):** 128
* **Target Modules:** `["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`
* **LoRA Dropout:** 0.05
* **Bias:** `"none"`

### 3.2. Hiperparâmetros de Otimização
* **Otimizador:** AdamW 8-bit (`paged_adamw_8bit`)
* **Taxa de Aprendizado ($lr$):** $2 \times 10^{-4}$ com decaimento cosseno (*cosine learning rate scheduler*)
* **Warmup Ratio:** 0.05
* **Batch Size Efetivo:** 32 (Micro-batch size 4 $\times$ Gradient Accumulation Steps 8)
* **Comprimento de Contexto ($seq\_len$):** 8.192 tokens
* **Épocas:** 3 épocas completas
* **Weight Decay:** 0.01

---

## 4. 📈 Métricas de Avaliação & Benchmark Forense

O modelo final só é promovido para produção no backend ProspectOne se atingir pontuação máxima nos três benchmarks obrigatórios:

| Métrica de Benchmark | Critério de Aceitação | Resultado Obtido v5.0 |
| :--- | :--- | :--- |
| **Taxa de Contaminação Cruzada (Laya)** | **0,00% (Tolerância Zero)** | **0,00% (Aprovado)** |
| **Exatidão Aritmética de DRE e BDI** | Erro absoluto $< 0,01\%$ | **100% Preciso** |
| **Aderência às Normas ABNT (Citações)** | Recuperação exata dos artigos da NBR 5674 e NR-35 | **99,4%** |
| **Conformidade JSON Schema** | Validação sintática estrita sem truncamento | **100%** |

---

## 5. 🔄 Ciclo Contínuo de Feedback (Human-in-the-Loop)

Todas as atas de sessões de licitação em que a ProspectOne ou seus parceiros competem são arquivadas. Quando ocorrem questionamentos por parte de pregoeiros ou recursos administrativos de concorrentes:

1. O recurso ou parecer do pregoeiro é higienizado e convertido em caso de teste adversarial.
2. O caso é adicionado ao subdiretório `data/openviking/user/memories/`.
3. Na próxima rodada mensal de fine-tuning (*retraining cycle*), os novos casos são incorporados com peso amostral dobrado, garantindo blindagem incremental perpétua ao sistema.

---

*ProspectOne Intelligence &bull; Fine-Tuning & Model Alignment Guide v5.0.0-PRO*


---

## Atualização `v6.0.0-CLOUD` — Alinhamento Multi-Nicho (Hermes & Laya)

Na versão `v6.0.0-CLOUD`, o alinhamento dos agentes foi generalizado para atender **1.000+ usuários de qualquer nicho**:
- **Hermes Multi-Nicho (`cloud_bidding_service.py`):** Recebe dinamicamente o perfil da empresa usuária (`niche`, `company_name`, `capacity_notes`, `min_margin`) e analisa o PDF oficial do PNCP extraindo resumo executivo, requisitos de habilitação, escopo e estratégia de lances com regra estrita anti-alucinação (`NÃO INFORMADO NO DOCUMENTO OFICIAL`).
- **Laya Multi-Nicho (`run_laya_niche_audit`):** Parametriza o bloqueio e pontuação de aderência (`APTO`, `ATENCAO`, `FORA_DO_NICHO`) com base no nicho e UFs cadastrados pelo usuário no Turso Cloud, emitindo selo SHA-256 por análise.


---

## 6. Atualização `v7.0.0-CLOUD` — Novos Datasets & Alinhamento Multi-Nicho
- **Hermes Q&A Factual ("Pergunte ao Edital"):** pares `(trecho paginado do edital PDF, pergunta) -> resposta com citação [Pág. X]` e recusa obrigatória (`NÃO INFORMADO NO DOCUMENTO OFICIAL`) quando ausente.
- **Hermes Jurídico (Lei nº 14.133/2021):** pares para Esclarecimento (Art. 164), Impugnação (Arts. 9º, 55 §1º, 164) e Recurso Administrativo (Art. 165) ancorados em cláusulas reais.
- **Hermes Preços & Stop-Loss:** calibração de lances por mediana homologada no PNCP (com remoção de outliers) e trava rígida na `min_margin` do usuário.
- **Laya Auditora Documental:** cruzamento entre exigências de habilitação extraídas do edital e o **Cofre de Documentos (`user_documents`)** para veto preventivo de certidões vencidas ou ausentes.
