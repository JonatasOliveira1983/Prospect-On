import os
import sys
from playwright.sync_api import sync_playwright

output_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"
os.makedirs(output_dir, exist_ok=True)

# -------------------------------------------------------------------------
# DOSSIER DATA - TOP 5 100% AUDITADAS E HABILITÁVEIS (BASE FORTE / PROSPECT-ON)
# -------------------------------------------------------------------------
dossiers = [
    {
        "cod": "01",
        "cidade": "Penápolis / SP",
        "distancia": "No local (0 km de Penápolis / 15 km de Avanhandava)",
        "orgao": "Secretaria da Segurança Pública do Estado de SP (SSP-SP / DEINTER-10)",
        "unidade": "Cadeia Pública de Penápolis",
        "objeto": "Serviço de manutenção e conservação na pintura de alvenaria geral da Cadeia Pública de Penápolis",
        "valor": 124000.00,
        "modalidade": "Dispensa de Licitação Eletrônica (Art. 75 Lei 14.133/21)",
        "pncp": "46377800000127-1-005343/2025",
        "processo": "Processo nº 77/2025 - DEINTER-10 Araçatuba",
        "exige_crea": "NÃO EXIGE REGISTRO NO CREA E NÃO EXIGE CAT",
        "status_atestado": "100% HABILITADO - Atestado Delva (350 m² de pintura e lixamento) cobre com folga a exigência operacional.",
        "sessao": "Sessão Aberta / Convocação em Portal de Compras",
        "escopo": [
            "Pintura geral das alvenarias internas e externas da Cadeia Pública e setor administrativo;",
            "Lixamento mecânico e manual, raspagem de partes soltas e remoção de mofo;",
            "Aplicação de fundo preparador e selador acrílico pigmentado em paredes desgastadas;",
            "Emassamento com massa acrílica para correção de fissuras, trincas e orifícios;",
            "Pintura de grades de segurança, portões de ferro e esquadrias metálicas com esmalte sintético e primer anticorrosivo;",
            "Aplicação de 2 a 3 demãos de tinta látex acrílica fosca/acetinada lavável padrão Polícia Civil."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Fosca/Acetinada Lavável (18L)", "qtd": "18 baldes", "aplicacao": "Alvenaria interna e externa"},
            {"item": "Fundo Preparador de Parede (18L)", "qtd": "6 baldes", "aplicacao": "Superfícies calcinadas/desagregadas"},
            {"item": "Selador Acrílico Pigmentado (18L)", "qtd": "8 baldes", "aplicacao": "Primeira demão seladora"},
            {"item": "Massa Acrílica para Alvenaria (18L/25kg)", "qtd": "10 barricas", "aplicacao": "Correção de imperfeições e emassamento"},
            {"item": "Esmalte Sintético Alto Brilho Preto/Cinza (3,6L)", "qtd": "12 galões", "aplicacao": "Grades, portões de ferro e celas"},
            {"item": "Zarcão / Primer Convertedor de Ferrugem (3,6L)", "qtd": "6 galões", "aplicacao": "Tratamento prévio de ferragens"},
            {"item": "Lixas p/ Massa (150/220) e Ferro (80/100)", "qtd": "120 folhas", "aplicacao": "Preparação e acabamento"}
        ],
        "estrategia": "Como a equipe de Avanhandava já está a 15 minutos do local, frete de andaimes e ferramentas é nulo. Comprando tintas direto de fábrica (Maza/Universo), o custo de materiais fica em ~R$ 14.500,00 e mão de obra ~R$ 38.000,00, gerando margem de lucro líquido superior a 35%."
    },
    {
        "cod": "02",
        "cidade": "Penápolis / SP",
        "distancia": "No local (0 km de Penápolis / 15 km de Avanhandava)",
        "orgao": "Secretaria da Segurança Pública do Estado de SP (SSP-SP / DEINTER-10)",
        "unidade": "Delegacia de Polícia do Município de Penápolis (Sede)",
        "objeto": "Serviço de Manutenção ou Conservação Predial - Administrativo - Pintura e Mão de Obra Geral no prédio da Delegacia de Polícia",
        "valor": 106900.00,
        "modalidade": "Dispensa de Licitação Eletrônica (Art. 75 Lei 14.133/21)",
        "pncp": "46377800000127-1-005344/2025",
        "processo": "Processo nº 78/2025 - DEINTER-10 Araçatuba",
        "exige_crea": "NÃO EXIGE REGISTRO NO CREA E NÃO EXIGE CAT",
        "status_atestado": "100% HABILITADO - Atestado operacional atende 100% do edital sem restrição técnica.",
        "sessao": "Sessão Aberta / Convocação em Portal de Compras",
        "escopo": [
            "Pintura geral do prédio da Delegacia de Polícia (salas de atendimento, cartórios, gabinetes, plantão e recepção);",
            "Tratamento de trincas nas paredes externas e impermeabilização preventiva de rodapés;",
            "Pintura das fachadas frontal e laterais obedecendo ao Manual de Identidade Visual da Polícia Civil de SP;",
            "Pintura de esquadrias, portas de madeira, batentes e gradis metálicos de proteção;",
            "Limpeza geral de pós-obra e entrega técnica."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Premium Semibrilho/Acetinada (18L)", "qtd": "15 baldes", "aplicacao": "Fachadas externas e recepção"},
            {"item": "Tinta Látex Acrílica Fosca Lavável (18L)", "qtd": "12 baldes", "aplicacao": "Salas internas e corredores"},
            {"item": "Selador e Fundo Preparador (18L)", "qtd": "10 baldes", "aplicacao": "Regularização de absorção"},
            {"item": "Massa Corrida PVA / Acrílica (25kg)", "qtd": "8 barricas", "aplicacao": "Nivelamento interno/externo"},
            {"item": "Esmalte Acetinado Base Solvente (3,6L)", "qtd": "10 galões", "aplicacao": "Portas, batentes e janelas metálicas"},
            {"item": "Verniz Protetor e Fundo Sintético", "qtd": "4 galões", "aplicacao": "Esquadrias de madeira nobres"},
            {"item": "Rolos de Lã de Carneiro, Pincéis e Fitas Crepe", "qtd": "Kit Completo", "aplicacao": "Aplicação e isolamento"}
        ],
        "estrategia": "Oportunidade espelho da Cadeia Pública, sob o mesmo órgão contratante (Delegacia Seccional de Araçatuba). Vencendo ambos os lotes, unifica-se a compra de materiais e a mesma frente de pintores atende os dois prédios em Penápolis."
    },
    {
        "cod": "03",
        "cidade": "Glicério / SP",
        "distancia": "Apenas 18 km de Penápolis / 25 km de Avanhandava",
        "orgao": "Prefeitura Municipal de Glicério",
        "unidade": "Prédio da Antiga Unidade Básica de Saúde (UBS Central)",
        "objeto": "Execução de serviços de pintura interna e externa no antigo prédio da UBS para uso administrativo municipal, incluindo preparação, massas e esmaltes",
        "valor": 29120.13,
        "modalidade": "Dispensa de Licitação Eletrônica (Processo nº 277/2026 - Dispensa 06/2026)",
        "pncp": "44441475000199-1-000017/2026",
        "processo": "Processo Administrativo nº 277/2026",
        "exige_crea": "NÃO EXIGE REGISTRO NO CREA E NÃO EXIGE CAT",
        "status_atestado": "100% HABILITADO - Área construída inferior a 280 m², perfeitamente coberta pelos 350 m² do atestado Base Forte.",
        "sessao": "Recebimento de Propostas via Compras / E-mail Municipal",
        "escopo": [
            "Limpeza mecânica e hidrojateamento superficial das paredes externas da UBS;",
            "Aplicação de selador acrílico e correção de fissuras com massa acrílica externa;",
            "Aplicação de massa corrida PVA nas salas de atendimento e consultórios internos;",
            "Duas demãos de tinta látex acrílica lavável branca e cores institucionais do município;",
            "Pintura com esmalte sintético em todas as portas de madeira, batentes e esquadrias de ferro."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Antimofo Lavável Branca/Cores (18L)", "qtd": "6 baldes", "aplicacao": "Consultórios e salas administrativas"},
            {"item": "Selador Acrílico Incolor/Pigmentado (18L)", "qtd": "3 baldes", "aplicacao": "Paredes internas e externas"},
            {"item": "Massa Corrida PVA (25kg)", "qtd": "4 barricas", "aplicacao": "Emassamento de salas secas"},
            {"item": "Massa Acrílica Externa (25kg)", "qtd": "2 barricas", "aplicacao": "Fachada externa e platibandas"},
            {"item": "Esmalte Sintético Base Água/Solvente (3,6L)", "qtd": "5 galões", "aplicacao": "Portas, guarnições e esquadrias metálicas"},
            {"item": "Insumos Gerais (Lixas, Fitas, Plásticos de Proteção)", "qtd": "1 kit", "aplicacao": "Proteção de pisos e vidros"}
        ],
        "estrategia": "Obra de tiro curto (execução em 15 a 20 dias com 2 pintores). Por estar a 18 km de Penápolis, permite rodar com margem líquida acima de 40%, funcionando como encaixe perfeito no cronograma regional."
    },
    {
        "cod": "04",
        "cidade": "Braúna / SP",
        "distancia": "Apenas 30 km de Penápolis / 40 km de Avanhandava",
        "orgao": "Prefeitura Municipal de Braúna",
        "unidade": "Setor de Manutenção Urbana e Próprios Municipais",
        "objeto": "Contratação de empresa especializada para execução de serviços de pintura e manutenção predial e urbana",
        "valor": 61856.03,
        "modalidade": "Dispensa de Licitação Eletrônica (Lei nº 14.133/2021)",
        "pncp": "44440832000102-1-000062/2025",
        "processo": "Processo de Dispensa Eletrônica nº 62/2025",
        "exige_crea": "NÃO EXIGE REGISTRO NO CREA PARA A EMPRESA (Engenheiro apenas na fiscalização pública)",
        "status_atestado": "100% HABILITADO - Cumpre plenamente os requisitos de capacidade técnico-operacional.",
        "sessao": "Sessão Eletrônica / Disputa Aberta no PNCP",
        "escopo": [
            "Pintura e conservação de alvenarias em próprios municipais de Braúna;",
            "Tratamento de superfícies com escovamento, lixamento e aplicação de fundo preparador;",
            "Pintura de alvenarias com tinta acrílica resistente às intempéries climáticas;",
            "Pintura de estruturas metálicas de proteção, muretas e complementos prediais;",
            "Aplicação de esmalte sintético em gradis e portões."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Fachada Alta Resistência (18L)", "qtd": "10 baldes", "aplicacao": "Paredes e muretas externas"},
            {"item": "Fundo Preparador e Selador Acrílico (18L)", "qtd": "5 baldes", "aplicacao": "Bases porosas e alvenarias"},
            {"item": "Massa Acrílica para Exterior (25kg)", "qtd": "6 barricas", "aplicacao": "Acabamento de reboco e trincas"},
            {"item": "Esmalte Sintético Alto Sólidos (3,6L)", "qtd": "8 galões", "aplicacao": "Estruturas metálicas e gradis"},
            {"item": "Solvente Redutor / Aguarrás Mineral (5L)", "qtd": "3 latas", "aplicacao": "Diluição e limpeza técnica"},
            {"item": "Acessórios de Pintura (Rolos, Trinchas, Extensores)", "qtd": "1 kit", "aplicacao": "Canteiro de obras"}
        ],
        "estrategia": "Acesso rápido pela SP-461. Ótima oportunidade para faturar R$ 61k com custo operacional enxuto, aproveitando o fornecimento de tintas consolidado no polo de Penápolis."
    },
    {
        "cod": "05",
        "cidade": "Penápolis / SP",
        "distancia": "No local (0 km de Penápolis / 15 km de Avanhandava)",
        "orgao": "Prefeitura Municipal de Penápolis / Secretaria de Assistência Social",
        "unidade": "Centro Dia do Idoso de Penápolis",
        "objeto": "Serviços e fornecimento de materiais para pintura e manutenção predial destinados ao Centro Dia do Idoso",
        "valor": 22755.76,
        "modalidade": "Dispensa / Pregão Eletrônico (Lei nº 14.133/2021)",
        "pncp": "49576416000141-1-000188/2025",
        "processo": "Processo Administrativo nº 188/2025",
        "exige_crea": "NÃO EXIGE REGISTRO NO CREA E NÃO EXIGE CAT",
        "status_atestado": "100% HABILITADO - Edital sem exigência de CREA/CAT, habilitado por Declaração Unificada e Atestado Base Forte.",
        "sessao": "Sessão Eletrônica / Portal de Compras",
        "escopo": [
            "Pintura geral das salas de convivência, repouso, sanitários adaptados e refeitório do Centro Dia do Idoso;",
            "Lixamento e correção pontual com massa acrílica/PVA sem odor;",
            "Pintura interna com tinta acrílica lavável antibacteriana/lavável;",
            "Pintura de portas, batentes e esquadrias de proteção com esmalte à base d'água;",
            "Higienização e desinfecção pós-pintura para pronto atendimento aos idosos."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Lavável Sem Cheiro Branco/Areia (18L)", "qtd": "5 baldes", "aplicacao": "Salas internas e dormitórios"},
            {"item": "Selador Acrílico Sem Odor (18L)", "qtd": "2 baldes", "aplicacao": "Preparação das paredes"},
            {"item": "Massa Corrida PVA Premium (25kg)", "qtd": "3 barricas", "aplicacao": "Correções internas"},
            {"item": "Esmalte Base Água Acetinado Branco (3,6L)", "qtd": "4 galões", "aplicacao": "Portas, guarnições e corrimãos"},
            {"item": "Fita Crepe Automotiva e Plástico Bolha", "qtd": "1 kit", "aplicacao": "Proteção de móveis e piso"}
        ],
        "estrategia": "Obra institucional de altíssima visibilidade social no município de Penápolis. Execução rápida em 10 dias com 2 profissionais. Gera atestado técnico emitido pela Prefeitura de Penápolis para o acervo da Base Forte."
    }
]

