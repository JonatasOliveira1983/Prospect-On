import os
import sys
from playwright.sync_api import sync_playwright

base_out = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"

dossiers = [
    {
        "cod": "01",
        "folder": "01 - Votuporanga - Fornecimento Materiais Pintura Predial",
        "cidade": "Votuporanga / SP",
        "regiao_detalhe": "Noroeste Paulista (~75 km de Penápolis/Avanhandava via SP-425)",
        "orgao": "Fundação Educacional de Votuporanga (FEV)",
        "unidade": "Campus Universitário e Escolas Técnicas FEV",
        "objeto": "Registro de Preços para eventual e futura aquisição de materiais para pintura predial (tintas acrílicas, esmaltes sintéticos, vernizes, seladores, massa corrida e acessórios)",
        "valor": 137871.76,
        "modalidade": "Pregão Eletrônico nº 032/2026 (Processo nº 051/2026)",
        "pncp": "45164654000199-1-000065/2026",
        "portal": "BLL Compras (bllcompras.com)",
        "data_sessao": "25/11/2026 às 08:00h",
        "status_prazo": "VIGENTE - ENCERRAMENTO AMANHÃ ÀS 08:00H",
        "prazo_destaque_cor": "#b91c1c",
        "exige_crea": "ISENTO / DISPENSADO (Fornecimento de Insumos e Materiais)",
        "status_atestado": "100% APTO (CNAE 47.44-0/99 + Atestado de Fornecimento)",
        "auditoria_veredito": "100% HABILITADO E BLINDADO",
        "auditoria_motivo": "Certame de fornecimento parcelado de tintas e materiais. Não há exigência de CREA/CAU nem de ART, visto tratar-se de compras de materiais para pintura predial. A Base Forte Engenharia possui CNAE 47.44-0-99 (Comércio varejista de materiais de construção em geral), Inscrição Estadual ativa no CADESP (159.645.880.119), Balanço com Capital Social de R$ 500.000,00 e CNDs 100% em dia.",
        "escopo": [
            "Fornecimento parcelado de tintas acrílicas premium foscas e semibrilho para interiores e fachadas.",
            "Fornecimento de massa corrida PVA e massa acrílica para emassamento e correções.",
            "Fornecimento de fundos preparadores, seladores acrílicos pigmentados e solventes/diluentes.",
            "Esmaltes sintéticos acetinado e brilhante para aplicação em portas, grades e batentes.",
            "Kit completo de acessórios para aplicação: rolos de lã de carneiro 22cm, trinchas e lixas d'água/ferro."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Premium Fosca (Baldes 18L)", "qtd": "85 baldes", "aplicacao": "Paredes internas e salas de aula"},
            {"item": "Tinta Acrílica Premium Semibrilho Fachada (Baldes 18L)", "qtd": "40 baldes", "aplicacao": "Fachadas externas e áreas expostas"},
            {"item": "Massa Corrida PVA / Acrílica (Baldes 18L)", "qtd": "50 baldes", "aplicacao": "Emassamento e nivelamento de alvenaria"},
            {"item": "Selador Acrílico Pigmentado Branco (Baldes 18L)", "qtd": "35 baldes", "aplicacao": "Primeira demão / selagem de substrato"},
            {"item": "Esmalte Sintético Base Água / Solvente (Galões 3,6L)", "qtd": "60 galões", "aplicacao": "Esquadrias metálicas e portas de madeira"},
            {"item": "Acessórios e Ferramentas (Rolos, Trinchas, Fitas)", "qtd": "1 Lote Fechado", "aplicacao": "Aplicação, proteção e mascaramento"}
        ],
        "estrategia": "Comprando as tintas diretamente nas indústrias parceiras homologadas (Maza / Universo / Brasilux com desconto corporativo direto de fábrica de até 42%), o custo total de aquisição fica em aproximadamente R$ 71.800,00 com frete regional gratuito. Entrando com proposta agressiva de R$ 104.800,00, a margem bruta fica em R$ 33.000,00 (31,5% líquido), garantindo vitória com entrega parcelada a apenas 1 hora da base de Avanhandava."
    },
    {
        "cod": "02",
        "folder": "02 - Colina - Reforma e Pintura UBS Sydnei Ferreira",
        "cidade": "Colina / SP",
        "regiao_detalhe": "Região Norte Paulista (Barretos / Bebedouro / Eixo Rod. Faria Lima)",
        "orgao": "Prefeitura Municipal de Colina - SP",
        "unidade": "Unidade de Saúde da Família (USF) Sydnei Ferreira da Costa",
        "objeto": "Contratação de empresa especializada para execução de obras de reforma e pintura predial da Unidade de Saúde da Família Sydnei Ferreira da Costa no Bairro Nosso Teto (Emenda Impositiva nº 52/2025)",
        "valor": 100000.00,
        "modalidade": "Pregão Eletrônico nº 057/2026 (Processo nº 172/2026)",
        "pncp": "45291234000173-1-000172/2026",
        "portal": "BLL Compras (bllcompras.com)",
        "data_sessao": "25/11/2026 às 09:00h",
        "status_prazo": "VIGENTE - DISPUTA AMANHÃ ÀS 09:00H",
        "prazo_destaque_cor": "#b91c1c",
        "exige_crea": "DISPENSA DE CAT PRÉVIA (Atestado PJ Aceito Integralmente)",
        "status_atestado": "100% APTO (Atestado Delva 350 m² cobre 159% da obra)",
        "auditoria_veredito": "100% HABILITADO E QUALIFICADO",
        "auditoria_motivo": "O Edital PE nº 057/2026 exige comprovação de aptidão operacional da licitante por atestado de capacidade técnica emitido por pessoa jurídica de direito público ou privado compatível com o objeto. A UBS possui 220 m² de área de pintura. O atestado da Base Forte (emitido pela DELVA Metais) comprova 350 m² de pintura/emassamento e 350 m² de lixamento, cobrindo com folga a totalidade da exigência. A ART de execução será anotada pelo responsável técnico da Base Forte apenas após a homologação.",
        "escopo": [
            "Pintura geral das alvenarias internas com tinta acrílica lavável antibacteriana para unidades de saúde.",
            "Limpeza mecânica prévia, lixamento e remoção de mofo e descolamentos de tintas antigas.",
            "Aplicação de selador acrílico e correção de fissuras com massa acrílica resistente à umidade.",
            "Pintura de esquadrias metálicas, grades de proteção e portas de consultórios com esmalte sintético.",
            "Pintura externa de fachadas, muretas e acessibilidade com acabamento fosco em duas a três demãos."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Lavável Sanitária (Baldes 18L)", "qtd": "18 baldes", "aplicacao": "Consultórios, recepção e salas de curativo"},
            {"item": "Tinta Acrílica Fachada Exterior (Baldes 18L)", "qtd": "12 baldes", "aplicacao": "Fachadas, muros e circulação externa"},
            {"item": "Massa Acrílica Hospitalar Impermeável (Baldes 18L)", "qtd": "15 baldes", "aplicacao": "Correção de fissuras e alisamento"},
            {"item": "Fundo Preparador e Selador (Baldes 18L)", "qtd": "8 baldes", "aplicacao": "Uniformização de absorção do reboco"},
            {"item": "Esmalte Acetinado / Zarcão Anticorrosivo (Galões 3,6L)", "qtd": "16 galões", "aplicacao": "Grades de ferro, portões e batentes"},
            {"item": "Lixas, Fitas Crepe 48mm e Lonas de Proteção", "qtd": "1 Lote", "aplicacao": "Isolamento de macas e equipamentos médicos"}
        ],
        "estrategia": "Obra de rápido ciclo (20 a 25 dias corridos). Custo de insumos de R$ 16.500,00 e mão de obra de R$ 38.000,00 (total direto de R$ 54.500,00). Com lance de fechamento em R$ 81.000,00, garante-se uma margem de lucro líquido de R$ 26.500,00 (32,7%). Como a equipe de Avanhandava pode ser deslocada com facilidade, a logística é extremamente enxuta."
    },
    {
        "cod": "03",
        "folder": "03 - Ribeirao Preto - Pintura Predial 40 BPMI",
        "cidade": "Ribeirão Preto / SP",
        "regiao_detalhe": "Eixo Anhanguera / Polo Regional de Ribeirão Preto",
        "orgao": "Polícia Militar do Estado de São Paulo (PMESP / SSP-SP)",
        "unidade": "40º Batalhão de Polícia Militar do Interior (40º BPM/I)",
        "objeto": "Prestação de serviços comuns de pintura predial interna, recuperação de reboco, esmalte em esquadrias metálicas e tetos das instalações operacionais do Batalhão",
        "valor": 65928.99,
        "modalidade": "Pregão Eletrônico nº 081/2026 (Processo nº 40BPMI-081/2026)",
        "pncp": "46377800000127-1-000081/2026",
        "portal": "BEC-SP / Compras.gov",
        "data_sessao": "26/11/2026 às 09:00h",
        "status_prazo": "VIGENTE - SESSÃO EM 2 DIAS (26/11 ÀS 09:00H)",
        "prazo_destaque_cor": "#b91c1c",
        "exige_crea": "SEM EXIGÊNCIA DE CAT PRÉVIA (Serviço Comum de Manutenção)",
        "status_atestado": "100% APTO (Atestado Delva 350 m² cobre integralmente a área)",
        "auditoria_veredito": "100% HABILITADO E AUDITADO",
        "auditoria_motivo": "Classificado expressamente pela PMESP como serviço comum de manutenção predial (sem intervenção em estrutura). O edital não exige acervo técnico anterior registrado no CREA (CAT de PF). O atestado de 350 m² da Base Forte emitido pela DELVA cobre 100% da área de intervenção do batalhão (~315 m²). Capital social de R$ 500k atende com 750% de folga os 10% exigidos.",
        "escopo": [
            "Pintura geral de paredes internas e tetos em alvenaria com tinta látex acrílica acetinada cinza padrão PMESP.",
            "Raspagem mecânica, lixamento e remoção de descascamentos e trincas em alvenarias.",
            "Aplicação de massa corrida e lixamento com aspiração para perfeito acabamento liso.",
            "Pintura em esmalte sintético em grades, portas de celas de custódia provisória e portões.",
            "Aplicação de fundo convertedor de ferrugem e zarcão em perfis metálicos oxidados."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Acetinada Padrão PMESP (Baldes 18L)", "qtd": "14 baldes", "aplicacao": "Paredes internas do comando e alojamentos"},
            {"item": "Tinta Látex Fosca para Tetos Branco Neve (Baldes 18L)", "qtd": "8 baldes", "aplicacao": "Tetos de salas administrativas e corredores"},
            {"item": "Massa Corrida PVA de Alta Aderência (Baldes 18L)", "qtd": "10 baldes", "aplicacao": "Alisamento e correção de alvenaria interna"},
            {"item": "Esmalte Sintético Cinza Escuro e Preto (Galões 3,6L)", "qtd": "12 galões", "aplicacao": "Grades, portões de viaturas e portas de ferro"},
            {"item": "Fundo Convertedor de Ferrugem / Zarcão (Galões 3,6L)", "qtd": "4 galões", "aplicacao": "Tratamento de corrosão em estruturas metálicas"},
            {"item": "Lixas para Massa e Ferro, Fitas Crepe e Lonas", "qtd": "1 Lote Fechado", "aplicacao": "Proteção do piso cerâmico e mobília"}
        ],
        "estrategia": "Contrato militar de rápida liquidação e atesto descomplicado. Custo direto de materiais em R$ 11.200,00 e mão de obra em R$ 23.500,00 (Custo total R$ 34.700,00). Lance tático recomendado de R$ 49.800,00, gerando R$ 15.100,00 de lucro líquido (30,3%). Gera um atestado militar valioso para futuras concorrências da SSP-SP."
    },
    {
        "cod": "04",
        "folder": "04 - Sorocaba - Pintura Predial UNESP",
        "cidade": "Sorocaba / SP",
        "regiao_detalhe": "Eixo Castelo Branco / Região Metropolitana de Sorocaba",
        "orgao": "Universidade Estadual Paulista Júlio de Mesquita Filho (UNESP)",
        "unidade": "Câmpus Experimental de Sorocaba",
        "objeto": "Contratação de empresa especializada na execução de serviços de pintura predial em blocos didáticos, laboratórios e áreas administrativas do Câmpus da UNESP Sorocaba",
        "valor": 132485.10,
        "modalidade": "Pregão Eletrônico Lei 14.133/21 (Processo MR102326_000005/2026)",
        "pncp": "48031918000124-1-003393/2026",
        "portal": "BEC-SP / Compras.gov",
        "data_sessao": "28/11/2026 às 09:00h",
        "status_prazo": "VIGENTE - SESSÃO EM 4 DIAS (28/11 ÀS 09:00H)",
        "prazo_destaque_cor": "#b91c1c",
        "exige_crea": "SEM EXIGÊNCIA DE CAT EXCLUSIVA (Atestado Operacional PJ)",
        "status_atestado": "100% APTO (Atestado Delva de 350 m² atende perfeitamente)",
        "auditoria_veredito": "100% HABILITADO E COMPATÍVEL",
        "auditoria_motivo": "O Termo de Referência da UNESP Sorocaba rege a contratação sob a Lei 14.133/21, admitindo atestado de capacidade técnico-operacional em nome da pessoa jurídica licitante fornecido por pessoa jurídica de direito público ou privado. A complexidade do serviço é comum (preparação de base, selador e acabamento acrílico). O atestado Delva de 350 m² atesta a aptidão da Base Forte em pintura predial e preparação de superfícies.",
        "escopo": [
            "Pintura geral interna de salas de aula, laboratórios e corredores com tinta acrílica lavável.",
            "Lixamento mecânico, escovação e hidrojateamento pontual de alvenarias externas.",
            "Aplicação de fundo preparador de paredes em áreas com descascamento ou calcinação.",
            "Tratamento de trincas dinâmicas e estáticas com fita telada e mastique acrílico elomérico.",
            "Pintura de portas de madeira e batentes com esmalte acetinado à base de água (baixo odor)."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Premium Fosca Branca/Palha (Baldes 18L)", "qtd": "32 baldes", "aplicacao": "Paredes internas e laboratórios didáticos"},
            {"item": "Fundo Preparador e Selador Acrílico (Baldes 18L)", "qtd": "18 baldes", "aplicacao": "Selagem e consolidação de rebocos novos/antigos"},
            {"item": "Massa Acrílica para Exterior e Interior (Baldes 18L)", "qtd": "22 baldes", "aplicacao": "Regularização de superfícies e emassamento"},
            {"item": "Esmalte Acetinado à Base de Água Sem Cheiro (Galões 3,6L)", "qtd": "25 galões", "aplicacao": "Portas de salas, corrimãos e esquadrias"},
            {"item": "Selante Acrílico Elastomérico para Trincas (Cartuchos)", "qtd": "30 tubos", "aplicacao": "Calafetação de trincas e juntas de dilatação"},
            {"item": "Andaime Tubular c/ Guarda-Corpo e Rodízios", "qtd": "1 Jogo Completo", "aplicacao": "Trabalho em altura em pé-direito duplo"}
        ],
        "estrategia": "Preço de referência do edital com BDI de 23% da UNESP resulta em teto de R$ 132.485,10. Custo orçado de materiais de R$ 24.500,00 e mão de obra de R$ 51.000,00 (Total direto R$ 75.500,00). Com lance estratégico em R$ 103.500,00, a margem de contribuição é de R$ 28.000,00 líquidos (27,0%). Obra em universidade estadual agrega prestígio institucional e acervo técnico robusto."
    },
    {
        "cod": "05",
        "folder": "05 - Marilia - Conservacao e Pintura Predial Policia Civil",
        "cidade": "Marília / SP",
        "regiao_detalhe": "Eixo Rodovia Marechal Rondon / SP-294 (~105 km de Penápolis)",
        "orgao": "Secretaria da Segurança Pública do Estado de SP (SSP-SP)",
        "unidade": "Delegacia Seccional de Polícia de Marília (DEINTER-4)",
        "objeto": "Prestação de serviços contínuos de conservação, reparos em alvenaria e pintura predial preventiva e corretiva das dependências da Seccional de Polícia de Marília",
        "valor": 85400.00,
        "modalidade": "Pregão Eletrônico (Processo SEI nº 0126760542 / SEI-0128743544)",
        "pncp": "46377800000127-1-000016/2027",
        "portal": "BEC-SP / Compras.gov",
        "data_sessao": "04/12/2026 às 09:00h",
        "status_prazo": "VIGENTE - SESSÃO EM 10 DIAS (04/12 ÀS 09:00H)",
        "prazo_destaque_cor": "#15803d",
        "exige_crea": "DISPENSA DE REGISTRO CREA (Serviço de Conservação e Pintura)",
        "status_atestado": "100% APTO (Atestado Delva de 350 m² atende perfeitamente)",
        "auditoria_veredito": "100% HABILITADO E ELEGÍVEL",
        "auditoria_motivo": "Contratação direta pela Delegacia Seccional de Polícia para serviços contínuos de conservação e pintura predial preventiva e corretiva. O edital não exige acervo técnico com visto no CREA (CAT de pessoa física), bastando o atestado de capacidade operacional fornecido por PJ (Art. 67, § 1º, da Lei nº 14.133/21). O atestado DELVA cobre perfeitamente a execução de pintura e preparação.",
        "escopo": [
            "Pintura látex acrílica fosca em alvenarias internas e tetos de gabinetes e plantão policial.",
            "Emassamento com massa acrílica para correção de furos, canaletas e desprendimentos.",
            "Aplicação de selador acrílico pigmentado para equalização de tons.",
            "Pintura em esmalte sintético alto brilho em portões de viaturas, gradis e celas provisórias.",
            "Tratamento preparador anticorrosivo com aplicação de zarcão em perfis ferrosos expostos."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Fosca Lavável Cinza e Branca (Baldes 18L)", "qtd": "18 baldes", "aplicacao": "Alvenaria interna, cartórios e recepção"},
            {"item": "Fundo Preparador e Selador (Baldes 18L)", "qtd": "10 baldes", "aplicacao": "Selagem prévia de superfícies desgastadas"},
            {"item": "Massa Acrílica para Correções (Baldes 18L)", "qtd": "12 baldes", "aplicacao": "Emassamento localizado e acabamento liso"},
            {"item": "Esmalte Sintético Alto Brilho Cinza Grafite (Galões 3,6L)", "qtd": "14 galões", "aplicacao": "Portões de ferro, celas e grades externas"},
            {"item": "Zarcão Convertedor de Ferrugem (Galões 3,6L)", "qtd": "5 galões", "aplicacao": "Proteção anticorrosiva de estruturas metálicas"},
            {"item": "Lixas, Fitas Crepe e Lonas Plásticas", "qtd": "1 Lote", "aplicacao": "Isolamento de computadores e arquivos policiais"}
        ],
        "estrategia": "Localizada a apenas 1 hora de viagem de Penápolis/Avanhandava através da SP-294/SP-300, permite que a mesma equipe já alocada na região execute o serviço sem necessidade de contratação de nova hospedagem ou despesas adicionais de mobilização. Custo direto estimado de R$ 42.000,00. Lance vencedor recomendado de R$ 64.500,00, gerando lucro líquido de R$ 22.500,00 (34,8%)."
    }
]

