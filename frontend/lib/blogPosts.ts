export interface BlogFaqItem {
  q: string;
  a: string;
}

export interface BlogSourceItem {
  label: string;
  url: string;
}

export interface BlogPostItem {
  id: string;
  slug: string;
  title: string;
  category: "EVERGREEN" | "OFICIAL_GOV";
  tag_label: string;
  summary: string;
  summary_bullets?: string[];
  content_md: string;
  image_url?: string;
  inline_images?: { url: string; caption: string }[];
  faq?: BlogFaqItem[];
  sources?: BlogSourceItem[];
  author_name?: string;
  author_role?: string;
  author_avatar?: string;
  source_name: string;
  source_url: string;
  reading_minutes: number;
  published_at: string;
}

export const DR_LI_AUTHOR = {
  name: "Dr. Li · Especialista IA",
  role: "Agente Editorial de Inteligência Artificial em Licitações (Lei nº 14.133/2021) do Prospect-On",
  bio: "Dr. Li é o agente especialista em análise normativa, jurisprudência do TCU/AGU e editais do Prospect-On. Os conteúdos são estruturados a partir de legislação federal vigente e portais públicos oficiais (Planalto, PNCP, Compras.gov.br e TCU).",
  avatar: "/blog/dr-li-avatar.jpg",
};

