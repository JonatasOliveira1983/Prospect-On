# MOTOR PNCP CLOUD & LEITURA EM MEMÓRIA (`v6.0.0-CLOUD`)
**Busca em Tempo Real (Brasil Todo), Links Oficiais de Editais/Anexos e Pipeline Obscura Cloud + Laya + Hermes**

---

## 1. Visão Geral

Na versão `v6.0.0-CLOUD` (`backend/src/engine/cloud_bidding_service.py`), a coleta de licitações e dispensas foi desacoplada de binários Windows (`obscura.exe`) e de navegadores pesados (Playwright/Chromium), passando a operar 100% via **HTTPS assíncrono (`httpx`)** para rodar com folga no plano gratuito do **Render (512 MB RAM)**.

---

## 2. Fluxo de Busca PNCP (`POST /api/bidding/search`)

1. **Fonte Primária Rápida:** Consulta `https://pncp.gov.br/api/search/` com `tipos_documento=edital`, `ordenacao=-data`, `q` (nicho/palavra-chave), `ufs` (estado específico ou omitido para **Brasil Todo**) e `modalidades`.
2. **Fallback Oficial:** Caso a busca primária não retorne resultados, consulta `https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao` (Pregão Eletrônico `6` e Dispensa `8`).
3. **Filtros Aplicados:**
   - **Nicho / Palavra-chave** (pré-preenchido com `user_profiles.niche`, editável para qualquer nicho).
   - **Abrangência:** `BRASIL` (todos os estados) ou UF específica (`AC`..`TO`).
   - **Cidade / Município:** Filtro normalizado sem acentos sobre `municipio_nome`.
   - **Período:** `date_from` e `date_to` (`YYYYMMDD`).
   - **Modalidade:** Todas, Pregão Eletrônico (`6`), Dispensa (`8`), Concorrência (`4`), Inexigibilidade (`9`).
4. **Enriquecimento Concorrente de Anexos:**
   - Para cada oportunidade retornada, o backend consulta `https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos` e anexa todos os links oficiais do Edital, Termo de Referência e demais documentos para download direto pelo usuário.

---

## 3. Pipeline de Dossiê A4 (`POST /api/bidding/dossier`)

1. **Obscura Cloud (Leitura em Memória RAM):**
   - Seleciona o documento principal (Edital / Aviso / TR) e faz download em `BytesIO` (limite de 16 MB, sem gravar em disco).
   - Extrai texto página por página com `pypdf.PdfReader`, preservando `[Pág. X]` para prova de origem.
2. **Laya Multi-Nicho (`run_laya_niche_audit`):**
   - Cruza o objeto e o texto extraído do PDF com o perfil do usuário (`niche`, `target_ufs`, `capacity_notes`).
   - Calcula `score` (10–99), `status` (`APTO`, `ATENCAO`, `FORA_DO_NICHO`) e emite o selo SHA-256 (`LAYA-...`).
3. **Hermes (`_run_hermes_analysis`):**
   - Envia os metadados oficiais do PNCP + páginas extraídas do PDF para a API **DeepSeek** com instrução estrita anti-alucinação (`NÃO INFORMADO NO DOCUMENTO OFICIAL` quando ausente).
   - Possui fallback determinístico factual caso a chave DeepSeek não esteja configurada.
4. **Prova de Origem na Folha A4:**
   - Todo dossiê devolve `fontes_oficiais` com a URL do Portal PNCP, a URL exata do PDF lido em memória e a lista completa de anexos para download.