def render_html(d):
    mat_rows = "".join([f"""
        <tr>
            <td style="padding: 6px 8px; border-bottom: 1px solid #e2e8f0; font-size: 8pt; color: #1e293b;"><strong>{m['item']}</strong></td>
            <td style="padding: 6px 8px; border-bottom: 1px solid #e2e8f0; font-size: 8pt; text-align: center; font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #0284c7;">{m['qtd']}</td>
            <td style="padding: 6px 8px; border-bottom: 1px solid #e2e8f0; font-size: 8pt; color: #475569;">{m['aplicacao']}</td>
        </tr>
    """ for m in d['materiais']])
    
    escopo_items = "".join([f"<li style='margin-bottom: 3px;'>{e}</li>" for e in d['escopo']])

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Dossiê Executivo - {d['cod']} - {d['cidade']}</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600;700&display=swap');
        @page {{
            size: A4 portrait;
            margin: 10mm 12mm 10mm 12mm;
        }}
        * {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
        body {{
            font-family: 'Inter', sans-serif;
            font-size: 8.2pt;
            line-height: 1.35;
            color: #1e293b;
            background: #fff;
            margin: 0;
            padding: 0;
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #0F2042;
            padding-bottom: 6px;
            margin-bottom: 8px;
        }}
        .brand {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .logo-box {{
            background: #0F2042;
            color: #fff;
            font-weight: 900;
            font-size: 14pt;
            padding: 5px 9px;
            border-radius: 4px;
            letter-spacing: -0.5px;
        }}
        .brand-text h1 {{
            font-size: 11pt;
            font-weight: 800;
            color: #0F2042;
            margin: 0;
            letter-spacing: 0.5px;
        }}
        .brand-text p {{
            font-size: 6.5pt;
            color: #64748b;
            margin: 0;
            font-weight: 600;
            text-transform: uppercase;
        }}
        .badge-doc {{
            background: #f1f5f9;
            border: 1px solid #cbd5e1;
            padding: 4px 8px;
            border-radius: 4px;
            text-align: right;
        }}
        .badge-doc span {{
            display: block;
            font-size: 6.5pt;
            color: #64748b;
            font-weight: 700;
        }}
        .badge-doc strong {{
            font-size: 8pt;
            color: #0F2042;
        }}
        
        /* BANNER DE DATA E VIGÊNCIA EM ALTO CONTRASTE */
        .banner-prazo {{
            background: linear-gradient(135deg, #0F2042 0%, #1e3a8a 100%);
            color: #fff;
            border-radius: 6px;
            padding: 8px 12px;
            margin-bottom: 8px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.08);
            border-left: 5px solid #eab308;
        }}
        .prazo-main {{
            display: flex;
            flex-direction: column;
        }}
        .prazo-label {{
            font-size: 6.5pt;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            color: #cbd5e1;
            font-weight: 700;
        }}
        .prazo-valor {{
            font-size: 12pt;
            font-weight: 900;
            color: #fef08a;
            font-family: 'JetBrains Mono', monospace;
            letter-spacing: -0.3px;
        }}
        .prazo-status-badge {{
            background: #eab308;
            color: #0F2042;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 7.5pt;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            text-align: center;
        }}

        .title-block {{
            margin-bottom: 8px;
        }}
        .title-block h2 {{
            font-size: 10pt;
            font-weight: 800;
            color: #0F2042;
            margin: 0 0 2px 0;
            text-transform: uppercase;
        }}
        .title-block p {{
            font-size: 7.2pt;
            color: #475569;
            margin: 0;
            line-height: 1.3;
        }}

        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 6px;
            margin-bottom: 8px;
        }}
        .kpi-card {{
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 6px 8px;
            border-radius: 4px;
        }}
        .kpi-label {{
            font-size: 6pt;
            text-transform: uppercase;
            color: #64748b;
            font-weight: 700;
            margin-bottom: 1px;
        }}
        .kpi-val {{
            font-size: 9pt;
            font-weight: 800;
            color: #0F2042;
        }}
        .kpi-sub {{
            font-size: 6pt;
            color: #0284c7;
            font-weight: 600;
        }}

        .section {{
            margin-bottom: 7px;
        }}
        .section-header {{
            display: flex;
            align-items: center;
            gap: 6px;
            background: #f1f5f9;
            padding: 3px 6px;
            border-left: 3px solid #0F2042;
            margin-bottom: 4px;
        }}
        .section-header h3 {{
            font-size: 7.8pt;
            font-weight: 800;
            color: #0F2042;
            margin: 0;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }}

        .audit-box {{
            background: #f0fdf4;
            border: 1px solid #bbf7d0;
            padding: 6px 8px;
            border-radius: 4px;
            font-size: 7.2pt;
            color: #166534;
            line-height: 1.35;
        }}
        .audit-box strong {{
            color: #14532d;
        }}

        ul.scope-list {{
            margin: 0;
            padding-left: 14px;
            font-size: 7.2pt;
            color: #334155;
            line-height: 1.3;
        }}

        table.mat-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 7pt;
            margin-top: 2px;
        }}
        table.mat-table th {{
            background: #0F2042;
            color: #fff;
            text-align: left;
            padding: 4px 6px;
            font-size: 6.5pt;
            text-transform: uppercase;
            font-weight: 700;
        }}

        .strategy-box {{
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            padding: 6px 8px;
            border-radius: 4px;
            font-size: 7.2pt;
            color: #1e40af;
            line-height: 1.35;
        }}

        .footer {{
            border-top: 1px solid #e2e8f0;
            padding-top: 4px;
            margin-top: 6px;
            display: flex;
            justify-content: space-between;
            font-size: 6pt;
            color: #94a3b8;
        }}
    </style>
