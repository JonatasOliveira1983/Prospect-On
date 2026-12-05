import re
import csv

csv_data = """Item,Descrição dos Serviços / Área de Intervenção,Un,Qtd,Cor Cód. (COMPHAC),Especificação da Tinta / Insumo,Valor Unit. M.O. (R$),Valor Unit. Mat. (R$),BDI (%),Valor Total (R$)
1.1,"Conforme especificação do TR (7,00 m² - resistente a sol e chuva)",m²,7,Conforme modelo FCCR,Resistente a sol e chuva,472.3283610435,386.4504772174,0.2,7213.742241391561
2.1,Papelão pardo conforme TR (Instalação nos corredores da plateia e reaproveitamento em todos os ambientes),m²,120,Pardo,Papelão ondulado para piso,6.7475482609,5.5207211304,0.2,1766.6307923472
2.2,Lona plástica - 294 m² sendo 2 módulos de 77 m² e 2 módulos de 70 m² (Proteção das poltronas e reaproveitamento),Vb,1,Indiferente,Lona plástica pesada,290.1445646957,237.3910076522,0.2,633.04268681748
3.1,"Cortinas (vestimenta, urdimento, tela de projeção, arandelas, luminárias, caixas de som e equipamentos cênicos)",Vb,1,-,Proteção com invólucro adequado,404.8528813043,331.2432668696,0.2,883.31537780868
4.1,Instalação da fita junta e nivelamento da face com gesso,m²,5,-,Fita microperfurada + massa p/ gesso,60.7279324348,49.6864901739,0.2,662.4865356521999
5.1,Remoção do reboco (plateia + foyer + adm),m²,81,-,Demolição manual e raspagem,17.5436245217,14.3538751304,0.2,3100.4369661841197
5.2,Impermeabilização (plateia + foyer),m²,78,-,Argamassa polimérica / cristalizante,47.232835913,38.645047913,0.2,8038.1699261136
5.3,Recomposição do reboco chapiscado riscado geométrico (plateia),m²,75.5,-,Traço original c/ acabamento riscado,37.7862693043,30.9160385217,0.2,6224.4290890355987
5.4,Recomposição do reboco chapiscado sem riscado (palco + foyer + adm),m²,25.5,-,Traço convencional desempenado,33.7377403478,27.6036056522,0.2,1877.0451875999997
6.1,"Raspagem, limpeza e desinfecção química das superfícies",Vb,1,-,Limpeza mecânica e bactericida,674.7548021739,552.0721111304,0.2,1472.19229596516
6.2,Impermeabilização da Marquise frontal e lateral,Vb,1,-,Manta asfáltica / Membrana PU,1686.8870049565,1380.1802768696,0.2,3680.48073819132
7.1 a 7.3,"Elevação Frontal, Elevações Laterais, Fundos e Marquises Frontal/Lateral Plateia (duas faces)",m²,873,Luz Costeira (50YY 83/171) - Coral,Tinta Acrílica Premium Acetinado,19.5678894783,16.0100915652,0.2,37271.4929411706
7.4,Detalhes da Fachada Frontal (Frisos e molduras históricas),m²,14,Colheita Dourada (20YY 28/613) - Coral,Tinta Acrílica Premium Acetinado,55.956451913,45.782551913,0.2,1709.2152642767999
7.5 a 7.8,"Sanitários Plateia (Ext.), Camarim Anexo (Ext.), Muros Perimetrais e Convênio Educação (Ext.)",m²,648,Branco Iúca (90YY 83/107) - Coral,Tinta Acrílica Premium Acetinado,19.5678894783,16.0100915652,0.2,27665.4380594256
8.1 a 8.3,"Parede nova sala ADM convênio educação, Anexo Sala Casa de Cultura I e Parede ADM Casa de Cultura",m²,43,Azul Petróleo (P067) - Suvinil,Tinta Acrílica Premium Acetinado,66.2828903478,54.2314558261,0.2,6218.54026257324
8.4 a 8.8,"Nova sala ADM convênio educação, Anexo interno, Paredes ADM, Bilheteria e Paredes do Foyer",m²,370,Branco Iúca (90YY 83/107) - Coral,Tinta Acrílica Premium Acetinado,29.0418116522,23.7614816522,0.2,23444.6622271536
8.9 a 8.10,"Ciclorama Drywall sobre o palco e Tetos (ADM, Foyer, Ateliê, Bilheteria, Camarim, Sanitários)",m²,455,Branco Iúca (90YY 83/107) - Coral,Tinta Acrílica Premium Acetinado,45.2604756522,37.0312981739,0.2,44931.3085090506
8.11 a 8.12,Paredes Internas do Teatro - Plateia e Paredes da Sala Técnica (2º Piso),m²,1090,Estragão (90YY 07/093) - Coral,Tinta Acrílica Premium Acetinado,11.6330203478,9.517926,0.2,27665.437822922402
9.1,Portas Internas em Madeira - Acabamento Branco,m²,96,Bianco Sereno (95) - Sherwin Williams,Esmalte Acetinado à Base de Água,19.6472721739,16.0750413043,0.2,4115.21051268864
9.2,Porta Interna Verde,m²,31,Estragão (90YY 07/093) - Coral,Esmalte Acetinado à Base de Água,19.5896551304,16.027900087,0.2,1324.97305408728
9.3 a 9.4,"Esquadrias Metálicas, Gradil, Portas de Ferro e Testa/Saia do Palco em Madeira",m²,81,Preto Absoluto (R756) - Suvinil,Esmalte Acetinado à Base de Água,10.3962224348,8.5059996522,0.2,1837.2959868563996
10.1,Portas Frontais Históricas em Madeira (Externas),m²,51,Incolor - Suvinil,Verniz Marítimo com Filtro Solar,19.6472721739,16.0750413043,0.2,2186.2055848658397
11.1,Drywall - Fundo preparador para gesso acartonado,m²,3,Renova Gesso/Drywall,Fundo Acrílico para Drywall,236.1641805217,193.2252386087,0.2,1545.80190886944
11.2,Alvenaria degradada ou com umidade saneada,m²,100,Fundo Seca Rápido - Suvinil,Preparador Fosco à Base de Água,11.133453913,9.109189913,0.2,2429.1172591199997
11.3,Madeira,m²,96,Fundo Sintético Nivelador,Fundo Preparador p/ Madeira,8.4344346087,6.9009016522,0.2,1766.63073725568
12.1,Limpeza profunda do corredor externo,m²,135,-,Lavagem sob pressão e desincrustante,4.4983648696,3.6804804348,0.2,1324.9729393127998
12.2,Descarte adequado com caçambas licenciadas e manifesto ambiental,Vb,1,-,Caçambas e CTR ambiental,607.2793214783,496.8648998261,0.2,1324.97306556528
12.3,Limpeza predial fina final e entrega técnica da obra,Vb,1,-,Limpeza completa de entrega,809.7057626087,662.4858365942,0.2,1766.6299190434797"""

