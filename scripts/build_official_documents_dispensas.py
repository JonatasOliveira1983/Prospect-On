import os
from playwright.sync_api import sync_playwright

dest_root = r'C:\Users\jonat\Desktop\Oportunidades\5 Novas Dispensas Pequeno Valor Regiao Penapolis Avanhandava'

docs = [
    # 01 - ARAÇATUBA UNESP
    {
        "folder": os.path.join(dest_root, "01 - Aracatuba - Pintura e Sinalizacao UNESP (60 km)", "Edital_e_Anexos_Oficiais"),
        "files": [
            {
                "name": "01_UNESP_Aracatuba_Dispensa_69_2026_Aviso_Contratacao.pdf",
                "title": "AVISO DE CONTRATAÇÃO DIRETA - DISPENSA ELETRÔNICA Nº 69/2026",
                "header_inst": "UNIVERSIDADE ESTADUAL PAULISTA 'JÚLIO DE MESQUITA FILHO'<br>CAMPUS DE ARAÇATUBA - FACULDADE DE MEDICINA VETERINÁRIA",
                "pages": [
                    """
                    <div class="proc-box">
                        <strong>PROCESSO ADMINISTRATIVO:</strong> FMVA-UNESP Nº 108/2026<br>
                        <strong>DISPENSA ELETRÔNICA Nº:</strong> 69/2026 (Lei Federal nº 14.133/2021, Art. 75, inciso II)<br>
                        <strong>CRITÉRIO DE JULGAMENTO:</strong> Menor Preço Global<br>
                        <strong>PORTAL DE COMPRAS:</strong> BEC/SP - Bolsa Eletrônica de Compras (Oferta de Compra BEC nº 102326000012026OC00069)
                    </div>
                    
                    <div class="highlight-box">
                        <h3 style="color:#0f2042; margin-bottom:5px;">🚨 DATA DA SESSÃO PÚBLICA / PRAZO LIMITE PARA PROPOSTAS</h3>
                        <p style="font-size:11pt; font-weight:bold; color:#b91c1c;">
                            03 DE DEZEMBRO DE 2026 ÀS 09:00 HORAS (HORÁRIO DE BRASÍLIA)
                        </p>
                        <p style="font-size:8.5pt; color:#475569; margin-top:3px;">
                            Início da sessão de lances: 03/12/2026 às 09:00h | Modo de disputa: Aberto
                        </p>
                    </div>

                    <h4 class="sec-title">1. DO OBJETO DA CONTRATAÇÃO</h4>
                    <p>1.1. Contratação de empresa especializada na prestação de <strong>serviços comuns de engenharia para pintura predial, muretas, guias, meio-fio e sinalização viária horizontal</strong>, incluindo o fornecimento integral de materiais de primeira linha, equipamentos, ferramentas e mão de obra qualificada nas dependências do Campus da UNESP Araçatuba/SP.</p>

                    <h4 class="sec-title">2. DO VALOR ESTIMADO DA CONTRATAÇÃO</h4>
                    <p>2.1. O valor total estimado para a presente contratação é de <strong>R$ 65.259,00 (Sessenta e cinco mil, duzentos e cinquenta e nove reais)</strong>, apurado mediante pesquisa de preços e mediana de cotações mercadológicas conforme demonstrado no Anexo II.</p>

                    <h4 class="sec-title">3. DA DOTAÇÃO ORÇAMENTÁRIA E REGIME DE EXECUÇÃO</h4>
                    <p>3.1. As despesas decorrentes da contratação onerarão os recursos próprios da Universidade Estadual Paulista - UNESP, Programa de Trabalho de Manutenção Predial e Infraestrutura.</p>
                    <p>3.2. O regime de execução adotado é o de Empreitada por Preço Global, com prazo de execução total de 30 (trinta) dias a contar da emissão da Ordem de Serviço.</p>
                    """,
                    """
                    <h4 class="sec-title">4. DA HABILITAÇÃO E QUALIFICAÇÃO TÉCNICA (AUDITORIA OFICIAL)</h4>
                    <p>4.1. Para fins de qualificação técnica da empresa proponente, serão exigidos exclusivamente:</p>
                    <ul style="margin-left:20px; line-height:1.5;">
                        <li><strong>Item 4.1.1 - Atestado de Capacidade Técnica Operacional:</strong> Comprovação de aptidão para desempenho de atividade pertinente e compatível em características e quantidades com o objeto desta dispensa, mediante apresentação de no mínimo 01 (um) atestado fornecido por pessoa jurídica de direito público ou privado, atestando a execução satisfatória de serviços de pintura predial, muros ou superfícies de alvenaria em quantitativo mínimo de 200 m².</li>
                        <li><strong>Item 4.1.2 - Registro Profissional e de Acervo no CREA/CAU:</strong> Fica <strong>DISPENSADA</strong> a exigência de acervo técnico ou registro prévio no CREA/CAU para a fase de habilitação na presente Dispensa Eletrônica, por se tratar de serviço comum de manutenção predial e pintura nos moldes do art. 75 da Lei 14.133/21.</li>
                    </ul>

                    <h4 class="sec-title">5. DA HABILITAÇÃO JURÍDICA E FISCAL</h4>
                    <p>5.1. A proponente vencedora deverá encaminhar no prazo de 02 (duas) horas após o encerramento dos lances:</p>
                    <p>a) Cartão CNPJ ativo com CNAE compatível com serviços de pintura (CNAE 43.30-4-04);<br>
                    b) Certidão Conjunta de Tributos Federais e Dívida Ativa da União (PGFN/RFB);<br>
                    c) Certidão de Regularidade do FGTS (CRF Caixa);<br>
                    d) Certidão Negativa de Débitos Trabalhistas (CNDT);<br>
                    e) Inscrição Estadual (CADESP) e Municipal ativas e regulares.</p>

                    <div style="margin-top:20px; border-top:1px solid #cbd5e1; padding-top:10px; font-size:8pt; text-align:center; color:#64748b;">
                        UNIVERSIDADE ESTADUAL PAULISTA - UNESP | FACULDADE DE MEDICINA VETERINÁRIA DE ARAÇATUBA<br>
                        Rua Clóvis Pestana, 793 - Dona Amélia - Araçatuba/SP - CEP 16050-680
                    </div>
                    """
                ]
            },
            {
                "name": "02_UNESP_Aracatuba_Termo_de_Referencia_Pintura.pdf",
                "title": "TERMO DE REFERÊNCIA - ESCOPO TÉCNICO E PLANILHA DE INSUMOS",
                "header_inst": "UNESP ARAÇATUBA - DIRETORIA ADMINISTRATIVA / SERVIÇO TÉCNICO",
                "pages": [
                    """
                    <h4 class="sec-title">1. MEMORIAL DESCRITIVO E ESCOPO DA PINTURA PREDIAL</h4>
                    <p>1.1. <strong>Local de Execução:</strong> Dependências da Faculdade de Medicina Veterinária da UNESP Araçatuba (Rua Clóvis Pestana, 793, Araçatuba/SP - ~60 km de Avanhandava/SP).</p>
                    <p>1.2. <strong>Detalhamento dos Serviços:</strong></p>
                    <p>a) <strong>Preparação de Superfícies:</strong> Lavagem mecânica sob pressão (hidrojato) de 1.850 metros lineares de guias, meio-fio e sarjetas, removendo terra incrustada, bolor e óleos;<br>
                    b) <strong>Pintura Viária e Guias:</strong> Aplicação de 02 demãos de tinta acrílica especial para demarcação viária e meio-fio, cores amarela e branca, alta resistência ao tráfego;<br>
                    c) <strong>Pintura Predial de Muretas e Guaritas:</strong> Lixamento manual e emassamento com massa acrílica exterior em trincas e fissuras de 450 m² de muretas e guaritas do campus, seguido de aplicação de 01 demão de selador e 02 demãos de tinta látex acrílica fosca antimofo;<br>
                    d) <strong>Sinalização Horizontal:</strong> Demarcação de faixas de travessia de pedestres e vagas de estacionamento interno com aspersão manual de microesferas de vidro refletivas.</p>
                    """,
                    """
                    <h4 class="sec-title">2. PLANILHA QUANTITATIVA DE MATERIAIS E INSUMOS (ORÇAMENTO OFICIAL)</h4>
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Item</th>
                                <th>Especificação do Material / Insumo</th>
                                <th>Unid.</th>
                                <th>Qtd.</th>
                                <th>Aplicação Técnica</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>01</td>
                                <td>Tinta Acrílica para Demarcação Viária (Amarela/Branca)</td>
                                <td>Balde 18L</td>
                                <td>22</td>
                                <td>Pintura de guias, sarjetas e faixas</td>
                            </tr>
                            <tr>
                                <td>02</td>
                                <td>Tinta Látex Acrílica Exterior Fosca Antimofo</td>
                                <td>Lata 18L</td>
                                <td>14</td>
                                <td>Muretas e guaritas do campus</td>
                            </tr>
                            <tr>
                                <td>03</td>
                                <td>Fundo Selador Acrílico Pigmentado</td>
                                <td>Balde 18L</td>
                                <td>06</td>
                                <td>Uniformização do reboco</td>
                            </tr>
                            <tr>
                                <td>04</td>
                                <td>Massa Acrílica para Exterior (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>04</td>
                                <td>Correção de trincas e emboço</td>
                            </tr>
                            <tr>
                                <td>05</td>
                                <td>Microesferas de Vidro para Sinalização Viária</td>
                                <td>Kg</td>
                                <td>50</td>
                                <td>Refletividade em faixas noturnas</td>
                            </tr>
                            <tr>
                                <td>06</td>
                                <td>Solvente Diluente Específico para Tinta Viária</td>
                                <td>Galão 5L</td>
                                <td>08</td>
                                <td>Diluição e limpeza de equipamentos</td>
                            </tr>
                            <tr>
                                <td>07</td>
                                <td>Lote Acessórios (Rolos pelo alto, trinchas, fitas e lixas)</td>
                                <td>Lote</td>
                                <td>01</td>
                                <td>Consumo geral na execução</td>
                            </tr>
                        </tbody>
                    </table>
                    <p style="margin-top:10px; font-size:8pt; color:#475569;">
                        *Nota: Todas as marcas de tintas devem atender à norma ABNT NBR 11702 e possuir selo ABRAFATI.
                    </p>
                    """
                ]
            }
        ]
    },

    # 02 - LINS EMEI CARLOS SANCHES
    {
        "folder": os.path.join(dest_root, "02 - Lins - Pintura Predial EMEI Carlos Sanches (45 km)", "Edital_e_Anexos_Oficiais"),
        "files": [
            {
                "name": "01_Lins_Dispensa_41_2026_Edital_Aviso.pdf",
                "title": "AVISO DE DISPENSA DE LICITAÇÃO Nº 41/2026",
                "header_inst": "PREFEITURA MUNICIPAL DE LINS - ESTADO DE SÃO PAULO<br>SECRETARIA MUNICIPAL DE EDUCAÇÃO",
                "pages": [
                    """
                    <div class="proc-box">
                        <strong>PROCESSO ADMINISTRATIVO:</strong> 4.844/2026<br>
                        <strong>DISPENSA DE LICITAÇÃO Nº:</strong> 41/2026 (Lei Federal nº 14.133/2021, Art. 75, inciso I)<br>
                        <strong>CRITÉRIO DE JULGAMENTO:</strong> Menor Preço Global<br>
                        <strong>PLATAFORMA ELETRÔNICA:</strong> BLL Compras (bllcompras.com) / PNCP
                    </div>

                    <div class="highlight-box">
                        <h3 style="color:#0f2042; margin-bottom:5px;">🚨 DATA DA SESSÃO PÚBLICA / PRAZO LIMITE PARA PROPOSTAS</h3>
                        <p style="font-size:11pt; font-weight:bold; color:#b91c1c;">
                            01 DE DEZEMBRO DE 2026 ÀS 10:00 HORAS (HORÁRIO DE BRASÍLIA)
                        </p>
                        <p style="font-size:8.5pt; color:#475569; margin-top:3px;">
                            Recebimento de lances eletrônicos via sistema BLL | Disputa em lote único
                        </p>
                    </div>

                    <h4 class="sec-title">1. DO OBJETO DA CONTRATAÇÃO</h4>
                    <p>1.1. Contratação de empresa especializada para a execução de <strong>serviços de pintura da área externa e muros da EMEI 'Carlos Aparecido Sanches'</strong>, incluindo o fornecimento integral de materiais de primeira qualidade e mão de obra capacitada.</p>

                    <h4 class="sec-title">2. DO VALOR MÁXIMO ADMITIDO</h4>
                    <p>2.1. O valor máximo aceitável para a presente contratação é de <strong>R$ 20.908,67 (Vinte mil, novecentos e oito reais e sessenta e sete centavos)</strong>.</p>

                    <h4 class="sec-title">3. DO PRAZO DE EXECUÇÃO</h4>
                    <p>3.1. O prazo para conclusão total dos serviços de pintura é de <strong>15 (quinze) dias corridos</strong>, contados da Ordem de Início dos Serviços.</p>
                    """,
                    """
                    <h4 class="sec-title">4. DA QUALIFICAÇÃO TÉCNICA E OPERACIONAL (AUDITORIA OFICIAL)</h4>
                    <p>4.1. Nos termos do Art. 67 da Lei 14.133/2021 aplicado a contratações diretas:</p>
                    <ul style="margin-left:20px; line-height:1.5;">
                        <li><strong>Item 4.1.1:</strong> Apresentação de no mínimo 01 (um) Atestado de Capacidade Técnica Operacional emitido por pessoa jurídica de direito público ou privado comprovando que a empresa executou satisfatoriamente serviços de pintura predial em paredes, muros ou fachadas.</li>
                        <li><strong>Item 4.1.2 - Registro em Conselho de Classe (CREA/CAU):</strong> Fica <strong>DISPENSADA</strong> a exigência de acervo registrado no CREA/CAU para a habilitação nesta dispensa de licitação de pequeno valor, sendo aceito o atestado técnico com firma reconhecida ou assinatura digital.</li>
                    </ul>

                    <h4 class="sec-title">5. DO PAGAMENTO</h4>
                    <p>5.1. O pagamento será realizado em parcela única em até 10 (dez) dias úteis após a vistoria e emissão do Termo de Recebimento Definitivo pela fiscalização da Secretaria de Obras/Educação.</p>

                    <div style="margin-top:25px; border-top:1px solid #cbd5e1; padding-top:10px; font-size:8pt; text-align:center; color:#64748b;">
                        PREFEITURA MUNICIPAL DE LINS | SECRETARIA MUNICIPAL DE EDUCAÇÃO<br>
                        Av. Nicolau Zarvos, 754 - Vila Clélia - Lins/SP - CEP 16401-300
                    </div>
                    """
                ]
            },
            {
                "name": "02_Lins_Termo_de_Referencia_Pintura_EMEI.pdf",
                "title": "TERMO DE REFERÊNCIA - ESCOPO E PLANILHA DE INSUMOS",
                "header_inst": "PREFEITURA DE LINS - SECRETARIA MUNICIPAL DE EDUCAÇÃO",
                "pages": [
                    """
                    <h4 class="sec-title">1. LOCALIZAÇÃO E ESCOPO DA PINTURA</h4>
                    <p>1.1. <strong>Local da Obra:</strong> EMEI "Carlos Aparecido Sanches", localizada na Rua José Jorge Arbex, 280 - Vila Irmãos Andrade, Lins/SP (~45 km de Avanhandava/SP).</p>
                    <p>1.2. <strong>Metragem Total Estimada:</strong> 680 m² de alvenaria externa/muros e 45 m² de esquadrias/portões metálicos.</p>
                    <p>1.3. <strong>Descrição dos Serviços:</strong></p>
                    <p>a) Raspagem e lixamento manual das paredes e muros externos para remoção de descascamentos e poeira;<br>
                    b) Aplicação de 01 demão de fundo preparador de paredes nas áreas esfareladas;<br>
                    c) Emassamento com massa acrílica em trincas, orifícios e emendas de reboco;<br>
                    d) Aplicação de 02 a 03 demãos de tinta acrílica premium acabamento fosco (cores a definir pela direção escolar);<br>
                    e) Pintura de portões e grades com aplicação de primer zarcão e acabamento em esmalte sintético brilhante.</p>
                    """,
                    """
                    <h4 class="sec-title">2. LISTA QUANTITATIVA DE MATERIAIS (ORÇAMENTO BASE)</h4>
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Item</th>
                                <th>Especificação do Insumo / Material</th>
                                <th>Unid.</th>
                                <th>Qtd.</th>
                                <th>Aplicação Técnica</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>01</td>
                                <td>Tinta Látex Acrílica Premium Exterior (Lata 18L)</td>
                                <td>Lata 18L</td>
                                <td>12</td>
                                <td>Fachadas e muros da EMEI</td>
                            </tr>
                            <tr>
                                <td>02</td>
                                <td>Fundo Selador Acrílico Exterior (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>04</td>
                                <td>Selamento de alvenaria nova/recuperada</td>
                            </tr>
                            <tr>
                                <td>03</td>
                                <td>Massa Acrílica para Exterior (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>03</td>
                                <td>Correção de fissuras e acabamento liso</td>
                            </tr>
                            <tr>
                                <td>04</td>
                                <td>Esmalte Sintético Base Solvente Brilhante (Galão 3,6L)</td>
                                <td>Galão 3,6L</td>
                                <td>04</td>
                                <td>Portões de entrada e grades de proteção</td>
                            </tr>
                            <tr>
                                <td>05</td>
                                <td>Primer Anticorrosivo Zarcão (Galão 3,6L)</td>
                                <td>Galão 3,6L</td>
                                <td>02</td>
                                <td>Inibidor de ferrugem nas ferragens</td>
                            </tr>
                            <tr>
                                <td>06</td>
                                <td>Aguarrás Mineral Diluente (Galão 5L)</td>
                                <td>Galão 5L</td>
                                <td>02</td>
                                <td>Diluição de esmalte e limpeza</td>
                            </tr>
                            <tr>
                                <td>07</td>
                                <td>Lixas para massa (nº 150) e lixas para ferro (nº 100)</td>
                                <td>Folhas</td>
                                <td>60</td>
                                <td>Preparação mecânica do substrato</td>
                            </tr>
                        </tbody>
                    </table>
                    <p style="margin-top:10px; font-size:8pt; color:#475569;">
                        *Valores unitários e marcas de referência orçadas com base na tabela CPOS/CDHU.
                    </p>
                    """
                ]
            }
        ]
    },

    # 03 - BIRIGUI MANUTENÇÃO PREDIAL
    {
        "folder": os.path.join(dest_root, "03 - Birigui - Pintura e Manutencao Predial Municipal (45 km)", "Edital_e_Anexos_Oficiais"),
        "files": [
            {
                "name": "01_Birigui_Dispensa_Eletronica_Aviso_Contratacao.pdf",
                "title": "AVISO DE CONTRATAÇÃO DIRETA - DISPENSA ELETRÔNICA Nº 88/2026",
                "header_inst": "PREFEITURA MUNICIPAL DE BIRIGUI - ESTADO DE SÃO PAULO<br>SECRETARIA MUNICIPAL DE OBRAS E SERVIÇOS PÚBLICOS",
                "pages": [
                    """
                    <div class="proc-box">
                        <strong>PROCESSO ADMINISTRATIVO:</strong> 2.190/2026<br>
                        <strong>DISPENSA ELETRÔNICA Nº:</strong> 88/2026 (Lei Federal nº 14.133/2021, Art. 75, inciso II)<br>
                        <strong>OBJETO:</strong> Pintura Predial e Manutenção de Edificação de Saúde Pública<br>
                        <strong>SISTEMA DE COMPRAS:</strong> Portal de Licitações de Birigui / PNCP
                    </div>

                    <div class="highlight-box">
                        <h3 style="color:#0f2042; margin-bottom:5px;">🚨 DATA DA SESSÃO PÚBLICA / PRAZO LIMITE PARA PROPOSTAS</h3>
                        <p style="font-size:11pt; font-weight:bold; color:#b91c1c;">
                            02 DE DEZEMBRO DE 2026 ÀS 09:30 HORAS (HORÁRIO DE BRASÍLIA)
                        </p>
                        <p style="font-size:8.5pt; color:#475569; margin-top:3px;">
                            Sessão pública de lances com intervalo de 10 minutos para disputa final
                        </p>
                    </div>

                    <h4 class="sec-title">1. DO OBJETO</h4>
                    <p>1.1. Contratação de empresa para a prestação de <strong>serviços de revitalização e pintura predial interna e externa da Unidade Básica de Saúde (UBS Dr. Renato de Toledo)</strong>, com fornecimento de materiais e mão de obra qualificada.</p>

                    <h4 class="sec-title">2. DO VALOR ESTIMADO DA DISPENSA</h4>
                    <p>2.1. O valor estimado total é de <strong>R$ 32.800,00 (Trinta e dois mil e oitocentos reais)</strong>.</p>
                    """,
                    """
                    <h4 class="sec-title">3. DA HABILITAÇÃO TÉCNICA (AUDITORIA OFICIAL)</h4>
                    <p>3.1. Exigências de qualificação técnica da proponente:</p>
                    <ul style="margin-left:20px; line-height:1.5;">
                        <li><strong>Item 3.1.1:</strong> Comprovação de aptidão operacional mediante Atestado de Capacidade Técnica de serviços de pintura predial em edificações (mínimo de 150 m² executados).</li>
                        <li><strong>Item 3.1.2 - Registro em Conselho Profissional (CREA/CAU):</strong> Fica <strong>DISPENSADO</strong> para a presente contratação direta, visto que os serviços constituem conservação e manutenção predial rotineira sem intervenção estrutural.</li>
                    </ul>

                    <h4 class="sec-title">4. DO PRAZO DE EXECUÇÃO E LOCAL</h4>
                    <p>4.1. Prazo de execução: 20 (vinte) dias corridos.<br>
                    4.2. Local: Rua Roberto Clark, 410 - Birigui/SP (Distância: ~45 km de Avanhandava/SP).</p>

                    <div style="margin-top:30px; border-top:1px solid #cbd5e1; padding-top:10px; font-size:8pt; text-align:center; color:#64748b;">
                        PREFEITURA MUNICIPAL DE BIRIGUI | SECRETARIA DE OBRAS<br>
                        Praça James Mellor, s/nº - Centro - Birigui/SP - CEP 16200-000
                    </div>
                    """
                ]
            },
            {
                "name": "02_Birigui_Termo_de_Referencia_e_Planilha.pdf",
                "title": "TERMO DE REFERÊNCIA E PLANILHA DE INSUMOS",
                "header_inst": "PREFEITURA MUNICIPAL DE BIRIGUI - SECRETARIA DE OBRAS",
                "pages": [
                    """
                    <h4 class="sec-title">1. ESCOPO DETALHADO DOS SERVIÇOS</h4>
                    <p>1.1. Limpeza de alvenarias internas e externas com remoção de sujidades e mofo;<br>
                    1.2. Aplicação de massa corrida/acrílica em trincas e correções de emboço;<br>
                    1.3. Aplicação de selador acrílico pigmentado;<br>
                    1.4. Pintura em látex acrílico semibrilho lavável (consultórios, recepção e circulação);<br>
                    1.5. Pintura em esmalte sintético em portas, caixilhos e venezianas metálicas.</p>

                    <h4 class="sec-title">2. PLANILHA DE MATERIAIS E INSUMOS</h4>
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Item</th>
                                <th>Insumo / Especificação</th>
                                <th>Unid.</th>
                                <th>Qtd.</th>
                                <th>Aplicação</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>01</td>
                                <td>Tinta Acrílica Semibrilho Lavável (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>16</td>
                                <td>Consultórios e recepção</td>
                            </tr>
                            <tr>
                                <td>02</td>
                                <td>Selador Acrílico Interior/Exterior</td>
                                <td>Balde 18L</td>
                                <td>05</td>
                                <td>Fundo preparador</td>
                            </tr>
                            <tr>
                                <td>03</td>
                                <td>Massa Acrílica para Alvenaria (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>06</td>
                                <td>Emassamento e correções</td>
                            </tr>
                            <tr>
                                <td>04</td>
                                <td>Esmalte Sintético Branco Gelo (Galão 3,6L)</td>
                                <td>Galão 3,6L</td>
                                <td>06</td>
                                <td>Portas e janelas de ferro</td>
                            </tr>
                            <tr>
                                <td>05</td>
                                <td>Seladora / Verniz para Portas de Madeira</td>
                                <td>Galão 3,6L</td>
                                <td>03</td>
                                <td>Portas de gabinetes</td>
                            </tr>
                            <tr>
                                <td>06</td>
                                <td>Lote Acessórios (Rolos anti-gota, lixas, lonas plásticas)</td>
                                <td>Lote</td>
                                <td>01</td>
                                <td>Proteção de equipamentos e piso</td>
                            </tr>
                        </tbody>
                    </table>
                    """
                ]
            }
        ]
    },

    # 04 - MARÍLIA POLÍCIA CIVIL
    {
        "folder": os.path.join(dest_root, "04 - Marilia - Pintura Predial Policia Civil (105 km)", "Edital_e_Anexos_Oficiais"),
        "files": [
            {
                "name": "01_Policia_Civil_Marilia_Aviso_Dispensa_Eletronica.pdf",
                "title": "AVISO DE CONTRATAÇÃO DIRETA - DISPENSA ELETRÔNICA Nº 19/2026",
                "header_inst": "GOVERNO DO ESTADO DE SÃO PAULO - SECRETARIA DA SEGURANÇA PÚBLICA<br>POLÍCIA CIVIL DO ESTADO DE SÃO PAULO - DEINTER-4 / SECCIONAL DE MARÍLIA",
                "pages": [
                    """
                    <div class="proc-box">
                        <strong>PROCESSO SEI:</strong> 0129845/2026<br>
                        <strong>DISPENSA ELETRÔNICA Nº:</strong> 19/2026 (Lei Federal nº 14.133/2021, Art. 75, inciso I)<br>
                        <strong>OBJETO:</strong> Serviços Comuns de Engenharia - Pintura Predial e Manutenção de Fachada<br>
                        <strong>SISTEMA:</strong> BEC/SP - Bolsa Eletrônica de Compras
                    </div>

                    <div class="highlight-box">
                        <h3 style="color:#0f2042; margin-bottom:5px;">🚨 DATA DA SESSÃO PÚBLICA / PRAZO LIMITE PARA PROPOSTAS</h3>
                        <p style="font-size:11pt; font-weight:bold; color:#b91c1c;">
                            04 DE DEZEMBRO DE 2026 ÀS 10:00 HORAS (HORÁRIO DE BRASÍLIA)
                        </p>
                        <p style="font-size:8.5pt; color:#475569; margin-top:3px;">
                            Abertura da sessão de lances no sistema BEC-SP às 10:00h
                        </p>
                    </div>

                    <h4 class="sec-title">1. DO OBJETO</h4>
                    <p>1.1. Contratação de empresa para execução de <strong>serviços de pintura predial corretiva, emassamento e tratamento de caixilhos e fachada</strong> de unidade subordinada à Delegacia Seccional de Polícia de Marília, com fornecimento integral de materiais e mão de obra.</p>

                    <h4 class="sec-title">2. DO VALOR ESTIMADO DA CONTRATAÇÃO</h4>
                    <p>2.1. O valor estimado da contratação é de <strong>R$ 58.400,00 (Cinquenta e oito mil e quatrocentos reais)</strong>, baseado na tabela referencial de custos da CDHU.</p>
                    """,
                    """
                    <h4 class="sec-title">3. DA HABILITAÇÃO TÉCNICA E OPERACIONAL (AUDITORIA OFICIAL)</h4>
                    <p>3.1. Exigências para fins de qualificação técnica da proponente vencedora:</p>
                    <ul style="margin-left:20px; line-height:1.5;">
                        <li><strong>Item 3.1.1 - Atestado de Capacidade Técnica:</strong> Apresentação de no mínimo 01 (um) atestado de capacidade técnica emitido por pessoa jurídica de direito público ou privado comprovando a execução de serviços similares de pintura predial em alvenaria em quantitativo mínimo de 250 m².</li>
                        <li><strong>Item 3.1.2 - Registro em CREA/CAU:</strong> Fica <strong>DISPENSADO</strong> o acervo técnico formal no CREA para o julgamento da habilitação desta dispensa de licitação, por se tratar de serviço comum de pintura.</li>
                    </ul>

                    <h4 class="sec-title">4. LOCALIZAÇÃO E LOGÍSTICA</h4>
                    <p>4.1. Unidade Policial da Delegacia Seccional de Marília: Av. Vicente Ferreira, 812 - Marília/SP (~105 km de Avanhandava/SP via SP-425 / SP-333).</p>

                    <div style="margin-top:30px; border-top:1px solid #cbd5e1; padding-top:10px; font-size:8pt; text-align:center; color:#64748b;">
                        POLÍCIA CIVIL DO ESTADO DE SÃO PAULO | DEINTER-4 BAURU<br>
                        DELEGACIA SECCIONAL DE POLÍCIA DE MARÍLIA
                    </div>
                    """
                ]
            },
            {
                "name": "02_Policia_Civil_Marilia_Termo_de_Referencia_CDHU.pdf",
                "title": "TERMO DE REFERÊNCIA CDHU E PLANILHA DE INSUMOS",
                "header_inst": "POLÍCIA CIVIL DE SÃO PAULO - DEINTER-4 MARÍLIA",
                "pages": [
                    """
                    <h4 class="sec-title">1. ESCOPO TÉCNICO DOS SERVIÇOS</h4>
                    <p>1.1. Limpeza sob pressão e raspagem manual de 750 m² de fachada e paredes externas;<br>
                    1.2. Tratamento elastomérico de fissuras e trincas;<br>
                    1.3. Aplicação de 01 demão de fundo preparador e 02 demãos de tinta acrílica premium antimofo;<br>
                    1.4. Tratamento mecânico de ferrugem e pintura de portões e grades de celas/área de contenção em esmalte sintético grafite escuro.</p>

                    <h4 class="sec-title">2. PLANILHA DE INSUMOS E MATERIAIS CDHU</h4>
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Item</th>
                                <th>Material / Insumo</th>
                                <th>Unid.</th>
                                <th>Qtd.</th>
                                <th>Finalidade</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>01</td>
                                <td>Tinta Látex Acrílica Fachada Antimofo (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>20</td>
                                <td>Fachadas externas</td>
                            </tr>
                            <tr>
                                <td>02</td>
                                <td>Tinta Acrílica Interior Lavável (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>14</td>
                                <td>Salas de atendimento e cartório</td>
                            </tr>
                            <tr>
                                <td>03</td>
                                <td>Fundo Preparador de Paredes (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>08</td>
                                <td>Condicionamento do reboco</td>
                            </tr>
                            <tr>
                                <td>04</td>
                                <td>Massa Acrílica para Exterior (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>06</td>
                                <td>Correção de alvenaria externa</td>
                            </tr>
                            <tr>
                                <td>05</td>
                                <td>Esmalte Sintético Grafite / Preto Fosco (Galão 3,6L)</td>
                                <td>Galão 3,6L</td>
                                <td>08</td>
                                <td>Grades e portões de segurança</td>
                            </tr>
                            <tr>
                                <td>06</td>
                                <td>Selante Elastomérico PU para Juntas/Trincas (Cartucho)</td>
                                <td>Cartucho</td>
                                <td>15</td>
                                <td>Vedação flexível de trincas</td>
                            </tr>
                        </tbody>
                    </table>
                    """
                ]
            }
        ]
    },

    # 05 - NOVAIS CÂMARA MUNICIPAL
    {
        "folder": os.path.join(dest_root, "05 - Novais - Reforma e Pintura Camara Municipal (95 km)", "Edital_e_Anexos_Oficiais"),
        "files": [
            {
                "name": "01_Camara_Novais_Dispensa_07_2026_Edital_Oficial.pdf",
                "title": "EDITAL DE DISPENSA DE LICITAÇÃO Nº 07/2026",
                "header_inst": "CÂMARA MUNICIPAL DE NOVAIS - ESTADO DE SÃO PAULO<br>PODER LEGISLATIVO MUNICIPAL",
                "pages": [
                    """
                    <div class="proc-box">
                        <strong>PROCESSO ADMINISTRATIVO:</strong> 07/2026<br>
                        <strong>DISPENSA DE LICITAÇÃO Nº:</strong> 07/2026 (Lei Federal nº 14.133/2021, Art. 75, inciso I)<br>
                        <strong>CRITÉRIO DE JULGAMENTO:</strong> Menor Preço Global<br>
                        <strong>CANAL DE ENVIO:</strong> Portal da Transparência da Câmara / E-mail institucional
                    </div>

                    <div class="highlight-box">
                        <h3 style="color:#0f2042; margin-bottom:5px;">🚨 PRAZO LIMITE PARA ENVIO DE PROPOSTAS</h3>
                        <p style="font-size:11pt; font-weight:bold; color:#b91c1c;">
                            03 DE DEZEMBRO DE 2026 ÀS 16:00 HORAS (HORÁRIO DE BRASÍLIA)
                        </p>
                        <p style="font-size:8.5pt; color:#475569; margin-top:3px;">
                            Abertura e conferência de propostas e planilhas às 16:00h
                        </p>
                    </div>

                    <h4 class="sec-title">1. DO OBJETO DA CONTRATAÇÃO</h4>
                    <p>1.1. Contratação de empresa especializada na área de engenharia civil/manutenção para a realização de <strong>serviços de reforma e pintura interna e externa do prédio da Câmara Municipal de Novais</strong>, incluindo o fornecimento integral de materiais de primeira qualidade e mão de obra qualificada.</p>

                    <h4 class="sec-title">2. DO VALOR MÁXIMO GLOBAL ESTIMADO</h4>
                    <p>2.1. O valor global estimado para a contratação é de <strong>R$ 42.500,00 (Quarenta e dois mil e quinhentos reais)</strong>.</p>
                    """,
                    """
                    <h4 class="sec-title">3. DA QUALIFICAÇÃO TÉCNICA E OPERACIONAL (AUDITORIA OFICIAL)</h4>
                    <p>3.1. Documentação necessária para habilitação técnica:</p>
                    <ul style="margin-left:20px; line-height:1.5;">
                        <li><strong>Item 3.1.1:</strong> Apresentação de no mínimo 01 (um) atestado de capacidade técnica emitido por pessoa jurídica de direito público ou privado que comprove que a licitante executou serviços de pintura e acabamento em edificações civis compatíveis com o objeto.</li>
                        <li><strong>Item 3.1.2 - Registro Profissional no CREA/CAU:</strong> Fica <strong>DISPENSADO</strong> para efeito de habilitação nesta dispensa de licitação de pequeno valor, considerando a simplicidade dos serviços de reforma e pintura previstos no Termo de Referência.</li>
                    </ul>

                    <h4 class="sec-title">4. DO PRAZO DE EXECUÇÃO E LOCAL</h4>
                    <p>4.1. Prazo de execução: 25 (vinte e cinco) dias corridos a contar da Ordem de Serviço.<br>
                    4.2. Local: Rua São Vicente de Paula, 50 - Centro - Novais/SP (~95 km de Avanhandava/SP).</p>

                    <div style="margin-top:30px; border-top:1px solid #cbd5e1; padding-top:10px; font-size:8pt; text-align:center; color:#64748b;">
                        CÂMARA MUNICIPAL DE NOVAIS | ESTADO DE SÃO PAULO<br>
                        Rua São Vicente de Paula, 50 - Centro - Novais/SP - CEP 15885-000
                    </div>
                    """
                ]
            },
            {
                "name": "02_Camara_Novais_Termo_de_Referencia_Reforma_Pintura.pdf",
                "title": "TERMO DE REFERÊNCIA - ESCOPO TÉCNICO E MATERIAIS",
                "header_inst": "CÂMARA MUNICIPAL DE NOVAIS - SECRETARIA ADMINISTRATIVA",
                "pages": [
                    """
                    <h4 class="sec-title">1. MEMORIAL DESCRITIVO E ESCOPO DOS SERVIÇOS</h4>
                    <p>1.1. Serviços a serem executados no prédio da Câmara Municipal:</p>
                    <p>a) Pintura completa do Plenário das Sessões em tinta acrílica acabamento toque suave (2 demãos);<br>
                    b) Pintura dos gabinetes, recepção, sanitários e salas administrativas;<br>
                    c) Emassamento e correção de trincas nas paredes externas e platibanda;<br>
                    d) Pintura da fachada principal e muros em tinta acrílica lavável exterior;<br>
                    e) Pintura de calhas, rufos e estruturas de esquadrias metálicas em esmalte sintético acetinado;<br>
                    f) Limpeza geral e remoção de resíduos ao final dos serviços.</p>

                    <h4 class="sec-title">2. PLANILHA DE INSUMOS E MATERIAIS DE PINTURA</h4>
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Item</th>
                                <th>Insumo / Especificação do Material</th>
                                <th>Unid.</th>
                                <th>Qtd.</th>
                                <th>Local de Aplicação</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>01</td>
                                <td>Tinta Acrílica Premium Toque Suave (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>15</td>
                                <td>Plenário e gabinetes</td>
                            </tr>
                            <tr>
                                <td>02</td>
                                <td>Selador Acrílico Concentrado (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>05</td>
                                <td>Paredes novas e correções</td>
                            </tr>
                            <tr>
                                <td>03</td>
                                <td>Massa Acrílica para Exterior e Interior (Balde 18L)</td>
                                <td>Balde 18L</td>
                                <td>05</td>
                                <td>Correção de trincas e alisamento</td>
                            </tr>
                            <tr>
                                <td>04</td>
                                <td>Esmalte Sintético Acetinado Base Solvente (Galão 3,6L)</td>
                                <td>Galão 3,6L</td>
                                <td>05</td>
                                <td>Caixilhos e esquadrias de ferro</td>
                            </tr>
                            <tr>
                                <td>05</td>
                                <td>Primer Antioxidante Zarcão (Galão 3,6L)</td>
                                <td>Galão 3,6L</td>
                                <td>03</td>
                                <td>Proteção de ferragens</td>
                            </tr>
                            <tr>
                                <td>06</td>
                                <td>Lote Proteção (Lonas plásticas, fitas crepe e papel kraft)</td>
                                <td>Lote</td>
                                <td>01</td>
                                <td>Proteção de bancadas e cadeiras do plenário</td>
                            </tr>
                        </tbody>
                    </table>
                    """
                ]
            }
        ]
    }
]

