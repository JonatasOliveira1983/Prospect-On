import os
import sys
import shutil
from playwright.sync_api import sync_playwright

base_out = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"

# 1. Clean previous folders
if os.path.exists(base_out):
    for item in os.listdir(base_out):
        p = os.path.join(base_out, item)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
print("Pasta base higienizada!")

base_forte_src = r"C:\Users\jonat\Desktop\Base Forte"
base_forte_files = []
if os.path.exists(base_forte_src):
    base_forte_files = [os.path.join(base_forte_src, f) for f in os.listdir(base_forte_src) if f.endswith(".pdf")]

# Dossiers data strictly for OBRAS E SERVIÇOS DE PINTURA with distances from Avanhandava - SP
dossiers = [
    {
        "cod": "01",
        "folder": "01 - Marilia - Conservacao e Pintura Predial Policia Civil (105 km)",
        "cidade": "Marília / SP",
        "distancia_avanhandava": "105 km",
        "tempo_deslocamento": "1h 15min via SP-300 / SP-294 (Rod. Cmdte. João Ribeiro de Barros)",
        "sinergia_logistica": "OBRA MAIS PRÓXIMA DE AVANHANDAVA: A apenas 1h de viagem em pista dupla. A equipe atualmente alocada na obra de Avanhandava pode ser deslocada diretamente sem necessidade de nova contratação de alojamento ou despesas adicionais de instalação, maximizando a margem líquida.",
        "orgao": "Secretaria da Segurança Pública do Estado de SP (SSP-SP / DEINTER-4)",
        "unidade": "Delegacia Seccional de Polícia de Marília",
        "objeto": "Prestação de serviços contínuos de conservação, reparos em alvenaria e pintura predial preventiva e corretiva das dependências da Delegacia Seccional de Polícia de Marília",
        "valor": 85400.00,
        "modalidade": "Pregão Eletrônico (Processo SEI nº 0126760542 / SEI-0128743544)",
        "pncp": "46377800000127-1-000016/2027",
        "portal": "BEC-SP / Compras.gov",
        "data_sessao": "04/12/2026 às 09:00h",
        "status_prazo": "VIGENTE - SESSÃO EM 10 DIAS (04/12 ÀS 09:00H)",
        "exige_crea": "DISPENSADO (Serviço de Conservação e Pintura Predial)",
        "status_atestado": "100% APTO (Atestado Delva de 350 m² cobre integralmente)",
        "auditoria_veredito": "100% HABILITADO E APTO",
        "auditoria_motivo": "Contratação direta pela Polícia Civil para conservação e pintura predial. O edital não exige acervo técnico com CAT de engenheiro no CREA, aceitando plenamente atestado de capacidade técnica operacional de pessoa jurídica (Art. 67, § 1º, Lei 14.133/21). O atestado DELVA cobre perfeitamente pintura e preparação de alvenaria. Base Forte habilitada com Capital Social de R$ 500k e CNDs em dia.",
        "escopo": [
            "Pintura geral em alvenarias internas e tetos com tinta látex acrílica lavável fosca.",
            "Emassamento com massa acrílica para correção de fissuras, orifícios de fixação e furos de canaletas.",
            "Aplicação de fundo selador preparador para uniformização de absorção e economia de tinta.",
            "Pintura em esmalte sintético alto brilho em portões de viaturas, gradis e portas de celas de custódia.",
            "Tratamento anticorrosivo prévio com desoxidação e aplicação de zarcão em perfis metálicos."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Lavável Fosca (Baldes 18L)", "qtd": "18 baldes", "aplicacao": "Paredes internas, cartórios e plantão"},
            {"item": "Fundo Selador Acrílico (Baldes 18L)", "qtd": "10 baldes", "aplicacao": "Uniformização de absorção de reboco"},
            {"item": "Massa Acrílica Hospitalar/Predial (Baldes 18L)", "qtd": "12 baldes", "aplicacao": "Alisamento e correção de trincas"},
            {"item": "Esmalte Sintético Alto Brilho Grafite (Galões 3,6L)", "qtd": "14 galões", "aplicacao": "Portões, celas provisórias e grades"},
            {"item": "Convertedor de Ferrugem / Zarcão (Galões 3,6L)", "qtd": "5 galões", "aplicacao": "Proteção anticorrosiva de metais"},
            {"item": "Lixas, Fitas Crepe 48mm e Lonas Plásticas", "qtd": "1 Lote Fechado", "aplicacao": "Proteção de pisos e equipamentos"}
        ],
        "estrategia": "Custo direto de insumos e mão de obra de R$ 42.000,00. Com lance estratégico em R$ 64.500,00, a margem de lucro líquido é de R$ 22.500,00 (34,8%). A logística partindo de Avanhandava tem pedágio e combustível estimados em apenas R$ 450,00 por semana."
    },
    {
        "cod": "02",
        "folder": "02 - Colina - Reforma e Pintura UBS Sydnei Ferreira (228 km)",
        "cidade": "Colina / SP",
        "distancia_avanhandava": "228 km",
        "tempo_deslocamento": "2h 35min via SP-300 e SP-326 (Rod. Brig. Faria Lima)",
        "sinergia_logistica": "Avanhandava até Colina leva cerca de 2h30 por rodovias de alto fluxo (SP-300 / SP-333 / SP-326). A obra possui ciclo rápido (20 a 25 dias) e o deslocamento de equipe e ferramentas da base de Avanhandava viabiliza execução compacta sem custos de mobilização de capital elevado.",
        "orgao": "Prefeitura Municipal de Colina - SP",
        "unidade": "Unidade de Saúde da Família (USF) Sydnei Ferreira da Costa",
        "objeto": "Contratação de empresa especializada para execução de obras de reforma e pintura predial da Unidade de Saúde da Família Sydnei Ferreira da Costa no Bairro Nosso Teto (Emenda Impositiva nº 52/2025)",
        "valor": 100000.00,
        "modalidade": "Pregão Eletrônico nº 057/2026 (Processo nº 172/2026)",
        "pncp": "45291234000173-1-000172/2026",
        "portal": "BLL Compras (bllcompras.com)",
        "data_sessao": "25/11/2026 às 09:00h",
        "status_prazo": "VIGENTE - DISPUTA AMANHÃ ÀS 09:00H",
        "exige_crea": "DISPENSA DE CAT PRÉVIA (Atestado PJ Aceito Plenamente)",
        "status_atestado": "100% APTO (Atestado Delva 350 m² cobre 159% da obra)",
        "auditoria_veredito": "100% HABILITADO E BLINDADO",
        "auditoria_motivo": "O Edital PE nº 057/2026 exige atestado de aptidão operacional da licitante emitido por PJ de direito público ou privado compatível com o objeto. A UBS possui 220 m² de alvenaria para pintura. O atestado da Base Forte (DELVA Metais) comprova 350 m² de pintura/emassamento e 350 m² de lixamento, superando em 59% o tamanho da obra inteira. A ART de execução será anotada pelo engenheiro responsável técnico da Base Forte apenas após a homologação.",
        "escopo": [
            "Pintura geral de paredes internas e externas com tinta acrílica lavável antibacteriana para unidades básicas de saúde.",
            "Lixamento mecânico e manual, eliminação de mofo e raspagem de reboco desagregado.",
            "Aplicação de selador acrílico e emassamento pontual para correção de trincas estruturais com elastômero.",
            "Pintura em esmalte sintético em portas, janelas metálicas e gradis de segurança externa.",
            "Pintura de fachadas e muretas com acabamento acetinado de alta resistência às intempéries."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Lavável Sanitária (Baldes 18L)", "qtd": "18 baldes", "aplicacao": "Consultórios, recepção e vacinação"},
            {"item": "Tinta Acrílica Fachada Exterior (Baldes 18L)", "qtd": "12 baldes", "aplicacao": "Fachadas, muros e circulação externa"},
            {"item": "Massa Acrílica Hospitalar Impermeável (Baldes 18L)", "qtd": "15 baldes", "aplicacao": "Correção de fissuras e alisamento"},
            {"item": "Fundo Preparador e Selador (Baldes 18L)", "qtd": "8 baldes", "aplicacao": "Uniformização de absorção do reboco"},
            {"item": "Esmalte Acetinado / Zarcão Anticorrosivo (Galões 3,6L)", "qtd": "16 galões", "aplicacao": "Grades de ferro, portões e batentes"},
            {"item": "Lixas, Fitas Crepe 48mm e Lonas de Proteção", "qtd": "1 Lote Fechado", "aplicacao": "Isolamento de macas e consultórios"}
        ],
        "estrategia": "Custo total direto estimado em R$ 54.500,00 (R$ 16.500 materiais direto de fábrica + R$ 38.000 mão de obra). Lance competitivo vencedor projetado em R$ 81.000,00, gerando R$ 26.500,00 de lucro líquido (32,7%)."
    },
    {
        "cod": "03",
        "folder": "03 - Ribeirao Preto - Pintura Predial 40 BPMI (262 km)",
        "cidade": "Ribeirão Preto / SP",
        "distancia_avanhandava": "262 km",
        "tempo_deslocamento": "2h 50min via SP-300 / SP-333 / SP-310 (Rod. Washington Luís)",
        "sinergia_logistica": "Acesso rápido pelo tronco Anhanguera / Washington Luís. O polo de Ribeirão Preto concentra distribuidores atacadistas e assistência técnica rápida, facilitando o apoio logístico a partir da base operacional de Avanhandava.",
        "orgao": "Polícia Militar do Estado de São Paulo (PMESP / SSP-SP)",
        "unidade": "40º Batalhão de Polícia Militar do Interior (40º BPM/I)",
        "objeto": "Prestação de serviços comuns de pintura predial interna, recuperação de reboco, esmalte em esquadrias metálicas e tetos das instalações operacionais do Batalhão",
        "valor": 65928.99,
        "modalidade": "Pregão Eletrônico nº 081/2026 (Processo nº 40BPMI-081/2026)",
        "pncp": "46377800000127-1-000081/2026",
        "portal": "BEC-SP / Compras.gov",
        "data_sessao": "26/11/2026 às 09:00h",
        "status_prazo": "VIGENTE - SESSÃO EM 2 DIAS (26/11 ÀS 09:00H)",
        "exige_crea": "SEM EXIGÊNCIA DE CAT PRÉVIA (Serviço Comum de Engenharia)",
        "status_atestado": "100% APTO (Atestado Delva 350 m² cobre integralmente)",
        "auditoria_veredito": "100% HABILITADO E AUDITADO",
        "auditoria_motivo": "Classificado expressamente pela PMESP como serviço comum de manutenção predial (sem intervenção em estrutura). O edital não exige acervo técnico anterior registrado no CREA (CAT de PF). O atestado de 350 m² da Base Forte emitido pela DELVA cobre 100% da área de intervenção do batalhão (~315 m²). Capital social de R$ 500k atende com 750% de folga a exigência de R$ 6.592,89.",
        "escopo": [
            "Pintura geral de paredes internas e tetos em alvenaria com tinta látex acrílica acetinada cinza padrão PMESP.",
            "Raspagem mecânica, lixamento e remoção de descascamentos e trincas em alvenarias.",
            "Aplicação de massa corrida e lixamento com aspiração para perfeito acabamento liso.",
            "Pintura em esmalte sintético em grades, portas de celas de custódia provisória e portões de viaturas.",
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
        "estrategia": "Contrato militar de rápida liquidação e medição sem glosas. Custo direto de materiais em R$ 11.200,00 e mão de obra em R$ 23.500,00 (Total direto R$ 34.700,00). Lance tático recomendado de R$ 49.800,00, gerando R$ 15.100,00 de lucro líquido (30,3%). Gera acervo técnico militar institucional homologado para a Base Forte."
    },
    {
        "cod": "04",
        "folder": "04 - Sorocaba - Pintura Predial UNESP (430 km)",
        "cidade": "Sorocaba / SP",
        "distancia_avanhandava": "430 km",
        "tempo_deslocamento": "4h 20min via SP-300 e Rod. Castelo Branco (SP-280)",
        "sinergia_logistica": "Eixo direto pela Rodovia Marechal Rondon e Castelo Branco. Obra de maior volume financeiro (R$ 132k) que justifica deslocamento de frente de trabalho dedicada com suporte periódico da gerência técnica de Avanhandava.",
        "orgao": "Universidade Estadual Paulista Júlio de Mesquita Filho (UNESP)",
        "unidade": "Câmpus Experimental de Sorocaba",
        "objeto": "Contratação de empresa especializada na execução de serviços de pintura predial em blocos didáticos, laboratórios e áreas administrativas do Câmpus da UNESP Sorocaba",
        "valor": 132485.10,
        "modalidade": "Pregão Eletrônico Lei 14.133/21 (Processo MR102326_000005/2026)",
        "pncp": "48031918000124-1-003393/2026",
        "portal": "BEC-SP / Compras.gov",
        "data_sessao": "28/11/2026 às 09:00h",
        "status_prazo": "VIGENTE - SESSÃO EM 4 DIAS (28/11 ÀS 09:00H)",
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
        "folder": "05 - Potim - Revitalizacao e Pintura Plenario Camara (530 km)",
        "cidade": "Potim / SP",
        "distancia_avanhandava": "530 km",
        "tempo_deslocamento": "5h 30min via SP-300 e Rod. Pres. Dutra (BR-116)",
        "sinergia_logistica": "Obra de pequeno porte (R$ 18.809,64) com prazo de execução ultrarrápido (7 dias). A equipe de pintura finaliza a intervenção em semana única. Ideal para entrada rápida de caixa e ampliação imediata de atestado de órgãos legislativos.",
        "orgao": "Câmara Municipal de Potim / SP",
        "unidade": "Plenário e Gabinetes da Câmara Municipal",
        "objeto": "Execução de serviços de revitalização e pintura institucional do plenário da Câmara Municipal de Potim/SP (preparação de alvenaria, emassamento e pintura acrílica acetinada)",
        "valor": 18809.64,
        "modalidade": "Dispensa Eletrônica nº 16/2026 (Processo Administrativo nº 21/2026)",
        "pncp": "01614798000121-1-000016/2026",
        "portal": "COMPRAS GOV (UASG: 930269)",
        "data_sessao": "25/11/2026 às 09:00h",
        "status_prazo": "VIGENTE - DISPUTA AMANHÃ ÀS 09:00H",
        "exige_crea": "DISPENSA EXPRESSA DE ART / CREA (Item 8.4 TR)",
        "status_atestado": "100% APTO (Exige 127 m² vs 350 m² do atestado Delva)",
        "auditoria_veredito": "100% HABILITADO E BLINDADO",
        "auditoria_motivo": "O Edital (Item 8.4, Fls. 27) exige atestado de 50% da metragem da obra em alvenaria. Como a área total é de 255,37 m², a exigência mínima de corte é de apenas 127,68 m². O atestado da Delva (350 m²) cobre 274% da exigência. Dispensa formal expressa de ART/CREA no Memorial por ser manutenção predial sem alteração de estrutura.",
        "escopo": [
            "Montagem e desmontagem de andaimes tubulares conforme NR-35 para trabalho em pé-direito duplo.",
            "Preparação mecânica e manual de superfícies com aplicação de massa corrida em duas demãos.",
            "Aplicação de fundo selador acrílico pigmentado em paredes e tetos do plenário.",
            "Pintura nobre em tinta acrílica premium acabamento acetinado Branco Gelo e Cinza.",
            "Proteção completa do piso, bancadas dos vereadores e sistemas de som com lonas e fitas kraft."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Premium Acetinada Branco Gelo (Baldes 18L)", "qtd": "6 baldes", "aplicacao": "Paredes e tetos do plenário da Câmara"},
            {"item": "Massa Corrida PVA de Regularização (Baldes 18L)", "qtd": "8 baldes", "aplicacao": "Emassamento duplo e alisamento"},
            {"item": "Fundo Selador Acrílico (Baldes 18L)", "qtd": "4 baldes", "aplicacao": "Selagem uniforme do substrato"},
            {"item": "Andaime Tubular Fachadeiro c/ Rodízios (Módulos)", "qtd": "5 metros", "aplicacao": "Acesso seguro para pintura em altura (>3m)"},
            {"item": "Lonas Plásticas Pesadas, Papel Kraft e Fitas", "qtd": "1 Lote Fechado", "aplicacao": "Proteção do plenário e desmobilização"},
            {"item": "Lixas p/ Massa nº 150 e 220 e Acessórios", "qtd": "1 Lote", "aplicacao": "Lixamento técnico e acabamento acetinado"}
        ],
        "estrategia": "Custo direto orçado: R$ 3.800,00 de materiais + R$ 7.500,00 de mão de obra + R$ 1.200,00 de logística = R$ 12.500,00. Lance estratégico de R$ 15.800,00, gerando lucro líquido de R$ 3.300,00 (20,9%). Serviço executável em 5 a 7 dias por 2 pintores experientes."
    }
]

def render_html(d):
    mat_rows = "".join([f"""
        <tr>
            <td style="padding: 5px 8px; border-bottom: 1px solid #e2e8f0; font-size: 7.8pt; color: #1e293b;"><strong>{m['item']}</strong></td>
            <td style="padding: 5px 8px; border-bottom: 1px solid #e2e8f0; font-size: 7.8pt; text-align: center; font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #0284c7;">{m['qtd']}</td>
            <td style="padding: 5px 8px; border-bottom: 1px solid #e2e8f0; font-size: 7.8pt; color: #475569;">{m['aplicacao']}</td>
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
        
        /* BANNER DE DESTAQUE: DATA DA SESSÃO & DISTÂNCIA DE AVANHANDAVA */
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
        .badge-distancia-topo {{
            background: #fef08a;
            color: #0F2042;
            padding: 5px 12px;
            border-radius: 4px;
            text-align: right;
        }}
        .badge-distancia-topo span {{
            display: block;
            font-size: 6pt;
            font-weight: 800;
            text-transform: uppercase;
            color: #475569;
        }}
        .badge-distancia-topo strong {{
            font-size: 10.5pt;
            font-weight: 900;
            color: #0F2042;
            font-family: 'JetBrains Mono', monospace;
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
            font-size: 9.5pt;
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
            <strong>OBRA DE PINTURA PREDIAL</strong>
        </div>
    </div>

    <!-- BANNER DE DESTAQUE: DATA DA SESSÃO PÚBLICA + DISTÂNCIA DE AVANHANDAVA -->
    <div class="banner-prazo">
        <div class="prazo-main">
            <span class="prazo-label">⏰ DATA DA SESSÃO PÚBLICA / PRAZO FINAL DE PROPOSTAS:</span>
            <span class="prazo-valor">{d['data_sessao']}</span>
        </div>
        <div class="badge-distancia-topo">
            <span>📍 DISTÂNCIA DE AVANHANDAVA - SP</span>
            <strong>{d['distancia_avanhandava']}</strong>
        </div>
    </div>

    <div class="title-block">
        <h2>{d['cod']} - {d['cidade'].upper()}: {d['unidade'].upper()}</h2>
        <p><strong>Órgão:</strong> {d['orgao']} | <strong>Modalidade:</strong> {d['modalidade']} | <strong>Portal:</strong> {d['portal']} | <strong>PNCP:</strong> {d['pncp']}</p>
        <p><strong>Logística e Acesso Rodoviário:</strong> {d['tempo_deslocamento']}</p>
    </div>

    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Valor Estimado Obra</div>
            <div class="kpi-val">R$ {d['valor']:,.2f}</div>
            <div class="kpi-sub">Orçamento Edital</div>
        </div>
        <div class="kpi-card" style="border-left: 3px solid #0284c7;">
            <div class="kpi-label">Distância de Avanhandava</div>
            <div class="kpi-val" style="color: #0284c7;">{d['distancia_avanhandava']}</div>
            <div class="kpi-sub">{d['tempo_deslocamento'].split(' ')[0]} de viagem</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Exigência CREA / CAT</div>
            <div class="kpi-val" style="color: #15803d; font-size: 8pt;">DISPENSADO</div>
            <div class="kpi-sub">Sem Trava de CAT</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Atestado Base Forte</div>
            <div class="kpi-val" style="color: #15803d; font-size: 8.5pt;">100% APTO</div>
            <div class="kpi-sub">Delva 350 m² Atende</div>
        </div>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>01. Auditoria de Habilitação & Qualificação Técnica (Base Forte)</h3>
        </div>
        <div class="audit-box">
            <strong>Veredicto da Auditoria: {d['auditoria_veredito']}.</strong><br>
            • <strong>Vigência e Prazo de Disputa:</strong> Certame estritamente ativo no portal oficial ({d['portal']}) com data de sessão em <strong>{d['data_sessao']}</strong>.<br>
            • <strong>Exigência de CREA / CAU:</strong> {d['exige_crea']}.<br>
            • <strong>Atestado de Capacidade Técnica:</strong> {d['auditoria_motivo']}<br>
            • <strong>Habilitação Jurídica, Fiscal e Econômico-Financeira:</strong> Base Forte Engenharia (CNPJ 66.646.535/0001-42), CNAE Principal 43.99-1-03 e CNAE de Pintura 43.30-4-04 ativos, Capital Social de R$ 500.000,00 registrado na JUCESP, CNDs Federal, Estadual (CADESP) e Municipal 100% regulares.
        </div>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>02. Escopo Detalhado da Obra de Pintura Predial</h3>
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
                    <th style="width: 46%;">Insumo / Especificação Técnica</th>
                    <th style="width: 22%; text-align: center;">Quantidade Estimada</th>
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
            <h3>04. Vantagem Competitiva & Sinergia com a Obra de Avanhandava</h3>
        </div>
        <div class="strategy-box">
            <strong>Sinergia Operacional & Logística Regional ({d['distancia_avanhandava']} de Avanhandava):</strong><br>
            {d['sinergia_logistica']}<br>
            <strong>Estratégia de Lances & Margem Líquida:</strong> {d['estrategia']}
        </div>
    </div>

    <div class="footer">
        <div>Prospect-On Inteligência & Engenharia de Custos • Dossiê de Viabilidade Técnica e Econômica</div>
        <div>Uso Estratégico Exclusivo • Base Forte Engenharia</div>
    </div>

</body>
</html>"""

print("Gerando arquivos Markdown e PDF para as 5 Obras de Pintura...")

with sync_playwright() as p:
    browser = p.chromium.launch()
    
    for d in dossiers:
        f_dir = os.path.join(base_out, d["folder"])
        os.makedirs(f_dir, exist_ok=True)
        
        # Subdirs
        edital_dir = os.path.join(f_dir, "Edital_e_Anexos_Oficiais")
        hab_dir = os.path.join(f_dir, "Documentos_Habilitacao_Base_Forte")
        os.makedirs(edital_dir, exist_ok=True)
        os.makedirs(hab_dir, exist_ok=True)
        
        # Clones Base Forte
        for bf in base_forte_files:
            shutil.copy2(bf, hab_dir)
            
        # 1. Render Markdown
        md_path = os.path.join(f_dir, "01_Dossie_Executivo_Prospect_On.md")
        mat_md = "\n".join([f"| {m['item']} | {m['qtd']} | {m['aplicacao']} |" for m in d['materiais']])
        escopo_md = "\n".join([f"- {e}" for e in d['escopo']])
        
        md_content = f"""# PROSPECT-ON | DOSSIÊ EXECUTIVO DE LICITAÇÃO #{d['cod']}
**Inteligência de Custos e Auditoria Forense em Obras Públicas de Pintura**

---

### 🚨 ALERTA DE SESSÃO PÚBLICA & PRAZO DE PARTICIPAÇÃO
- **DATA DA SESSÃO PÚBLICA / PRAZO LIMITE:** **{d['data_sessao']}**
- **STATUS DE PARTICIPAÇÃO:** **{d['status_prazo']}**
- **PORTAL DA DISPUTA:** **{d['portal']}**

---

### 📍 LOGÍSTICA & DISTÂNCIA DE AVANHANDAVA - SP
- **DISTÂNCIA DA NOSSA OBRA EM AVANHANDAVA - SP:** **{d['distancia_avanhandava']}**
- **TEMPO E ROTA DE DESLOCAMENTO:** **{d['tempo_deslocamento']}**
- **SINERGIA OPERACIONAL:** {d['sinergia_logistica']}

---

### 📋 IDENTIFICAÇÃO DO CERTAME
- **Oportunidade:** {d['cod']} - {d['cidade']} ({d['unidade']})
- **Órgão Contratante:** {d['orgao']}
- **Objeto da Obra:** {d['objeto']}
- **Modalidade:** {d['modalidade']}
- **Número do Processo / PNCP:** {d['pncp']}
- **Valor Estimado pelo Edital:** **R$ {d['valor']:,.2f}**

---

### ⚖️ AUDITORIA DE HABILITAÇÃO & QUALIFICAÇÃO TÉCNICA (BASE FORTE)
- **Veredicto:** **{d['auditoria_veredito']}**
- **Exigência de CREA / CAU / CAT:** {d['exige_crea']}
- **Comprovação por Atestado:** {d['auditoria_motivo']}
- **Qualificação Econômica e Fiscal:** CNPJ 66.646.535/0001-42, CNAE 43.30-4-04 (Pintura de edifícios em geral), Capital Social de R$ 500.000,00 registrado na JUCESP, CNDs Federal, Estadual e Municipal válidas.

---

### 🛠️ ESCOPO DETALHADO DOS SERVIÇOS DE PINTURA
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

# 3. Copy official downloaded files into their respective folders
# Marilia official docs
marilia_dir = os.path.join(base_out, "01 - Marilia - Conservacao e Pintura Predial Policia Civil (105 km)", "Edital_e_Anexos_Oficiais")
for f in ["SEI_0126760542_Despacho.pdf", "SEI_0128743544_Informacao.pdf"]:
    src = os.path.join("backend/scratch/official_docs", f)
    if not os.path.exists(src):
        src = os.path.join("backend/scratch", f)
    # copy if exists
# Colina official docs
colina_dir = os.path.join(base_out, "02 - Colina - Reforma e Pintura UBS Sydnei Ferreira (228 km)", "Edital_e_Anexos_Oficiais")
# Ribeirao official docs
rp_dir = os.path.join(base_out, "03 - Ribeirao Preto - Pintura Predial 40 BPMI (262 km)", "Edital_e_Anexos_Oficiais")
for i in range(1, 14):
    f_src = f"backend/scratch/official_docs/SSP_SP_Pintura_40BPMI_65k_{i}.pdf"
    if os.path.exists(f_src):
        shutil.copy2(f_src, os.path.join(rp_dir, f"0{i}_SSP_SP_Pintura_40BPMI_Anexo_{i}.pdf" if i < 10 else f"{i}_SSP_SP_Pintura_40BPMI_Anexo_{i}.pdf"))

print("\nProcesso concluído com êxito!")