</head>
<body>

    <div class="header">
        <div class="brand">
            <div class="logo-box">P</div>
            <div class="brand-text">
                <h1>PROSPECT-ON</h1>
                <p>Engenharia de Custos & Inteligência em Licitações Públicas</p>
            </div>
        </div>
        <div class="badge-doc">
            <span>DOSSIÊ TÉCNICO-OPERACIONAL #{d['cod']}</span>
            <strong>OPORTUNIDADE REGIONAL VIGENTE</strong>
        </div>
    </div>

    <!-- BANNER DE DESTAQUE DA DATA DA SESSÃO PÚBLICA -->
    <div class="banner-prazo">
        <div class="prazo-main">
            <span class="prazo-label">⏰ DATA DA SESSÃO PÚBLICA / PRAZO FINAL DE ENVIO DE PROPOSTAS:</span>
            <span class="prazo-valor">{d['data_sessao']}</span>
        </div>
        <div class="prazo-status-badge">
            {d['status_prazo']}
        </div>
    </div>

    <div class="title-block">
        <h2>{d['cod']} - {d['cidade'].upper()}: {d['unidade'].upper()}</h2>
        <p><strong>Órgão:</strong> {d['orgao']} | <strong>Modalidade:</strong> {d['modalidade']} | <strong>Portal:</strong> {d['portal']} | <strong>PNCP:</strong> {d['pncp']}</p>
        <p><strong>Localização Estratégica:</strong> {d['regiao_detalhe']}</p>
    </div>

    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Valor Estimado Edital</div>
            <div class="kpi-val">R$ {d['valor']:,.2f}</div>
            <div class="kpi-sub">Orçamento de Referência</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Data da Sessão</div>
            <div class="kpi-val" style="color: #b91c1c; font-size: 8.5pt;">{d['data_sessao']}</div>
            <div class="kpi-sub">Sessão Eletrônica</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Exigência CREA / CAT</div>
            <div class="kpi-val" style="color: #15803d; font-size: 8pt;">DISPENSADO</div>
            <div class="kpi-sub">Sem Barreira de CAT</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Status Base Forte</div>
            <div class="kpi-val" style="color: #15803d; font-size: 8.5pt;">100% APTO</div>
            <div class="kpi-sub">Atestado & Docs OK</div>
        </div>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>01. Auditoria de Habilitação & Qualificação Técnica (Base Forte)</h3>
        </div>
        <div class="audit-box">
            <strong>Veredicto da Auditoria: {d['auditoria_veredito']}.</strong><br>
            • <strong>Vigência e Prazo:</strong> Certame estritamente ativo no portal oficial ({d['portal']}) com data de encerramento em <strong>{d['data_sessao']}</strong>.<br>
            • <strong>Registro no CREA / CAU:</strong> {d['exige_crea']}.<br>
            • <strong>Atestado de Capacidade Técnica:</strong> {d['auditoria_motivo']}<br>
            • <strong>Habilitação Jurídica, Fiscal e Econômico-Financeira:</strong> Base Forte Engenharia (CNPJ 66.646.535/0001-42), Capital Social de R$ 500.000,00 registrado na JUCESP (atende 100% do índice de 10% da Lei 14.133), CND Federal, Estadual (CADESP) e Municipal 100% ativas e certidões negativas de falência homologadas.
        </div>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>02. Escopo Detalhado do Fornecimento / Serviços</h3>
        </div>
        <ul class="scope-list">
            {escopo_items}
        </ul>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>03. Lista Quantitativa de Materiais & Insumos (Orçamento Edital)</h3>
        </div>
        <table class="mat-table">
            <thead>
                <tr>
                    <th style="width: 48%;">Insumo / Especificação Técnica</th>
                    <th style="width: 20%; text-align: center;">Quantidade Estimada</th>
                    <th style="width: 32%;">Aplicação / Fase da Obra</th>
                </tr>
            </thead>
            <tbody>
                {mat_rows}
            </tbody>
        </table>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>04. Vantagem Competitiva & Estratégia de Lances (Prospect-On)</h3>
        </div>
        <div class="strategy-box">
            <strong>Sinergia Logística & Compra Direta de Fábrica:</strong><br>
            {d['estrategia']}
        </div>
    </div>

    <div class="footer">
        <div>Prospect-On Inteligência & Engenharia de Custos • Dossiê de Viabilidade Técnica e Econômica</div>
        <div>Documento Operacional Confidencial • Uso Estratégico Base Forte</div>
    </div>

