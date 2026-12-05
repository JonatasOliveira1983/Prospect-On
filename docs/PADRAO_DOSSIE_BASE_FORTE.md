# PADRÃO OFICIAL E OBRIGATÓRIO DE DOSSIÊ EXECUTIVO — BASE FORTE ENGENHARIA

Este documento define o **layout único, fixo e obrigatório** para todos os dossiês executivos (`01_Dossie_Executivo_Base_Forte.pdf` e `.md`) gerados pelo sistema **Prospect-On**.

---

## 1. Dados Corporativos de Referência (Base Forte Engenharia)
Utilizados exclusivamente para o cruzamento de habilitação na **Seção 1** e cálculo logístico na **Seção 2** (extraídos de `backend/src/engine/base_forte_dossie_engine.py`):
- **Razão Social:** BASE FORTE ENGENHARIA E PROJETOS LTDA (`BF GROUP`)
- **CNPJ:** `66.646.535/0001-42` | **Inscrição Estadual:** `159.645.880.119` (CADESP Ativa - Simples Nacional) | **Porte:** EPP (LC 123/2006)
- **Sede (Origem Logística):** Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP - CEP 04571-130
- **Capital Social Integralizado:** R$ 500.000,00 (100% em caixa; endividamento zero; capacidade econômico-financeira de até R$ 5.000.000,00 pela regra dos 10% do Art. 69, § 4º da Lei 14.133/2021)
- **CNAEs Principais:** `43.30-4-04` (Pintura de edifícios em geral), `43.30-4-01` (Impermeabilização), `43.99-1-03` (Alvenaria e recuperação predial), `43.21-5-00` (Elétrica), `71.12-0-00` (Engenharia consultiva e projetos), `47.44-0-99` (Comércio varejista de materiais de construção)
- **Atestado de Capacidade Técnica Vigente:** **Delva Fabricação de Metais** (`CNPJ 09.135.430/0001-95`) — atestado operacional de PJ de direito privado comprovando **350 m²** de pintura, emassamento e aplicação de produtos e **350 m²** de lixamento e limpeza de paredes (válido pelo Art. 67, § 1º da Lei 14.133/2021; **não possui registro/CAT no CREA/CAU**).

---

## 2. Estrutura Fixa Obrigatória (7 Seções Canônicas)

Todo dossiê deve seguir rigorosamente esta ordem e conter todas as seções abaixo, com **citação obrigatória do arquivo oficial e número real da página** em cada dado extraído do edital:

### Cabeçalho & Faixa de Destaque (Topo da Folha 1)
- Título do Certame e Órgão
- **Data e Hora Correta da Sessão Pública / Disputa** (em destaque visual)
- Modalidade, Número do Pregão/Dispensa, Processo Administrativo, Portal e Link PNCP
- **Veredito Rápido de Aptidão** (`APTA`, `APTA COM RESSALVAS` ou `INAPTA`)

### Seção 1 — Parecer de Aptidão Real da Base Forte Engenharia
Cruzamento objetivo entre o Edital/TR e a documentação da Base Forte:
- **Enquadramento de CNAE** (compatibilidade com o objeto)
- **Qualificação Econômico-Financeira** (Capital Social / Índices vs exigência do edital)
- **Qualificação Técnico-Operacional (Atestado 350 m² Delva)** vs exigência de quantitativo/tipo de serviço do edital (regra dos 50% do Art. 67, § 2º)
- **Exigência de CREA / CAU / CAT / ART / Engenheiro Responsável** (verificar expressamente se o edital exige registro no CREA/CAU ou dispensa)
- **Veredito Final e Condição para Participação** (com citação exata das páginas do Edital/TR)

### Seção 2 — Logística e Distância até a Obra
- **Origem:** Sede Base Forte (Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP)
- **Destino:** Endereço completo da obra extraído do Edital/TR/Memorial (com citação de arquivo e página)
- **Distância Rodoviária e Tempo Estimado de Deslocamento** (km aproximado e tempo médio)
- **Análise Logística Operacional** (viabilidade de equipe diária vs necessidade de pernoite/alojamento)

### Seção 3 — Ficha Técnica, Prazos e Regras do Certame
Tabela de 3 colunas (`Campo | Informação Oficial | Fonte: Arquivo & Página`) cobrindo obrigatoriamente:
- Órgão / UASG, Modalidade/Número, Portal/Modo de Disputa/Critério de Julgamento
- **Data e Horário da Sessão Pública**
- Valor Estimado Oficial e Referencial (CDHU/SINAPI/BDI)
- Prazo de Execução e Vigência Contratual
- Garantia Contratual (Art. 96) e Garantia do Serviço
- Vistoria Técnica (facultativa/obrigatória e regras de declaração)

### Seção 4 — Escopo Completo dos Serviços & Quantitativos
Tabela detalhada com todos os serviços/etapas previstos na Planilha Orçamentária / TR / Memorial (código, descrição, unidade, quantidade, valor), sempre com a coluna `Fonte (Arquivo & Página)`.

### Seção 5 — Lista de Materiais para a Obra
Mesmo em contratações de serviço de pintura, listar **todos os materiais especificados** no Memorial Descritivo, TR e Planilha (tipos de tinta, acabamentos, cores, seladores, massas, solventes, lixas, zarcão, lonas/proteção, EPIs/EPCs, placa de obra, etc.), com `Fonte (Arquivo & Página)`.  
*Regra:* Se o edital/anexos não detalharem algum material ou estiverem em PDF digitalizado sem texto pesquisável, registrar literalmente `NÃO INFORMADO NO DOCUMENTO OFICIAL` (ou indicar o arquivo digitalizado correspondente).

### Seção 6 — Estratégia de Lances (Projeção Interna Base Forte)
Tabela com 3 cenários calculados sobre o Valor Teto Oficial:
- **Teto do Edital (0%)** — Abertura
- **Lance Alvo (-12%)** — Meta competitiva
- **Piso Stop-Loss (-20%)** — Limite mínimo + alerta de garantia adicional (< 85% do orçado, Art. 59, § 5º da Lei 14.133/2021)

### Seção 7 — Inventário de Arquivos Oficiais (`Edital_e_Anexos_Oficiais`)
Lista dos arquivos binários originais baixados diretamente dos portais públicos oficiais.

---

## 3. Regra de Ouro de Integridade
- Nunca inventar dados, endereços, materiais, quantidades ou páginas.
- Todo dado proveniente do certame **deve** citar o arquivo e o número real da página lida via `pypdf`/`pymupdf`.
- Qualquer campo ausente nos documentos oficiais deve constar literalmente como `NÃO INFORMADO NO DOCUMENTO OFICIAL`.