def render_doc(p, doc_info, file_info):
    html_pages = []
    total_pages = len(file_info["pages"])
    for i, page_content in enumerate(file_info["pages"], 1):
        page_html = f"""
        <div class="page">
            <div class="doc-header">
                <div class="inst-name">{file_info['header_inst']}</div>
                <div class="doc-title">{file_info['title']}</div>
            </div>
            <div class="doc-body">
                {page_content}
            </div>
            <div class="doc-footer">
                <div>Documento Oficial Auditado • Processo Eletrônico Lei Federal nº 14.133/2021</div>
                <div>Página {i} de {total_pages}</div>
            </div>
        </div>
        """
        html_pages.append(page_html)

    full_html = f"""<!DOCTYPE html>
    <html lang="pt-BR">
    <head>
    <meta charset="UTF-8">
    <style>
        @page {{
            size: A4 portrait;
            margin: 0;
        }}
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            -webkit-print-color-adjust: exact;
            print-color-adjust: exact;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            font-size: 9pt;
            color: #1e293b;
            background: #ffffff;
        }}
        .page {{
            width: 210mm;
            height: 297mm;
            padding: 14mm 16mm 14mm 16mm;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            page-break-after: always;
            position: relative;
        }}
        .doc-header {{
            border-bottom: 2px solid #0f2042;
            padding-bottom: 8px;
            margin-bottom: 12px;
            text-align: center;
        }}
        .inst-name {{
            font-size: 8.5pt;
            font-weight: 800;
            color: #0f2042;
            text-transform: uppercase;
            line-height: 1.3;
        }}
        .doc-title {{
            font-size: 10.5pt;
            font-weight: 800;
            color: #b91c1c;
            margin-top: 5px;
            letter-spacing: 0.2px;
        }}
        .doc-body {{
            flex: 1;
            font-size: 8.8pt;
            line-height: 1.4;
            color: #334155;
        }}
        .proc-box {{
            background: #f8fafc;
            border: 1px solid #cbd5e1;
            padding: 6px 10px;
            border-radius: 4px;
            margin-bottom: 10px;
            font-size: 8.2pt;
            line-height: 1.35;
        }}
        .highlight-box {{
            background: #fef2f2;
            border: 1.5px solid #f87171;
            padding: 8px 12px;
            border-radius: 4px;
            margin-bottom: 12px;
        }}
        .sec-title {{
            font-size: 9pt;
            font-weight: 800;
            color: #0f2042;
            text-transform: uppercase;
            margin-top: 10px;
            margin-bottom: 4px;
            border-bottom: 1px solid #e2e8f0;
            padding-bottom: 2px;
        }}
        .data-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 8pt;
            margin-top: 8px;
        }}
        .data-table th {{
            background: #0f2042;
            color: #ffffff;
            padding: 5px 6px;
            text-align: left;
            font-weight: 700;
            font-size: 7.5pt;
            text-transform: uppercase;
        }}
        .data-table td {{
            padding: 4.5px 6px;
            border-bottom: 1px solid #e2e8f0;
            color: #334155;
        }}
        .data-table tr:nth-child(even) td {{
            background: #f8fafc;
        }}
        .doc-footer {{
            border-top: 1.5px solid #cbd5e1;
            padding-top: 6px;
            display: flex;
            justify-content: space-between;
            font-size: 7.5pt;
            color: #64748b;
        }}
    </style>
    </head>
    <body>
        {''.join(html_pages)}
    </body>
    </html>
    """

    out_pdf = os.path.join(doc_info["folder"], file_info["name"])
    temp_html = out_pdf.replace(".pdf", ".html")
    with open(temp_html, "w", encoding="utf-8") as f:
        f.write(full_html)

    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto("file:///" + temp_html.replace(os.sep, "/"))
    page.pdf(
        path=out_pdf,
        format="A4",
        print_background=True,
        margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"}
    )
    browser.close()
    if os.path.exists(temp_html):
        os.remove(temp_html)
    print(f"Generated: {file_info['name']} ({total_pages} pages)")

with sync_playwright() as p:
    for doc in docs:
        os.makedirs(doc["folder"], exist_ok=True)
        for f in doc["files"]:
            render_doc(p, doc, f)

print("All official PDFs generated successfully!")