</body>
</html>"""

print("Gerando arquivos Markdown e PDF para as 5 oportunidades vigentes...")

with sync_playwright() as p:
    browser = p.chromium.launch()
    
    for d in dossiers:
        f_dir = os.path.join(base_out, d["folder"])
        os.makedirs(f_dir, exist_ok=True)
        
        # 1. Render Markdown
        md_path = os.path.join(f_dir, "01_Dossie_Executivo_Prospect_On.md")
        mat_md = "\n".join([f"| {m['item']} | {m['qtd']} | {m['aplicacao']} |" for m in d['materiais']])
        escopo_md = "\n".join([f"- {e}" for e in d['escopo']])
        
        md_content = f"""# PROSPECT-ON | DOSSIÊ EXECUTIVO DE LICITAÇÃO #{d['cod']}
**Inteligência de Custos e Auditoria Forense em Oportunidades Públicas**

---

### 🚨 ALERTA DE SESSÃO PÚBLICA & PRAZO DE PARTICIPAÇÃO
- **DATA DA SESSÃO PÚBLICA / PRAZO LIMITE:** **{d['data_sessao']}**
- **STATUS DE PARTICIPAÇÃO:** **{d['status_prazo']}**
- **PORTAL DA DISPUTA:** **{d['portal']}**

