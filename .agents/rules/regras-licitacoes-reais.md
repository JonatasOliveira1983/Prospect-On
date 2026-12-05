---
trigger: always_on
description: Regras absolutas e inegociáveis para prospecção de licitações reais, download de editais oficiais e elaboração de dossiês para a Base Forte.
---

# REGRAS INEGOCIÁVEIS DE LICITAÇÕES REAIS (PROSPECT-ON / BASE FORTE)

1. **PROIBIÇÃO ABSOLUTA DE FABRICAR OU SIMULAR EDITAIS:**
   - É **terminantemente proibido** gerar, renderizar ou criar via HTML, Playwright, ReportLab, Word ou texto qualquer documento que simule um Edital, Aviso de Dispensa, Termo de Referência (TR), Estudo Técnico Preliminar (ETP), Memorial Descritivo ou Planilha Orçamentária dentro de `Edital_e_Anexos_Oficiais`.
   - A pasta `Edital_e_Anexos_Oficiais` só pode conter **arquivos binários originais baixados diretamente** de portais públicos oficiais (`pncp.gov.br`, `compras.gov.br`, `bec.sp.gov.br`, `bllcompras.com`, sites `.gov.br`).

2. **PROIBIÇÃO DE INVENTAR OU COMPLETAR LACUNAS:**
   - Nunca inventar, estimar ou preencher datas de sessão, valores estimados, números de processo, CNPJs de órgãos, quantitativos de materiais ou páginas de edital.
   - Se uma informação não estiver explicitamente presente no arquivo oficial baixado, registrar literalmente como `NÃO INFORMADO NO DOCUMENTO OFICIAL`.

3. **REGRA DO BLOQUEIO HONESTO (PARAR SE NÃO HOUVER DADOS):**
   - Se o usuário pedir 5 oportunidades e a busca real em portais oficiais retornar apenas 1, 2 ou 0 oportunidades abertas que atendam aos critérios com PDF oficial baixável, **PARAR IMEDIATAMENTE** e apresentar apenas o que existe de verdade. Nunca inventar oportunidades para completar cota.

4. **PROVA DE ORIGEM ANTES DO DOSSIÊ:**
   - Todo dossiê (`01_Dossie_Executivo`) só pode ser elaborado **após** o download bem-sucedido do(s) PDF(s) bruto(s) do órgão público e a leitura real do conteúdo extraído via `pypdf`/`pymupdf`, citando exatamente o nome do arquivo oficial baixado e o número real da página onde cada informação foi lida.

5. **ESCOPO DO QUE PODE SER GERADO LOCALMENTE:**
   - Apenas documentos analíticos próprios (`01_Dossie_Executivo_Prospect_On.pdf/.md`) e documentos corporativos da própria empresa (`FICHA_CADASTRAL_BASE_FORTE.pdf`). Nunca documentos de terceiros/órgãos públicos.

6. **PADRÃO ÚNICO E OBRIGATÓRIO DE DOSSIÊ (BASE FORTE):**
   - Todo dossiê (`01_Dossie_Executivo_Base_Forte.pdf/.md`) deve seguir rigorosamente o layout e as 7 seções canônicas definidas em `docs/PADRAO_DOSSIE_BASE_FORTE.md`: (1) Parecer de Aptidão Real da Base Forte cruzando o atestado Delva 350 m²/CNAE/CREA com o edital; (2) Logística e distância da sede (Cidade Monções, SP) até a obra; (3) Ficha Técnica com data/horário exato do pregão/dispensa; (4) Escopo completo dos serviços; (5) Lista de materiais da obra; (6) Estratégia de lances; (7) Inventário de arquivos oficiais — sempre com citação exata de arquivo e número da página em cada dado.