lines = csv_data.strip().split("\n")[1:]

tot_mo = 0.0
tot_mat = 0.0
tot_geral = 0.0
itens_breakdown = []

for l in lines:
    parts = list(csv.reader([l]))[0]
    if not parts or not parts[0]:
        continue
    item = parts[0]
    desc = parts[1]
    un = parts[2]
    qtd = float(parts[3])
    mo_u = float(parts[6])
    mat_u = float(parts[7])
    bdi = float(parts[8])
    tot = float(parts[9])
    
    sub_mo = qtd * mo_u
    sub_mat = qtd * mat_u
    tot_mo += sub_mo
    tot_mat += sub_mat
    tot_geral += tot
    
    itens_breakdown.append({
        "item": item, "desc": desc, "qtd": qtd, "un": un,
        "mo_tot": sub_mo, "mat_tot": sub_mat, "total": tot
    })

print("="*75)
print("ANÁLISE FORENSE DA COMPOSIÇÃO DE CUSTOS - CINE SANTANA")
print("="*75)
print(f"Valor Teto Estimado pela FCCR:        R$ 325.865,24")
print(f"Proposta Inicial Base Forte:          R$ 224.079,88 (Desconto: 31,23%)")
print(f"Lance Final da Base Forte:            R$ 200.000,00 (Desconto: 38,62%)")
print(f"Lance Vencedor Concorrente:           R$ 161.000,00 (Desconto: 50,59%!)")
print("-"*75)
print(f"Custo Direto Total de Mão de Obra:    R$ {tot_mo:,.2f} ({tot_mo/(tot_mo+tot_mat)*100:.1f}% do custo direto)")
print(f"Custo Direto Total de Materiais:      R$ {tot_mat:,.2f} ({tot_mat/(tot_mo+tot_mat)*100:.1f}% do custo direto)")
print(f"Custo Direto Total (MO + Mat):        R$ {tot_mo+tot_mat:,.2f}")
print(f"BDI Base Forte (20%):                 R$ {tot_geral - (tot_mo+tot_mat):,.2f}")
print("="*75)

# Breakdown of materials alone
print("\n--- ANÁLISE DOS MATERIAIS ISOLADOS ---")
print(f"Somente em TINTAS e MATERIAIS homologados pelo COMPHAC (Coral/Suvinil Premium Acetinado, verniz, manta, fita, papelão):")
print(f"-> Custo de Materiais na proposta de R$ 224k: R$ {tot_mat:,.2f}")
print(f"Se a empresa ganhou por R$ 161.000,00:")
# How much is left for labor and taxes and BDI?
print(f"Se os materiais custam R$ {tot_mat:,.2f}, sobrariam apenas R$ {161000 - tot_mat:,.2f} para PAGAR TODA A MÃO DE OBRA, ENCARGOS, TRIBUTOS E BDI!")