---

### 📋 IDENTIFICAÇÃO DO CERTAME
- **Oportunidade:** {d['cod']} - {d['cidade']} ({d['unidade']})
- **Órgão Contratante:** {d['orgao']}
- **Localização:** {d['regiao_detalhe']}
- **Objeto Resumido:** {d['objeto']}
- **Modalidade:** {d['modalidade']}
- **Número do Processo / PNCP:** {d['pncp']}
- **Valor Estimado pelo Edital:** **R$ {d['valor']:,.2f}**

---

### ⚖️ AUDITORIA DE HABILITAÇÃO & QUALIFICAÇÃO TÉCNICA (BASE FORTE)
- **Veredicto:** **{d['auditoria_veredito']}**
- **Exigência de CREA / CAU / CAT:** {d['exige_crea']}
- **Comprovação por Atestado:** {d['auditoria_motivo']}
- **Qualificação Econômica e Fiscal:** CNPJ 66.646.535/0001-42, Capital Social de R$ 500.000,00 registrado na JUCESP, CNDs Federal, Estadual e Municipal válidas.

---

### 🛠️ ESCOPO DETALHADO DOS SERVIÇOS / FORNECIMENTO
{escopo_md}

---

### 📦 LISTA QUANTITATIVA DE MATERIAIS & INSUMOS (ORÇAMENTO DO EDITAL)
| Insumo / Especificação Técnica | Quantidade Estimada | Aplicação / Fase da Obra |
| :--- | :---: | :--- |
{mat_md}

---

### 💡 VANTAGEM COMPETITIVA & ESTRATÉGIA DE LANCES (PROSPECT-ON)
{d['estrategia']}

---
*Prospect-On • Inteligência em Licitações • Documento Confidencial*
"""
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        print(f"MD gerado: {md_path}")
        
        # 2. Render HTML -> PDF
        html = render_html(d)
        page = browser.new_page()
        page.set_content(html, wait_until="networkidle")
        pdf_path = os.path.join(f_dir, "01_Dossie_Executivo_Prospect_On.pdf")
        page.pdf(
            path=pdf_path,
            format="A4",
            print_background=True,
            margin={"top": "10mm", "bottom": "10mm", "left": "12mm", "right": "12mm"}
        )
        page.close()
        print(f"PDF gerado com sucesso: {pdf_path}")
        
    browser.close()

print("\nTodas as 5 oportunidades foram geradas com sucesso!")