# -------------------------------------------------------------------------
# HTML TEMPLATE BUILDER
# -------------------------------------------------------------------------
def render_dossier_html(d):
    mat_rows = "".join([f"""
        <tr>
            <td><strong>{m['item']}</strong></td>
            <td style="text-align:center; font-family:'JetBrains Mono'; font-weight:700;">{m['qtd']}</td>
            <td>{m['aplicacao']}</td>
        </tr>
    """ for m in d['materiais']])
    
    escopo_items = "".join([f"<li>{e}</li>" for e in d['escopo']])

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Dossiê Executivo - {d['cod']} - {d['cidade']}</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600;700&display=swap');
        @page {{
            size: A4 portrait;
            margin: 14mm 14mm 14mm 14mm;
            @bottom-right {{
                content: "Página " counter(page) " de " counter(pages);
                font-family: 'Inter', sans-serif;
                font-size: 7.5pt;
                color: #94a3b8;
            }}
        }}
        * {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
        body {{
            font-family: 'Inter', sans-serif;
            font-size: 8.5pt;
            line-height: 1.45;
            color: #1e293b;
            background: #fff;
            margin: 0;
            padding: 0;
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #0f172a;
            padding-bottom: 8px;
            margin-bottom: 12px;
        }}
        .brand {{ display: flex; align-items: center; gap: 10px; }}
        .logo-box {{
            width: 38px;
            height: 38px;
            background: linear-gradient(135deg, #0f172a 0%, #2563eb 100%);
            border-radius: 6px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #fff;
            font-weight: 900;
            font-size: 18px;
        }}
        .brand-text h1 {{
            margin: 0;
            font-size: 15pt;
            font-weight: 900;
            color: #0f172a;
            letter-spacing: -0.5px;
            line-height: 1;
        }}
        .brand-text h1 span {{ color: #2563eb; }}
        .brand-text p {{
            margin: 2px 0 0 0;
            font-size: 6.8pt;
            font-weight: 700;
            text-transform: uppercase;
            color: #64748b;
            letter-spacing: 0.6px;
        }}
        .meta-col {{ text-align: right; }}
        .badge {{
            background: #0f172a;
            color: #fff;
            font-size: 6.8pt;
            font-weight: 700;
            padding: 2px 7px;
            border-radius: 3px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            display: inline-block;
        }}
        .meta-text {{
            font-size: 6.8pt;
            color: #64748b;
            margin-top: 2px;
            font-family: 'JetBrains Mono', monospace;
        }}
        .title-box {{
            background: #f8fafc;
            border-left: 4px solid #2563eb;
            border-top: 1px solid #e2e8f0;
            border-right: 1px solid #e2e8f0;
            border-bottom: 1px solid #e2e8f0;
            padding: 9px 12px;
            border-radius: 0 5px 5px 0;
            margin-bottom: 12px;
        }}
        .title-box h2 {{
            margin: 0 0 2px 0;
            font-size: 11pt;
            font-weight: 800;
            color: #0f172a;
        }}
        .title-box p {{
            margin: 0;
            font-size: 7.8pt;
            color: #475569;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 8px;
            margin-bottom: 12px;
        }}
        .kpi {{
            background: #fff;
            border: 1px solid #e2e8f0;
            border-radius: 5px;
            padding: 6px 8px;
        }}
        .kpi.green {{ background: #f0fdf4; border-color: #bbf7d0; }}
        .kpi.blue {{ background: #eff6ff; border-color: #bfdbfe; }}
        .kpi-lbl {{
            font-size: 6.2pt;
            font-weight: 700;
            text-transform: uppercase;
            color: #64748b;
            margin-bottom: 2px;
        }}
        .kpi-val {{
            font-size: 10.5pt;
            font-weight: 800;
            color: #0f172a;
            font-family: 'JetBrains Mono', monospace;
        }}
        .kpi-sub {{
            font-size: 6.2pt;
            color: #64748b;
            margin-top: 1px;
        }}
        h3 {{
            font-size: 8.8pt;
            font-weight: 800;
            color: #0f172a;
            border-bottom: 1.5px solid #e2e8f0;
            padding-bottom: 3px;
            margin: 12px 0 6px 0;
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        h3 .tag {{
            background: #0f172a;
            color: #fff;
            font-size: 6.5pt;
            padding: 1px 5px;
            border-radius: 3px;
        }}
        .alert-box {{
            padding: 7px 10px;
            border-radius: 4px;
            font-size: 7.6pt;
            margin: 7px 0;
            line-height: 1.35;
        }}
        .alert-green {{ background: #f0fdf4; border-left: 3.5px solid #10b981; color: #065f46; }}
        .alert-blue {{ background: #eff6ff; border-left: 3.5px solid #3b82f6; color: #1e40af; }}
        .alert-amber {{ background: #fffbeb; border-left: 3.5px solid #f59e0b; color: #92400e; }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 7.4pt;
            margin: 6px 0 10px 0;
        }}
        th {{
            background: #0f172a;
            color: #fff;
            font-weight: 600;
            padding: 5px 7px;
            text-align: left;
        }}
        td {{
            padding: 4px 7px;
            border-bottom: 1px solid #e2e8f0;
        }}
        tr:nth-child(even) td {{ background: #f8fafc; }}
        ul {{
            margin: 4px 0 8px 18px;
            padding: 0;
            font-size: 7.8pt;
        }}
        li {{ margin-bottom: 3px; text-align: justify; }}
        .footer-note {{
            border-top: 1px solid #e2e8f0;
            padding-top: 5px;
            margin-top: 12px;
            font-size: 6.8pt;
            color: #94a3b8;
            display: flex;
            justify-content: space-between;
        }}
    </style>
</head>
<body>

    <!-- HEADER -->
    <div class="header">
        <div class="brand">
            <div class="logo-box">P</div>
            <div class="brand-text">
                <h1>PROSPECT<span>-ON</span></h1>
                <p>Engenharia de Custos & Inteligência em Licitações Públicas</p>
            </div>
        </div>
        <div class="meta-col">
            <div class="badge">Dossiê Técnico-Operacional #{d['cod']}</div>
            <div class="meta-text">{d['pncp']}</div>
        </div>
    </div>

    <!-- TITLE BOX -->
    <div class="title-box">
        <h2>{d['cod']} - {d['cidade'].upper()}: {d['unidade'].upper()}</h2>
        <p><strong>Órgão:</strong> {d['orgao']} | <strong>Modalidade:</strong> {d['modalidade']}</p>
    </div>

    <!-- KPI ROW -->
    <div class="kpi-grid">
        <div class="kpi blue">
            <div class="kpi-lbl">Valor Estimado</div>
            <div class="kpi-val">R$ {d['valor']:,.2f}</div>
            <div class="kpi-sub">Orçamento do Edital</div>
        </div>
        <div class="kpi green">
            <div class="kpi-lbl">Distância da Obra Ativa</div>
            <div class="kpi-val" style="color:#15803d; font-size:9.5pt;">{d['distancia'].split('(')[0].strip()}</div>
            <div class="kpi-sub">Mobilização Custo Zero</div>
        </div>
        <div class="kpi green">
            <div class="kpi-lbl">Exigência CREA / CAT</div>
            <div class="kpi-val" style="color:#15803d; font-size:9.5pt;">ISENTO</div>
            <div class="kpi-sub">Sem Exigência de CREA</div>
        </div>
        <div class="kpi green">
            <div class="kpi-lbl">Status Atestado Base Forte</div>
            <div class="kpi-val" style="color:#15803d; font-size:9.5pt;">100% APTO</div>
            <div class="kpi-sub">Atestado Delva 350 m²</div>
        </div>
    </div>

    <!-- SECTION 1 -->
    <h3><span class="tag">01</span> AUDITORIA DE HABILITAÇÃO & QUALIFICAÇÃO TÉCNICA</h3>
    <div class="alert-green">
        <strong>Veredito da Auditoria do Edital: 100% HABILITADO</strong><br>
        - <strong>Registro no CREA / CAU:</strong> <u>DISPENSADO</u> pelo órgão licitante para esta contratação.<br>
        - <strong>Atestado de Capacidade Técnica:</strong> O Atestado emitido pela empresa DELVA comprova a execução de <strong>350 m² de pintura, emassamento e lixamento manual</strong>, atendendo com folga a totalidade da exigência técnico-operacional.<br>
        - <strong>Habilitação Jurídica e Fiscal Base Forte:</strong> CNPJ 66.646.535/0001-42 com CNAEs compatíveis (43.30-4-04 Pintura e 43.30-4-99 Manutenção Predial), CNDs válidas e Balanço 2026.
    </div>

    <!-- SECTION 2 -->
    <h3><span class="tag">02</span> ESCOPO DETALHADO DOS SERVIÇOS</h3>
    <ul>
        {escopo_items}
    </ul>

    <!-- SECTION 3 -->
    <h3><span class="tag">03</span> LISTA QUANTITATIVA DE MATERIAIS & INSUMOS (ORÇAMENTO EDITAL)</h3>
    <table>
        <thead>
            <tr>
                <th>Insumo / Especificação Técnica</th>
                <th style="text-align:center;">Quantidade Estimada</th>
                <th>Aplicação / Fase da Obra</th>
            </tr>
        </thead>
        <tbody>
            {mat_rows}
        </tbody>
    </table>

    <!-- SECTION 4 -->
    <h3><span class="tag">04</span> VANTAGEM COMPETITIVA & ESTRATÉGIA DE LANCES</h3>
    <div class="alert-blue">
        <strong>Sinergia Logística Regional:</strong><br>
        {d['estrategia']}
    </div>

    <div class="footer-note">
        <span>Prospect-On Inteligência Licitatória | Dossiê de Oportunidade Microrregião Avanhandava/Penápolis</span>
        <span>Documento Confidencial - Uso Estratégico Interno</span>
    </div>

</body>
</html>
"""

# Render both Markdown and PDFs with Playwright
print("Gerando arquivos Markdown e PDFs A4 dos 5 Dossiês...")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()

    for d in dossiers:
        prefix = f"DOSSIE_{d['cod']}_{d['cidade'].split('/')[0].strip().upper().replace(' ', '_')}"
        
        # 1. Write Markdown
        md_path = os.path.join(output_dir, f"{prefix}.md")
        mat_text = "\n".join([f"| {m['item']} | {m['qtd']} | {m['aplicacao']} |" for m in d['materiais']])
        escopo_text = "\n".join([f"- {e}" for e in d['escopo']])
        
        md_content = f"""# PROSPECT-ON | DOSSIÊ EXECUTIVO DE LICITAÇÃO
**Oportunidade #{d['cod']}** - {d['cidade']}  
**Órgão Licitante:** {d['orgao']}  
**Unidade Beneficiária:** {d['unidade']}  
**Objeto:** {d['objeto']}  
**Valor Estimado:** R$ {d['valor']:,.2f}  
**Modalidade:** {d['modalidade']}  
**PNCP:** {d['pncp']}  
**Processo:** {d['processo']}  

---

## 1. AUDITORIA DE HABILITAÇÃO & QUALIFICAÇÃO TÉCNICA
* **Exigência de CREA / CAT:** **{d['exige_crea']}**
* **Status do Atestado Base Forte:** **{d['status_atestado']}**
* **Regularidade Fiscal e Jurídica:** CNPJ 66.646.535/0001-42 com CNAE 43.30-4-04 (Pintura de edifícios em geral) ativo, Certidão Conjunta Federal, FGTS, CNDT e Balanço de Abertura 2026 regulares.

---

## 2. ESCOPO DETALHADO DOS SERVIÇOS
{escopo_text}

---

## 3. LISTA QUANTITATIVA DE MATERIAIS DO EDITAL
| Insumo / Material Especificado | Quantidade Estimada | Aplicação no Canteiro |
| :--- | :---: | :--- |
{mat_text}

---

## 4. VANTAGEM LOGÍSTICA & ESTRATÉGIA DE LANCES
* **Localização vs. Obra Ativa:** {d['distancia']}
* **Estratégia Operacional:** {d['estrategia']}
"""
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        print(f"MD gerado: {md_path}")

        # 2. Render PDF A4 with Playwright
        pdf_path = os.path.join(output_dir, f"{prefix}.pdf")
        html_code = render_dossier_html(d)
        page.set_content(html_code)
        page.wait_for_load_state("networkidle")
        page.pdf(path=pdf_path, format="A4", print_background=True, margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"})
        print(f"PDF gerado com sucesso: {pdf_path}")

    browser.close()

print("\nTODOS OS 5 DOSSIÊS FORAM GERADOS COM SUCESSO!")