export const DEFAULT_BLOG_POSTS: BlogPostItem[] = [
  {
    id: "post_evergreen_dispensa_14133",
    slug: "dispensa-eletronica-lei-14133-passo-a-passo",
    title:
      "Dispensa Eletrônica na Lei nº 14.133/2021: limites, prazos e estratégia para vencer no PNCP",
    category: "EVERGREEN",
    tag_label: "Guia Prático · Lei 14.133",
    summary:
      "Entenda os limites de valor do art. 75, a contagem dos 3 dias úteis, o tratamento de lances e como estruturar sua proposta com segurança jurídica e margem protegida.",
    summary_bullets: [
      "A Dispensa Eletrônica é prevista no art. 75 da Lei nº 14.133/2021 e regulamentada no âmbito federal pela IN SEGES/ME nº 67/2021.",
      "O aviso de contratação direta permanece divulgado no PNCP pelo prazo mínimo de 3 (três) dias úteis antes da abertura da disputa.",
      "Microempresas (ME) e Empresas de Pequeno Porte (EPP) possuem vantagens legais previstas na LC nº 123/2006 e no art. 4º da Lei nº 14.133/2021.",
      "A habilitação exige regularidade fiscal e trabalhista (CND Federal, FGTS, CNDT), além de compatibilidade do CNAE com o objeto.",
      "Analisar o histórico de preços homologados reduz o risco de propostas inexequíveis ou com margem negativa.",
      "O Prospect-On automatiza a busca de dispensas no PNCP, confere suas certidões no Cofre da Laura e lê o Termo de Referência com o Dr. Li.",
    ],
    image_url: "/blog/foto-dispensa.jpg",
    inline_images: [
      {
        url: "/blog/dispensa-eletronica.jpg",
        caption: "Fluxo estruturado de análise do Termo de Referência, habilitação e disputa na Lei nº 14.133/2021.",
      },
      {
        url: "/blog/fluxo-dispensa-ia.jpg",
        caption: "Oráculo PNCP e Dossiê Executivo A4 do Prospect-On para avaliação rápida de dispensas.",
      },
    ],
    source_name: "Lei nº 14.133/2021 · Planalto",
    source_url: "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
    reading_minutes: 8,
    published_at: "2026-12-09T10:00:00",
    author_name: DR_LI_AUTHOR.name,
    author_role: DR_LI_AUTHOR.role,
    author_avatar: DR_LI_AUTHOR.avatar,
    content_md: `A **Dispensa Eletrônica** consolidou-se como uma das modalidades mais ágeis de venda para a Administração Pública sob a **Lei nº 14.133/2021**. Para fornecedores — especialmente Microempresas (ME) e Empresas de Pequeno Porte (EPP) — compreender a dinâmica legal e operacional desse procedimento permite disputar contratos recorrentes com menor custo administrativo do que um pregão tradicional.

## O que é a Dispensa Eletrônica e quando ela acontece?

Prevista no **art. 75 da Lei nº 14.133/2021**, a contratação direta por dispensa ocorre em hipóteses taxativas definidas em lei, sendo as mais frequentes no dia a dia comercial as dispensas em razão do valor (incisos I e II, com tetos atualizados anualmente por decreto do Poder Executivo federal) e as situações de emergência ou licitação deserta anterior.

No âmbito federal, o procedimento eletrônico é disciplinado pela **IN SEGES/ME nº 67/2021** e operacionalizado no **Compras.gov.br**, com divulgação obrigatória no **Portal Nacional de Contratações Públicas (PNCP)**. Estados e Municípios utilizam tanto o sistema federal quanto plataformas próprias integradas ao PNCP.

## Qual é o prazo de divulgação e como funciona a disputa?

De acordo com o **§ 3º do art. 75 da Lei nº 14.133/2021**, as contratações de pequeno valor devem ser preferencialmente precedidas de divulgação de aviso em sítio eletrônico oficial pelo prazo mínimo de **3 (três) dias úteis**, com especificação do objeto pretendido e manifestação de interesse da Administração em obter propostas adicionais.

### Etapas práticas do certame
1. **Publicação do Aviso de Contratação Direta:** o órgão publica o aviso acompanhado do Termo de Referência (TR), estimativa de preço (quando não sigilosa) e condições de entrega.
2. **Cadastro da proposta inicial:** o fornecedor registra sua proposta com descrição compatível, marca/modelo (quando exigido) e declarações legais antes do horário de abertura dos lances.
3. **Fase de lances públicos:** na data marcada, abre-se uma janela competitiva (geralmente de 6 horas no sistema federal) em que os participantes enviam lances sucessivos.
4. **Julgamento e habilitação:** encerrada a disputa, o agente de contratação verifica a conformidade da proposta vencedora, negocia se necessário e exige a documentação de habilitação.

## Documentação e cuidados para não ser inabilitado

Embora a dispensa eletrônica tenha rito mais simples, a inabilitação por detalhe documental continua sendo causa frequente de perda de contrato. Antes de enviar proposta, valide quatro pontos críticos:

- **Compatibilidade do CNAE e objeto social:** o contrato social deve contemplar atividade econômica compatível com o serviço ou fornecimento.
- **Regularidade fiscal e trabalhista em dia:** CND Federal/PGFN, CRF do FGTS, CNDT e certidões estaduais/municipais quando exigidas no aviso.
- **Condições de entrega e pagamento:** leia no Termo de Referência o local exato de execução, prazo máximo de entrega, garantia e exigência de amostra ou visita técnica.
- **Cálculo real de custos (Stop-Loss):** nunca entre em guerra de lances sem definir seu custo mínimo incluindo impostos, frete e encargos.

## Como o Prospect-On acelera sua operação em Dispensas

No **Prospect-On**, o **Oráculo PNCP (Argos)** filtra dispensas abertas por palavra-chave, estado e período via texto ou comando de voz. Em segundos, você cruza as certidões da sua empresa no **Cofre da Laura**, tira dúvidas diretamente sobre o Termo de Referência com o **Dr. Li** e organiza cada disputa no **Funil Kanban**.`,
    faq: [
      {
        q: "MEI pode participar de Dispensa Eletrônica?",
        a: "Sim. O Microempreendedor Individual (MEI) pode participar normalmente de dispensas eletrônicas, desde que seu CNAE seja compatível com o objeto e que cumpra as exigências fiscais e operacionais previstas no aviso.",
      },
      {
        q: "É obrigatório ter SICAF para participar de Dispensa no Compras.gov.br?",
        a: "Sim, para operar no Compras.gov.br é necessário credenciamento prévio no SICAF. Em portais estaduais ou municipais integrados ao PNCP, o cadastro segue as regras do respectivo portal.",
      },
      {
        q: "O órgão pode encerrar a dispensa antes ou cancelar se o valor ficar acima do estimado?",
        a: "Sim. Caso nenhuma proposta atenda ao preço máximo aceitável ou às especificações do Termo de Referência, o órgão pode negociar com os classificados ou declarar o procedimento fracassado.",
      },
    ],
    sources: [
      {
        label: "Lei nº 14.133/2021 — Art. 75 (Planalto)",
        url: "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
      },
      {
        label: "IN SEGES/ME nº 67/2021 — Dispensa Eletrônica",
        url: "https://www.gov.br/compras/pt-br/acesso-a-informacao/legislacao/instrucoes-normativas",
      },
      {
        label: "Portal Nacional de Contratações Públicas (PNCP)",
        url: "https://pncp.gov.br/app/editais",
      },
    ],
  },
  {
    id: "post_oficial_pncp_avisos",
    slug: "pncp-como-acompanhar-avisos-e-editais-oficiais",
    title:
      "PNCP e Predição de Preços: como acompanhar editais oficiais e usar homologações para definir lances",
    category: "OFICIAL_GOV",
    tag_label: "Fonte Oficial · PNCP / Gov.br",
    summary:
      "Saiba como explorar os dados abertos do PNCP e do Pesquisa de Preços para monitorar retificações, calcular prazos do Art. 164 e estimar faixas competitivas de preço.",
    summary_bullets: [
      "O Portal Nacional de Contratações Públicas (PNCP) centraliza editais, avisos de dispensa, atas e contratos da Administração Pública.",
      "A análise de preços homologados anteriores ajuda a estimar a faixa provável de aceitação, mas não revela orçamento sigiloso.",
      "Segundo o art. 23 da Lei nº 14.133/2021 e a IN SEGES/ME nº 65/2021, a Administração forma sua estimativa com base em cesta de preços públicos e de mercado.",
      "O prazo para impugnação ou pedido de esclarecimento (art. 164) é de até 3 dias úteis antes da abertura da sessão.",
      "Usar mediana e remover valores atípicos (outliers) evita distorções na definição da estratégia de lance.",
    ],
    image_url: "/blog/pncp-radar-ia.jpg",
    inline_images: [
      {
        url: "/blog/foto-dispensa.jpg",
        caption: "Análise comparativa de preços homologados e composição de custos antes da sessão pública.",
      },
      {
        url: "/blog/fluxo-dispensa-ia.jpg",
        caption: "Extração de exigências e prazos legais diretamente do edital no Prospect-On.",
      },
    ],
    source_name: "Portal Nacional de Contratações Públicas (PNCP)",
    source_url: "https://pncp.gov.br/",
    reading_minutes: 9,
    published_at: "2026-12-08T10:00:00",
    author_name: DR_LI_AUTHOR.name,
    author_role: DR_LI_AUTHOR.role,
    author_avatar: DR_LI_AUTHOR.avatar,
    content_md: `A consolidação do **Portal Nacional de Contratações Públicas (PNCP)** e das bases abertas do **Compras.gov.br** transformou a forma como empresas competitivas analisam o mercado governamental. Mais do que apenas baixar o PDF do edital, o fornecedor profissional acompanha retificações, prazos legais e o histórico de preços homologados pelo órgão.

## O que a Lei nº 14.133/2021 determina sobre divulgação e preços?

Pelo **art. 54 e art. 94 da Lei nº 14.133/2021**, a divulgação no PNCP é condição indispensável para a eficácia dos editais e contratos. Já o **art. 23** estabelece que o orçamento estimado deve refletir valores praticados pelo mercado, considerando bancos de dados públicos, economia de escala e peculiaridades locais.

No plano federal, a **IN SEGES/ME nº 65/2021** prioriza contratações públicas similares anteriores na formação da cesta de preços. Para o licitante, estudar esses mesmos registros públicos permite formar uma hipótese racional sobre a faixa econômica que o órgão costuma aceitar — sem confundir isso com adivinhação de orçamento sigiloso.

## 4 passos para analisar dados oficiais do PNCP sem errar

### 1. Monitore retificações e prazos do Art. 164
Muitos editais sofrem alterações de data, planilha ou exigência técnica poucos dias após a publicação. Pelo **art. 164 da Lei nº 14.133/2021**, qualquer pessoa pode impugnar o edital ou pedir esclarecimentos **até 3 dias úteis antes da data de abertura**. Perder essa janela impede o questionamento tempestivo de cláusulas restritivas.

### 2. Compare objetos tecnicamente equivalentes
Ao consultar preços homologados no **PNCP** ou no **Pesquisa de Preços Lite**, compare apenas contratações com mesma unidade de medida, escopo, prazo de execução e região. Comparar itens heterogêneos leva a propostas inexequíveis.

### 3. Trate valores atípicos com mediana e dispersão
A média aritmética simples pode ser distorcida por um lance isolado muito baixo ou por uma compra emergencial cara. A **mediana** (ou média saneada sem outliers) reduz a influência de extremos e revela onde se concentram os preços reais de mercado.

### 4. Subordine qualquer referência à sua própria margem
Mesmo que o histórico de um município indique descontos médios de 20%, sua empresa só deve disputar até o limite em que impostos, logística, mão de obra e margem mínima continuem saudáveis.

## Como o Prospect-On centraliza esse monitoramento

No **Prospect-On**, você pesquisa editais oficiais do **PNCP** e do **Portal de Compras Públicas** em segundos, recebe o cálculo automático da data limite do **Art. 164**, gera o **Dossiê Executivo A4** e registra sua evolução diária no painel com histórico retroativo.`,
    faq: [
      {
        q: "Onde consultar preços homologados gratuitamente?",
        a: "Você pode consultar registros oficiais diretamente no PNCP (pncp.gov.br) e no Pesquisa de Preços Lite do governo federal (pesquisaprecos.compras.gov.br).",
      },
      {
        q: "Como contar o prazo de 3 dias úteis do Art. 164?",
        a: "Exclui-se o dia da abertura da sessão pública e contam-se 3 dias úteis regressivos de expediente do órgão. O Prospect-On calcula esse alerta automaticamente ao listar a licitação.",
      },
      {
        q: "É legal analisar histórico de preços quando o orçamento é sigiloso?",
        a: "Sim. Analisar dados públicos anteriores é inteligência de mercado legítima, desde que feita de forma individual, sem qualquer combinação ou alinhamento entre concorrentes.",
      },
    ],
    sources: [
      {
        label: "Portal Nacional de Contratações Públicas (PNCP)",
        url: "https://pncp.gov.br/app/editais",
      },
      {
        label: "Pesquisa de Preços Lite — Compras.gov.br",
        url: "https://pesquisaprecos.compras.gov.br/",
      },
      {
        label: "IN SEGES/ME nº 65/2021 — Pesquisa de Preços",
        url: "https://www.gov.br/compras/pt-br/acesso-a-informacao/legislacao/instrucoes-normativas/instrucao-normativa-seges-me-no-65-de-7-de-julho-de-2021",
      },
      {
        label: "Lei nº 14.133/2021 — Arts. 23, 54 e 164",
        url: "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
      },
    ],
  },
  {
    id: "post_evergreen_checklist_certidoes",
    slug: "checklist-certidoes-habilitacao-licitacoes",
    title:
      "Habilitação, Certidões e Atestados (TCU/AGU): o checklist definitivo para não ser desclassificado",
    category: "EVERGREEN",
    tag_label: "Guia de Habilitação · Cofre",
    summary:
      "Evite ser inabilitado após vencer os lances: confira o checklist completo de documentos da Lei 14.133 e o que o TCU e a AGU decidem sobre diligências (art. 64).",
    summary_bullets: [
      "A fase de habilitação na Lei nº 14.133/2021 (arts. 62 a 70) ocorre, como regra, após o julgamento das propostas.",
      "Habilitação jurídica, fiscal/social/trabalhista, econômico-financeira e técnico-profissional precisam estar coerentes com o edital.",
      "O art. 64 admite diligência para complementar informações de documentos já existentes na data da sessão.",
      "Atestados de capacidade técnica devem comprovar aptidão compatível (e não idêntica) ao objeto licitado.",
      "Manter certidões e atestados indexados no Cofre da Laura evita surpresas de vencimento antes do pregão.",
    ],
    image_url: "/blog/habilitacao-cofre.jpg",
    inline_images: [
      {
        url: "/blog/dispensa-eletronica.jpg",
        caption: "Cofre Multi-Empresa (Laura) do Prospect-On monitorando validade de certidões e acervos em PDF.",
      },
      {
        url: "/blog/foto-dispensa.jpg",
        caption: "Conferência prévia de atestados e balanço patrimonial antes da abertura da sessão.",
      },
    ],
    source_name: "TCU / AGU · Lei nº 14.133/2021",
    source_url: "https://portal.tcu.gov.br/",
    reading_minutes: 7,
    published_at: "2026-12-06T10:00:00",
    author_name: DR_LI_AUTHOR.name,
    author_role: DR_LI_AUTHOR.role,
    author_avatar: DR_LI_AUTHOR.avatar,
    content_md: `Vencer a disputa de preços no pregão eletrônico e ser inabilitado na conferência documental é um dos prejuízos mais frustrantes em vendas públicas. Na **Lei nº 14.133/2021**, os requisitos de habilitação estão organizados entre os **arts. 62 e 70**, e a preparação prévia do acervo da empresa é o que separa licitantes eventuais de vencedores consistentes.

## Os 4 pilares da habilitação na Lei nº 14.133/2021

### 1. Habilitação Jurídica (art. 66)
Comprova a existência legal da empresa e a compatibilidade de seu objeto social com o contrato:
- Cartão CNPJ atualizado e Contrato Social consolidado (ou Estatuto/Requerimento de Empresário);
- Documentos dos sócios ou representantes legais e procuração, quando aplicável.

### 2. Regularidade Fiscal, Social e Trabalhista (art. 68)
- **CND Federal / PGFN** (tributos federais e seguridade social);
- **CRF do FGTS**;
- **CNDT** (Certidão Negativa de Débitos Trabalhistas);
- Certidões das Fazendas **Estadual** e **Municipal** pertinentes ao ramo de atividade;
- Declaração de cumprimento do inciso XXXIII do art. 7º da Constituição (proibição de trabalho infantil).

### 3. Qualificação Econômico-Financeira (art. 69)
- Balanço Patrimonial e demonstrações contábeis dos dois últimos exercícios sociais (observadas as regras para ME/EPP e empresas recém-criadas);
- Certidão negativa de falência ou recuperação judicial.

### 4. Qualificação Técnico-Profissional e Técnico-Operacional (art. 67)
- Atestados de capacidade técnica emitidos por pessoas jurídicas de direito público ou privado;
- Registro no conselho profissional competente (CREA, CAU, etc.) e comprovação de vínculo de responsável técnico, quando o objeto exigir.

## O que o TCU e a AGU entendem sobre diligências (art. 64)?

O **art. 64 da Lei nº 14.133/2021** estabelece que, após a entrega dos documentos para habilitação, não é permitida a substituição ou apresentação de novos documentos, **salvo em sede de diligência** para:
1. Complementação de informações acerca dos documentos já apresentados e desde que necessária para apurar fatos existentes à época da abertura do certame;
2. Atualização de documentos cuja validade tenha expirado após a data de recebimento das propostas.

Na prática, tanto o **TCU** quanto a **AGU** reforçam o formalismo moderado: não se deve inabilitar licitante por falha meramente formal sanável, mas depender de diligência aumenta o risco de contencioso e atraso.

## Como o Cofre da Laura protege sua habilitação

No **Prospect-On**, você cadastra suas empresas pelo CNPJ, envia os PDFs das certidões, Contrato Social e atestados uma única vez no **Cofre da Laura**, recebe alertas automáticos de vencimento e confronta seu acervo real com cada edital antes mesmo de dar o primeiro lance.`,
    faq: [
      {
        q: "ME ou EPP com certidão fiscal vencida pode participar da licitação?",
        a: "Sim. Pela Lei Complementar nº 123/2006, ME e EPP podem participar mesmo com restrição fiscal e, se declaradas vencedoras, têm o prazo de 5 dias úteis (prorrogável por igual período) para regularizar a certidão.",
      },
      {
        q: "O edital pode exigir atestado idêntico ao objeto?",
        a: "Não. A lei e a jurisprudência do TCU exigem comprovação de aptidão para desempenho de atividade pertinente e compatível em características, quantidades e prazos — nunca idêntica.",
      },
      {
        q: "Preciso enviar os documentos antes ou depois da fase de lances?",
        a: "Na regra geral da Lei nº 14.133/2021, a habilitação ocorre após o julgamento das propostas, exigindo-se os documentos apenas do licitante mais bem classificado (salvo inversão de fases justificada no edital).",
      },
    ],
    sources: [
      {
        label: "Lei nº 14.133/2021 — Arts. 62 a 70",
        url: "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
      },
      {
        label: "Tribunal de Contas da União — Licitações e Contratos",
        url: "https://licitacoesecontratos.tcu.gov.br/",
      },
      {
        label: "Lei Complementar nº 123/2006 — Benefícios ME/EPP",
        url: "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm",
      },
    ],
  },
];
