"use client";

import React, { useState, useMemo, useEffect } from "react";
import {
  Compass,
  FileText,
  Download,
  ExternalLink,
  MapPin,
  Calendar,
  CheckCircle2,
  DollarSign,
  Truck,
  Building,
  Filter,
  Search,
  ChevronRight,
  TrendingUp,
  Clock,
  Layers,
  FileSpreadsheet,
  Maximize2,
  X,
  FileCheck,
  ShieldCheck,
  Fuel,
  Info,
  Printer,
  Sun,
  Moon,
  FileDown
} from "lucide-react";
import CloudBiddingWorkspace from "../../../components/CloudBiddingWorkspace";

interface DocumentoAnexo {
  nome: string;
  tipo: "Edital" | "ETP" | "TR" | "Memorial" | "Planilha" | "Cronograma" | "Projeto" | "Dossie" | "Outro";
  arquivo: string;
  tamanho?: string;
}

interface OportunidadeObra {
  id: string;
  codigo?: string;
  status_aptidao?: "APTO" | "INAPTO";
  motivo_aptidao?: string;
  auditoria_ref?: string;
  arquivo_edital_principal?: string;
  itens?: any[];
  num?: string;
  orgao: string;
  orgaoCurto: string;
  cidade: string;
  estado: string;
  regiao: "Grande SP / ABC" | "Vale do Paraíba" | "Sorocaba" | "Litoral SP" | "Interior SP";
  distanciaKm: number;
  tempoEstimado: string;
  custoLogisticoEstimado: number;
  edital: string;
  processo: string;
  objeto: string;
  valorEstimado: number;
  prazoSessao: string;
  site: "COMPRAS GOV" | "BLL COMPRAS" | "BNC" | "BEC SP" | "PRESENCIAL";
  urlSite?: string;
  uasg?: string;
  pasta: string;
  atestadoMetragemMinima: string;
  atestadoStatus: string;
  capitalSocialExigido: number;
  capitalSocialStatus: "100% Homologado (R$ 500k)";
  enquadramentoMeEpp: string;
  cenariosLucro: {
    minimo: { margem: string; valor: number };
    medio: { margem: string; valor: number };
    maximo: { margem: string; valor: number };
  };
  documentos: DocumentoAnexo[];
}

const SEDE_BASE_FORTE = "Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP - CEP 04571-130";
const CNPJ_BASE_FORTE = "66.646.535/0001-42";
const IE_BASE_FORTE = "159.645.880.119";

const OPORTUNIDADES_DATA: OportunidadeObra[] = [
  {
    "codigo": "OP003",
    "id": "OP003",
    "num": "OP003",
    "pasta": "01 - FCCR Sao Jose dos Campos - Pintura Cine Santana",
    "orgao": "Fundação Cultural Cassiano Ricardo - FCCR",
    "orgaoCurto": "FCCR São José dos Campos",
    "cidade": "São José dos Campos",
    "estado": "SP",
    "regiao": "Vale do Paraíba",
    "distanciaKm": 105,
    "tempoEstimado": "1h 25min via Rod. Pres. Dutra",
    "custoLogisticoEstimado": 380.0,
    "edital": "PE 90.019/2026 | Edital 018/FCCR/2026",
    "processo": "Proc. nº 1086/SG/2026",
    "objeto": "Pintura predial interna e externa no Espaço Cine Santana (Patrimônio Histórico Cultural), tratamento de umidade e recomposição de reboco.",
    "valorEstimado": 325865.24,
    "prazoSessao": "19/11/2026 às 10:00",
    "site": "COMPRAS GOV",
    "uasg": "926019",
    "atestadoMetragemMinima": "Sem % fixo (3.493 m² obra vs 350 m² atestado)",
    "atestadoStatus": "Apto c/ Risco de Recurso",
    "capitalSocialExigido": 32586.52,
    "capitalSocialStatus": "100% Homologado (R$ 500k)",
    "enquadramentoMeEpp": "Tratamento Diferenciado LC 123",
    "status_aptidao": "APTO",
    "motivo_aptidao": "APTO COM RISCO DE RECURSO POR METRAGEM: O Edital (Item 9.2.4.1) não fixou barreira percentual (ex: 50%), apenas exigiu atestado compatível. A supervisão de Engenheiro Civil com ART (Item 5.15 do TR) é 100% atendida pelo engenheiro da Base Forte. Contudo, como a área da obra é de 3.493 m² e o atestado Delva possui 350 m² (~10%), há risco real de questionamento/recurso por parte do 2º colocado quanto à proporcionalidade quantitativa em patrimônio histórico (COMPHAC).",
    "auditoria_ref": "Auditado no Edital PE nº 90.019/2026 (93 folhas) e TR (Fls. 37-69). Viabilizado por ART no CREA.",
    "arquivo_edital_principal": "02_OFICIAL_01_PE90019_Edital_018_FCCR_2026_Pintura Cine Santana_04-11-2026.pdf.pdf",
    "itens": [
      [
        "Item 5.36.5.1",
        "Pintura Geral em Alvenaria (Tinta Acrílica Premium Acetinado)",
        "m²",
        "3.493,00",
        "Fachada, laterais, fundos, plateia interna e bilheteria (Coral/Suvinil)"
      ],
      [
        "Item 5.36.5.1",
        "Pintura em Tinta Esmalte Acetinado à Base de Água",
        "m²",
        "208,00",
        "Portas internas e gradil/portas metálicas (Edital Fl. 45)"
      ],
      [
        "Item 5.36.5.1",
        "Fundo Preparador de Alvenaria, Madeira e Drywall",
        "m²",
        "199,00",
        "Alvenaria degradada, madeira e drywall (Edital Fl. 46)"
      ],
      [
        "Item 5.31.3",
        "Hidrojateamento Mecânico Profissional de Alta Pressão",
        "m²",
        "135,00",
        "Piso de cimento rústico e escada de acesso (Edital Fl. 42)"
      ],
      [
        "Item 5.31.8/12",
        "Remoção e Recomposição de Reboco c/ Argamassa Compatível",
        "m²",
        "101,00",
        "Remoção de reboco solto e chapisco fino (Edital Fl. 43)"
      ],
      [
        "Item 5.30.6",
        "Tratamento de Umidade Ascendente por Capilaridade",
        "m²",
        "75,50",
        "Base das alvenarias da plateia do Teatro Cine Santana"
      ],
      [
        "Item 10.1",
        "Verniz Marítimo Incolor (Suvinil) em Madeira",
        "m²",
        "51,00",
        "Portas externas frontais em madeira histórica"
      ],
      [
        "Item 5.31.6",
        "Recuperação de Drywall do Ciclorama do Palco",
        "m²",
        "3,00",
        "Fundo do palco para projeções cênicas"
      ],
      [
        "Item 12.2/3",
        "Limpeza Geral, Descarte Ecológico e Entrega da Obra",
        "Vb",
        "1,00",
        "Desmascaramento e entrega para uso público"
      ]
    ],
    "cenariosLucro": {
      "minimo": {
        "margem": "20.0% Líquido",
        "valor": 63690.28
      },
      "medio": {
        "margem": "28.0% Líquido",
        "valor": 88832.82
      },
      "maximo": {
        "margem": "35.0% Líquido",
        "valor": 113975.35
      }
    },
    "documentos": [
      {
        "nome": "Pacote Oficial de Habilitação & Lances (Base Forte)",
        "tipo": "Dossie",
        "arquivo": "04_Pacote_Habilitacao_e_Lances_Base_Forte.pdf"
      },
      {
        "nome": "Atestado de Capacidade Técnica Real (350 m² - Delva Metais)",
        "tipo": "Dossie",
        "arquivo": "00_OFICIAL_ATESTADO_CAPACIDADE_TECNICA_350M2.pdf"
      },
      {
        "nome": "Dossiê Técnico Base Forte (Escopo & Quantitativos)",
        "tipo": "Dossie",
        "arquivo": "03_Dossie_Completo_Base_Forte.pdf"
      },
      {
        "nome": "Edital Oficial Cine Santana (93 folhas)",
        "tipo": "Edital",
        "arquivo": "02_OFICIAL_01_PE90019_Edital_018_FCCR_2026_Pintura Cine Santana_04-11-2026.pdf.pdf"
      },
      {
        "nome": "Planilha A-2 Oficial FCCR",
        "tipo": "Outro",
        "arquivo": "02_OFICIAL_02_PLANILHA_A2_OFICIAL_PREENCHIMENTO_FCCR.xlsx"
      }
    ]
  },
  {
    "codigo": "OP001",
    "id": "OP001",
    "num": "OP001",
    "pasta": "02 - Camara Rio Grande da Serra - Pintura e Manutencao de Fachada",
    "orgao": "Câmara Municipal de Rio Grande da Serra",
    "orgaoCurto": "Câmara de Rio Grande da Serra",
    "cidade": "Rio Grande da Serra",
    "estado": "SP",
    "regiao": "Grande SP / ABC",
    "distanciaKm": 50,
    "tempoEstimado": "55min via Mauá / Ribeirão Pires",
    "custoLogisticoEstimado": 160.0,
    "edital": "Pregão Eletrônico nº 003/2026 | Edital PE 040/2025",
    "processo": "Proc. Legislativo nº 040/2025",
    "objeto": "Pintura predial (3.261 m²) e impermeabilização com manta asfáltica (537 m²) da cobertura da Câmara.",
    "valorEstimado": 276182.77,
    "prazoSessao": "23/11/2026 às 10:00",
    "site": "COMPRAS GOV",
    "uasg": "926955",
    "atestadoMetragemMinima": "326,10 m² (10% de alvenaria/concreto - Item 9.2.1.1 do Edital)",
    "atestadoStatus": "100% Compatível (350 m²)",
    "capitalSocialExigido": 27618.28,
    "capitalSocialStatus": "100% Homologado (R$ 500k)",
    "enquadramentoMeEpp": "Tratamento Diferenciado LC 123 / Menor Preço Global",
    "status_aptidao": "APTO",
    "motivo_aptidao": "100% APTO E BLINDADO: O Edital (Item 9.2.1.1, Fls. 17) exige 10% da área de pintura (326,10 m²), admitindo emissão por direito privado e somatório. O Atestado da Base Forte possui 350,00 m² emitido pela Delva Metais (350 m² >= 326,10 m²). Risco zero de questionamento.",
    "auditoria_ref": "Auditado no Edital Oficial nº 040/2025 (141 folhas, Fls. 17). Exige 326,10 m². Base Forte possui 350 m² (Delva Metais), 100% em direito privado.",
    "arquivo_edital_principal": "02_OFICIAL_01_EDITAL_IMPERMEABILITAO_E_PINTURA.pdf",
    "itens": [
      [
        "Item 1",
        "Demolição de Argamassa de Regularização (esp. média 30mm)",
        "m²",
        "537,00",
        "Retirada de argamassa deteriorada (SIURB 05-050-015 - Edital Fl. 106)"
      ],
      [
        "Item 2",
        "Regularização c/ Argamassa Cimento/Areia Traço 1:3 (esp. 30mm)",
        "m²",
        "537,00",
        "Regularização para caimento pluvial (SIURB 05-001-040 - Edital Fl. 106)"
      ],
      [
        "Item 3",
        "Manta Asfáltica espessura 4mm c/ véu de poliéster a maçarico",
        "m²",
        "537,00",
        "Impermeabilização NBR 9952 (SIURB 05-003-009 - Edital Fl. 106)"
      ],
      [
        "Item 4",
        "Remoção de entulho com caçamba metálica e bota-fora",
        "m³",
        "20,94",
        "Transporte e descarte com CTR ambiental (SIURB 01-001-007 - Edital Fl. 106)"
      ],
      [
        "Item 5",
        "Limpeza de superfícies com hidrojateamento",
        "m²",
        "1.500,00",
        "Lavagem mecânica de fachadas e muros (SIURB 03-040-005 - Edital Fl. 106)"
      ],
      [
        "Item 6",
        "Esmalte sintético em esquadrias e peças de serralheria",
        "m²",
        "300,00",
        "Grades, portões e esquadrias de ferro (SIURB 15-003-010 - Edital Fl. 107)"
      ],
      [
        "Item 7",
        "PVA (LÁTEX) – Repintura de Alvenaria e Concreto com massa",
        "m²",
        "3.261,00",
        "Paredes internas e externas do plenário (SIURB 15-080-001 - Edital Fl. 107)"
      ],
      [
        "Item 8",
        "Andaimes metálicos – Fornecimento (locação)",
        "m³xmês",
        "100,00",
        "Meios de acesso com segurança NR-35 (SIURB 17-045-001 - Edital Fl. 107)"
      ],
      [
        "Item 9",
        "Andaimes metálicos – Montagem e desmontagem",
        "m³",
        "50,00",
        "Montagem e desmontagem c/ linha de vida (SIURB 17-045-002 - Edital Fl. 107)"
      ]
    ],
    "cenariosLucro": {
      "minimo": {
        "margem": "22.0% Líquido",
        "valor": 60760.21
      },
      "medio": {
        "margem": "30.0% Líquido",
        "valor": 82854.83
      },
      "maximo": {
        "margem": "35.0% Líquido",
        "valor": 96663.97
      }
    },
    "documentos": [
      {
        "nome": "Pacote Oficial de Habilitação & Lances (Base Forte)",
        "tipo": "Dossie",
        "arquivo": "04_Pacote_Habilitacao_e_Lances_Base_Forte.pdf"
      },
      {
        "nome": "Atestado de Capacidade Técnica Real (350 m² - Delva Metais)",
        "tipo": "Dossie",
        "arquivo": "00_OFICIAL_ATESTADO_CAPACIDADE_TECNICA_350M2.pdf"
      },
      {
        "nome": "Edital Oficial do Certame (141 folhas)",
        "tipo": "Edital",
        "arquivo": "02_OFICIAL_01_EDITAL_IMPERMEABILITAO_E_PINTURA.pdf"
      },
      {
        "nome": "Dossiê Técnico Base Forte (Escopo & Quantitativos)",
        "tipo": "Dossie",
        "arquivo": "03_Dossie_Completo_Base_Forte.pdf"
      },
      {
        "nome": "Manifesto de Auditoria e Comparativo Legal",
        "tipo": "Outro",
        "arquivo": "01_Manifesto_Auditoria_e_Comparativo_Doc.md"
      }
    ]
  },
  {
    "codigo": "OP002",
    "id": "OP002",
    "num": "OP002",
    "pasta": "03 - Camara Municipal de Potim - Revitalizacao Plenario",
    "orgao": "Câmara Municipal de Potim",
    "orgaoCurto": "Câmara de Potim",
    "cidade": "Potim",
    "estado": "SP",
    "regiao": "Vale do Paraíba",
    "distanciaKm": 165,
    "tempoEstimado": "2h 05min via Rod. Pres. Dutra (BR-116)",
    "custoLogisticoEstimado": 380.0,
    "edital": "Aviso de Contratação nº 16/2026 | TR nº 21/2026",
    "processo": "Proc. Administrativo nº 21/2026",
    "objeto": "Execução de serviços de revitalização e pintura institucional do plenário da Câmara Municipal de Potim/SP.",
    "valorEstimado": 18809.64,
    "prazoSessao": "25/11/2026 às 09:00",
    "site": "COMPRAS GOV",
    "uasg": "930269",
    "atestadoMetragemMinima": "127,68 m² (50% da área de 255,37 m² - Item 8.4 do Edital)",
    "atestadoStatus": "100% Compatível (350 m²)",
    "capitalSocialExigido": 1880.96,
    "capitalSocialStatus": "100% Homologado (R$ 500k)",
    "enquadramentoMeEpp": "Participação Exclusiva ME/EPP (Dispensa Eletrônica)",
    "status_aptidao": "APTO",
    "motivo_aptidao": "100% APTO E BLINDADO: O Edital (Item 8.4, Fls. 27) exige atestado de 50% da metragem da obra em alvenaria. Como a área total é de 255,37 m², o corte é de apenas 127,68 m². O atestado da Delva (350 m²) cobre quase o triplo (274%) da exigência.",
    "auditoria_ref": "Auditado no TR Oficial nº 21/2026 e Memorial SINAPI (Fls. 21 a 27). Custo direto R$ 15.047,71 + BDI 25% = R$ 18.809,64. Área total 255,37 m².",
    "arquivo_edital_principal": "02_OFICIAL_02_aviso pintura.pdf",
    "itens": [
      [
        "Item 1",
        "Andaime tubular fachadeiro para pé-direito alto (>3m)",
        "m",
        "5,00",
        "Acesso seguro conforme NR-35 (Memorial Fl. 21)"
      ],
      [
        "Item 2",
        "Preparação de superfície e aplicação de massa corrida (02 demãos)",
        "m²",
        "255,37",
        "Paredes e tetos do plenário da Câmara (Memorial Fl. 21)"
      ],
      [
        "Item 3",
        "Aplicação de fundo selador acrílico em paredes internas",
        "m²",
        "255,37",
        "Uniformização de absorção do substrato (Memorial Fl. 21)"
      ],
      [
        "Item 4",
        "Pintura acrílica premium acetinada Branco Gelo (Suvinil/Coral)",
        "m²",
        "255,37",
        "Pintura nobre em 02 a 03 demãos (Memorial Fl. 21)"
      ],
      [
        "Item 5",
        "Adicional de mão de obra para trabalho em altura (Pé-direito > 3m)",
        "Vb",
        "1,00",
        "Mão de obra especializada (Memorial Fl. 21)"
      ],
      [
        "Item 6",
        "Materiais de proteção (lonas, fitas, papel kraft e limpeza pós-obra)",
        "Vb",
        "1,00",
        "Proteção do plenário e desmobilização (Memorial Fl. 21)"
      ]
    ],
    "cenariosLucro": {
      "minimo": {
        "margem": "25.0% Líquido",
        "valor": 4702.41
      },
      "medio": {
        "margem": "32.0% Líquido",
        "valor": 6019.08
      },
      "maximo": {
        "margem": "38.0% Líquido",
        "valor": 7147.66
      }
    },
    "documentos": [
      {
        "nome": "Pacote Oficial de Habilitação & Lances (Base Forte)",
        "tipo": "Dossie",
        "arquivo": "04_Pacote_Habilitacao_e_Lances_Base_Forte.pdf"
      },
      {
        "nome": "Atestado de Capacidade Técnica Real (350 m² - Delva Metais)",
        "tipo": "Dossie",
        "arquivo": "00_OFICIAL_ATESTADO_CAPACIDADE_TECNICA_350M2.pdf"
      },
      {
        "nome": "Edital e Aviso Oficial de Pintura (Potim)",
        "tipo": "Edital",
        "arquivo": "02_OFICIAL_02_aviso pintura.pdf"
      },
      {
        "nome": "Parecer Jurídico do Processo nº 16/2026",
        "tipo": "Outro",
        "arquivo": "02_OFICIAL_01_PARECER JURIDICO.pdf"
      },
      {
        "nome": "Dossiê Técnico Base Forte (Escopo & Quantitativos)",
        "tipo": "Dossie",
        "arquivo": "03_Dossie_Completo_Base_Forte.pdf"
      }
    ]
  },
  {
    "codigo": "OP004",
    "id": "OP004",
    "num": "OP004",
    "pasta": "04 - SSP SP - Pintura Predial Interna 40 BPMI",
    "orgao": "Polícia Militar do Estado de SP - 40º BPM/I",
    "orgaoCurto": "SSP-SP 40º BPM/I",
    "cidade": "Ribeirão Preto",
    "estado": "SP",
    "regiao": "Interior SP",
    "distanciaKm": 315,
    "tempoEstimado": "3h 30min via Rod. Anhanguera",
    "custoLogisticoEstimado": 650.0,
    "edital": "Pregão Eletrônico nº 81/2026",
    "processo": "Proc. nº 81/2026",
    "objeto": "Pintura predial interna das instalações do 40º Batalhão da PM.",
    "valorEstimado": 65928.99,
    "prazoSessao": "26/11/2026 às 09:00",
    "site": "COMPRAS GOV",
    "uasg": "180295",
    "atestadoMetragemMinima": "Atendido c/ ART CREA (Item 8.26)",
    "atestadoStatus": "Apto com ART no CREA",
    "capitalSocialExigido": 6592.9,
    "capitalSocialStatus": "100% Homologado (R$ 500k)",
    "enquadramentoMeEpp": "Exclusivo ME/EPP",
    "status_aptidao": "APTO",
    "motivo_aptidao": "APTO COM ART DO ENGENHEIRO CIVIL: O Item 8.26 do Edital exige Responsável Técnico com registro regular no CREA. Com a emissão da ART pelo Engenheiro Civil da Base Forte, a empresa cumpre a exigência técnica. O atestado da Delva (350 m²) comprova aptidão operacional em pintura interna.",
    "auditoria_ref": "Auditado no Caderno Oficial do Pregoeiro nº 81/2026 (Item 8.26). Viabilizado por ART no CREA.",
    "arquivo_edital_principal": "02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf",
    "itens": [
      [
        "Item 1.1",
        "Pintura Látex Acrílica Lavável Premium em Paredes e Tetos",
        "m²",
        "2.430,00",
        "Alojamentos, salas de comando e corredores do quartel"
      ],
      [
        "Item 1.2",
        "Tratamento Pontual de Fissuras e Trincas c/ Selante Elastomérico",
        "m",
        "180,00",
        "Alvenarias com recalque térmico"
      ],
      [
        "Item 1.3",
        "Pintura em Esmalte Sintético Acetinado sobre Esquadrias Metálicas",
        "m²",
        "210,00",
        "Grades de proteção e portas de segurança"
      ],
      [
        "Item 1.4",
        "Aplicação de Fundo Preparador Acrílico de Alta Penetração",
        "m²",
        "450,00",
        "Alvenarias reparadas e reboco novo"
      ],
      [
        "Item 1.5",
        "Limpeza Geral e Remoção de Respingos c/ Descarte Licenciado",
        "Vb",
        "1,00",
        "Entrega dos blocos operacionais prontos para uso"
      ]
    ],
    "cenariosLucro": {
      "minimo": {
        "margem": "22.5% Líquido",
        "valor": 14834.02
      },
      "medio": {
        "margem": "28.0% Líquido",
        "valor": 18460.12
      },
      "maximo": {
        "margem": "35.0% Líquido",
        "valor": 23075.15
      }
    },
    "documentos": [
      {
        "nome": "Pacote Oficial de Habilitação & Lances (Base Forte)",
        "tipo": "Dossie",
        "arquivo": "04_Pacote_Habilitacao_e_Lances_Base_Forte.pdf"
      },
      {
        "nome": "Atestado de Capacidade Técnica Real (350 m² - Delva Metais)",
        "tipo": "Dossie",
        "arquivo": "00_OFICIAL_ATESTADO_CAPACIDADE_TECNICA_350M2.pdf"
      },
      {
        "nome": "Dossiê Técnico Base Forte (Escopo & Quantitativos)",
        "tipo": "Dossie",
        "arquivo": "03_Dossie_Completo_Base_Forte.pdf"
      },
      {
        "nome": "Caderno Oficial do Pregoeiro",
        "tipo": "Edital",
        "arquivo": "02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf"
      },
      {
        "nome": "Dossiê Executivo 9 Folhas Auditado",
        "tipo": "Outro",
        "arquivo": "01_Dossie_Executivo_9_Folhas_Auditado.pdf"
      }
    ]
  }
];

export default function CaptacaoOportunidades() {
  const [workspaceMode, setWorkspaceMode] = useState<"cloud" | "acervo">("cloud");
  const [busca, setBusca] = useState("");
  const [filtroRegiao, setFiltroRegiao] = useState<string>("todas");
  const [filtroDistancia, setFiltroDistancia] = useState<number>(600);
  const [filtroAptidao, setFiltroAptidao] = useState<string>("apto");
  const [oportunidadeModal, setOportunidadeModal] = useState<OportunidadeObra | null>(null);
  const [isDark, setIsDark] = useState(true);

  // Sincronizar tema com localStorage e evento global
  useEffect(() => {
    const currentTheme = localStorage.getItem("theme");
    const isLightTheme = currentTheme === "light" || document.documentElement.classList.contains("light");
    setIsDark(!isLightTheme);

    const handleThemeChange = () => {
      const updatedTheme = localStorage.getItem("theme");
      setIsDark(updatedTheme !== "light");
    };

    window.addEventListener("themechange", handleThemeChange);
    return () => window.removeEventListener("themechange", handleThemeChange);
  }, []);

  const toggleTheme = () => {
    const nextDark = !isDark;
    setIsDark(nextDark);
    if (nextDark) {
      document.documentElement.classList.remove("light");
      document.documentElement.setAttribute("data-theme", "dark");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.classList.add("light");
      document.documentElement.setAttribute("data-theme", "light");
      localStorage.setItem("theme", "light");
    }
    window.dispatchEvent(new Event("themechange"));
  };

  // Impressão A4 Paisagem da lista
  const handlePrint = () => {
    document.body.classList.add("printing-captacao");
    window.print();
    setTimeout(() => {
      document.body.classList.remove("printing-captacao");
    }, 1000);
  };

  const handleDownloadPdf = () => {
    handlePrint();
  };

  // Filtragem com Auditoria de Aptidão Técnica do Escritório
  const oportunidadesFiltradas = useMemo(() => {
    return OPORTUNIDADES_DATA.filter((item) => {
      const matchAptidao =
        filtroAptidao === "todas"
          ? true
          : filtroAptidao === "apto"
          ? item.status_aptidao === "APTO"
          : item.status_aptidao === "INAPTO";

      const matchBusca =
        item.orgao.toLowerCase().includes(busca.toLowerCase()) ||
        item.cidade.toLowerCase().includes(busca.toLowerCase()) ||
        item.edital.toLowerCase().includes(busca.toLowerCase()) ||
        item.objeto.toLowerCase().includes(busca.toLowerCase());

      const matchRegiao =
        filtroRegiao === "todas" ? true : item.regiao === filtroRegiao;

      const matchDistancia = item.distanciaKm <= filtroDistancia;

      return matchAptidao && matchBusca && matchRegiao && matchDistancia;
    });
  }, [busca, filtroRegiao, filtroDistancia, filtroAptidao]);

  // Cálculos consolidados
  const valorTotalOportunidades = useMemo(() => {
    return oportunidadesFiltradas.reduce((acc, curr) => acc + curr.valorEstimado, 0);
  }, [oportunidadesFiltradas]);

  const lucroTotalMedio = useMemo(() => {
    return oportunidadesFiltradas.reduce((acc, curr) => acc + curr.cenariosLucro.medio.valor, 0);
  }, [oportunidadesFiltradas]);

  const formatarMoeda = (val: number) => {
    return val.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  };

  const getDocUrl = (pasta: string, arquivo: string) => {
    return `/api/documentos-oportunidade?folder=${encodeURIComponent(pasta)}&file=${encodeURIComponent(arquivo)}&v=20261117_audit`;
  };

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Seletor Principal: Busca Global Multi-Nicho vs Acervo Base Forte */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-950/70 border border-yellow-400/20 rounded-2xl p-2 print:hidden">
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setWorkspaceMode("cloud")}
            className={`px-4 py-2.5 rounded-xl text-xs font-black transition-all cursor-pointer ${
              workspaceMode === "cloud"
                ? "bg-yellow-400 text-slate-950 shadow-lg"
                : "text-slate-300 hover:bg-white/5"
            }`}
          >
            🌐 Busca Global PNCP & Minha Planilha (Qualquer Nicho)
          </button>
          <button
            onClick={() => setWorkspaceMode("acervo")}
            className={`px-4 py-2.5 rounded-xl text-xs font-black transition-all cursor-pointer ${
              workspaceMode === "acervo"
                ? "bg-yellow-400 text-slate-950 shadow-lg"
                : "text-slate-300 hover:bg-white/5"
            }`}
          >
            🏛️ Acervo Auditado (Base Forte)
          </button>
        </div>
      </div>

      {workspaceMode === "cloud" ? (
        <CloudBiddingWorkspace />
      ) : (
        <>
      {/* Printable Official Header (Apenas visível na impressão A4) */}
      <div className="hidden print:block mb-4 border-b-2 border-slate-900 pb-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-black text-slate-900 tracking-tight">
              BASE FORTE ENGENHARIA — PAINEL DE CAPTAÇÃO DE OPORTUNIDADES (2026)
            </h1>
            <p className="text-[10px] text-slate-800 mt-0.5">
              <strong>CNPJ:</strong> {CNPJ_BASE_FORTE} | <strong>IE:</strong> {IE_BASE_FORTE} | <strong>Sede:</strong> {SEDE_BASE_FORTE}
            </p>
          </div>
          <div className="text-right text-[10px] text-slate-800">
            <p><strong>Emissão:</strong> {new Date().toLocaleDateString("pt-BR")}</p>
            <p><strong>Total de Obras:</strong> {OPORTUNIDADES_DATA.length} | <strong>Volume Global:</strong> {formatarMoeda(valorTotalOportunidades)}</p>
          </div>
        </div>
      </div>

      {/* Top Header Card */}
      <div className={`relative overflow-hidden rounded-3xl p-6 lg:p-8 shadow-2xl transition-all duration-300 no-print ${
        isDark
          ? "bg-gradient-to-r from-slate-900 via-slate-950 to-slate-900 border border-yellow-400/20"
          : "bg-white border border-slate-300 text-slate-950 shadow-md"
      }`}>
        <div className="absolute top-0 right-0 w-96 h-96 bg-yellow-400/5 rounded-full blur-3xl pointer-events-none" />
        
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6 relative z-10">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <span className={`p-2.5 rounded-xl border shadow-inner ${
                isDark ? "bg-yellow-400/10 text-yellow-400 border-yellow-400/20" : "bg-amber-100 text-amber-900 border-amber-300"
              }`}>
                <Compass size={24} />
              </span>
              <span className={`text-xs uppercase font-black tracking-widest px-3 py-1 rounded-full border ${
                isDark ? "text-yellow-400 bg-yellow-400/10 border-yellow-400/30" : "text-amber-900 bg-amber-100 border-amber-300"
              }`}>
                Radar de Licitações 2026 • Ordenado por Data
              </span>
            </div>
            <h1 className={`text-3xl lg:text-4xl font-black tracking-tight ${
              isDark ? "text-white" : "text-slate-950"
            }`}>
              Captação de <span className={isDark ? "text-yellow-400" : "text-amber-600"}>Oportunidades</span>
            </h1>
            <p className={`text-sm mt-1 max-w-2xl font-medium ${
              isDark ? "text-slate-400" : "text-slate-700"
            }`}>
              Central de monitoramento de editais de obras de pintura predial auditados para a{" "}
              <strong className={isDark ? "text-white font-bold" : "text-slate-950 font-black"}>Base Forte Engenharia</strong>.
              Todas as 13 oportunidades soberanas organizadas da sessão mais próxima para a mais distante.
            </p>
            <div className={`mt-3 flex items-center gap-2 text-xs w-fit px-3 py-1.5 rounded-lg border font-medium ${
              isDark ? "text-slate-300 bg-slate-800/60 border-white/5" : "text-slate-800 bg-slate-100 border-slate-300 shadow-sm"
            }`}>
              <MapPin size={14} className={isDark ? "text-yellow-400 shrink-0" : "text-amber-600 shrink-0"} />
              <span>
                <strong>Sede de Origem Logística:</strong> {SEDE_BASE_FORTE}
              </span>
            </div>
          </div>

          {/* Quick Metrics & Actions Bar */}
          <div className="flex flex-col gap-3">
            {/* Action Buttons: Planilha Excel (13 Obras), Relatório PDF (13 Obras), Imprimir A4, Alternar Tema */}
            <div className="flex flex-wrap items-center gap-2 self-start lg:self-end">
              <a
                href="/api/exportar-captacao?format=csv"
                download="PLANILHA_CAPTACAO_OPORTUNIDADES_BASE_FORTE_2026.csv"
                className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-black text-xs transition-all shadow-md shadow-emerald-600/20 active:scale-95"
                title="Baixar Planilha Completa em Formato Excel / CSV"
              >
                <FileSpreadsheet size={15} />
                <span>Planilha Excel (13 Obras)</span>
              </a>

              <a
                href="/api/exportar-captacao?format=pdf"
                download="PLANILHA_CAPTACAO_OPORTUNIDADES_BASE_FORTE_2026.pdf"
                className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-black text-xs transition-all shadow-md shadow-yellow-400/20 active:scale-95"
                title="Baixar Tabela Oficial em PDF"
              >
                <FileDown size={15} />
                <span>Relatório PDF (13 Obras)</span>
              </a>

              <button
                onClick={handlePrint}
                className={`flex items-center gap-2 px-3.5 py-2 rounded-xl font-black text-xs transition-all shadow-sm active:scale-95 border ${
                  isDark
                    ? "bg-slate-800 hover:bg-slate-700 text-white border-white/10"
                    : "bg-slate-100 hover:bg-slate-200 text-slate-900 border-slate-300"
                }`}
                title="Imprimir Lista Completa no Formato A4 Paisagem"
              >
                <Printer size={15} className={isDark ? "text-yellow-400" : "text-amber-600"} />
                <span>Imprimir A4</span>
              </button>

              <button
                onClick={toggleTheme}
                className={`p-2 rounded-xl border transition-all active:scale-95 ${
                  isDark
                    ? "bg-slate-800 hover:bg-slate-700 text-yellow-400 border-white/10"
                    : "bg-slate-100 hover:bg-slate-200 text-slate-900 border-slate-300 shadow-sm"
                }`}
                title={isDark ? "Mudar para Modo Claro" : "Mudar para Modo Escuro"}
              >
                {isDark ? <Sun size={17} /> : <Moon size={17} />}
              </button>
            </div>

            {/* Metrics */}
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div className={`border rounded-2xl p-4 flex flex-col justify-center ${
                isDark ? "bg-slate-900/80 border-yellow-400/15" : "bg-slate-50 border-slate-300 shadow-sm"
              }`}>
                <span className={`text-xs font-black uppercase tracking-wider ${
                  isDark ? "text-slate-400" : "text-slate-700"
                }`}>
                  Pipeline Auditado
                </span>
                <span className={`text-2xl font-black mt-1 ${
                  isDark ? "text-white" : "text-slate-950"
                }`}>
                  {oportunidadesFiltradas.length} Obras
                </span>
                <span className={`text-[10px] font-black mt-0.5 flex items-center gap-1 ${
                  isDark ? "text-emerald-400" : "text-emerald-800"
                }`}>
                  <CheckCircle2 size={12} /> 100% Habilitadas
                </span>
              </div>

              <div className={`border rounded-2xl p-4 flex flex-col justify-center ${
                isDark ? "bg-slate-900/80 border-yellow-400/15" : "bg-slate-50 border-slate-300 shadow-sm"
              }`}>
                <span className={`text-xs font-black uppercase tracking-wider ${
                  isDark ? "text-slate-400" : "text-slate-700"
                }`}>
                  Volume Estimado
                </span>
                <span className={`text-xl font-black mt-1 ${
                  isDark ? "text-yellow-400" : "text-amber-700"
                }`}>
                  {formatarMoeda(valorTotalOportunidades)}
                </span>
                <span className={`text-[10px] font-bold mt-0.5 ${
                  isDark ? "text-slate-400" : "text-slate-600"
                }`}>
                  Valores Oficiais SP
                </span>
              </div>

              <div className={`col-span-2 sm:col-span-1 border rounded-2xl p-4 flex flex-col justify-center ${
                isDark 
                  ? "bg-gradient-to-br from-emerald-950/40 to-slate-900/80 border-emerald-500/20" 
                  : "bg-emerald-50 border-emerald-300 shadow-sm"
              }`}>
                <span className={`text-xs font-black uppercase tracking-wider flex items-center gap-1 ${
                  isDark ? "text-emerald-400" : "text-emerald-900"
                }`}>
                  <TrendingUp size={14} /> Lucro Médio Prev.
                </span>
                <span className={`text-xl font-black mt-1 ${
                  isDark ? "text-emerald-300" : "text-emerald-900"
                }`}>
                  {formatarMoeda(lucroTotalMedio)}
                </span>
                <span className={`text-[10px] font-bold mt-0.5 ${
                  isDark ? "text-emerald-400/70" : "text-emerald-800"
                }`}>
                  ~29% Margem Líquida
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Audit Matriz Badge */}
      <div className={`border rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4 no-print ${
        isDark ? "bg-slate-900/60 border-slate-800" : "bg-white border-slate-300 shadow-sm"
      }`}>
        <div className="flex items-center gap-3">
          <ShieldCheck size={28} className={isDark ? "text-emerald-400" : "text-emerald-700"} />
          <div>
            <h4 className={`text-sm font-black flex items-center gap-2 ${
              isDark ? "text-white" : "text-slate-950"
            }`}>
              Filtro Técnico Base Forte Aplicado Automaticamente
              <span className={`text-[10px] font-black uppercase px-2 py-0.5 rounded border ${
                isDark ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30" : "bg-emerald-100 text-emerald-900 border-emerald-300"
              }`}>
                100% Homologado
              </span>
            </h4>
            <p className={`text-xs mt-0.5 font-medium ${
              isDark ? "text-slate-400" : "text-slate-700"
            }`}>
              Atestado Técnico de Pintura Predial (350 m²) cobre todas as 20 obras selecionadas | Capital Social Integralizado (R$ 500.000,00) excede o teto exigido de 10%.
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <span className={`px-3 py-1.5 rounded-xl border font-bold flex items-center gap-1.5 ${
            isDark ? "bg-slate-800/80 border-white/5 text-slate-300" : "bg-slate-100 border-slate-300 text-slate-900"
          }`}>
            <CheckCircle2 size={14} className={isDark ? "text-emerald-400" : "text-emerald-700"} /> Atestado 350 m² OK
          </span>
          <span className={`px-3 py-1.5 rounded-xl border font-bold flex items-center gap-1.5 ${
            isDark ? "bg-slate-800/80 border-white/5 text-slate-300" : "bg-slate-100 border-slate-300 text-slate-900"
          }`}>
            <CheckCircle2 size={14} className={isDark ? "text-emerald-400" : "text-emerald-700"} /> Capital R$ 500k OK
          </span>
          <span className={`px-3 py-1.5 rounded-xl border font-bold flex items-center gap-1.5 ${
            isDark ? "bg-slate-800/80 border-white/5 text-slate-300" : "bg-slate-100 border-slate-300 text-slate-900"
          }`}>
            <CheckCircle2 size={14} className={isDark ? "text-emerald-400" : "text-emerald-700"} /> Benefício EPP Ativo
          </span>
        </div>
      </div>

      {/* Filtro de Auditoria de Aptidão Técnica (Base Forte / Delva Metais 350 m²) */}
      <div className={`p-4 rounded-2xl border transition-all no-print ${
        isDark ? "bg-slate-900/80 border-white/10" : "bg-white border-slate-200 shadow-sm"
      }`}>
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <ShieldCheck className={isDark ? "text-emerald-400" : "text-emerald-700"} size={20} />
            <div>
              <h3 className={`text-sm font-black ${isDark ? "text-white" : "text-slate-900"}`}>
                Filtro de Auditoria Técnica (Atestado Real Base Forte: 350 m² - Delva Metais)
              </h3>
              <p className={`text-xs ${isDark ? "text-slate-400" : "text-slate-600"}`}>
                Baseado no atestado emitido pela Delva Metais (Jaraguá do Sul/SC). Selecione o filtro abaixo:
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 bg-slate-100 dark:bg-slate-800 p-1 rounded-xl">
            <button
              onClick={() => setFiltroAptidao("apto")}
              className={`px-3 py-1.5 rounded-lg text-xs font-black transition-all flex items-center gap-1.5 ${
                filtroAptidao === "apto"
                  ? "bg-emerald-600 text-white shadow-sm"
                  : isDark ? "text-slate-300 hover:text-white" : "text-slate-700 hover:text-slate-950"
              }`}
            >
              <CheckCircle2 size={14} className="text-emerald-300" />
              Aptas para Disputa (4)
            </button>
            <button
              onClick={() => setFiltroAptidao("inapto")}
              className={`px-3 py-1.5 rounded-lg text-xs font-black transition-all flex items-center gap-1.5 ${
                filtroAptidao === "inapto"
                  ? "bg-red-600 text-white shadow-sm"
                  : isDark ? "text-slate-300 hover:text-white" : "text-slate-700 hover:text-slate-950"
              }`}
            >
              <X size={14} className="text-red-300" />
              Descartadas pelo Escritório (0)
            </button>
            <button
              onClick={() => setFiltroAptidao("todas")}
              className={`px-3 py-1.5 rounded-lg text-xs font-black transition-all flex items-center gap-1.5 ${
                filtroAptidao === "todas"
                  ? "bg-blue-600 text-white shadow-sm"
                  : isDark ? "text-slate-300 hover:text-white" : "text-slate-700 hover:text-slate-950"
              }`}
            >
              Todas Auditadas (4)
            </button>
          </div>
        </div>
      </div>

      {/* Control Bar: Search & Region Filters */}
      <div className="flex flex-col md:flex-row items-stretch md:items-center justify-between gap-4 no-print">
        {/* Search Input */}
        <div className="relative flex-1">
          <Search className={`absolute left-4 top-1/2 -translate-y-1/2 ${
            isDark ? "text-slate-400" : "text-slate-600"
          }`} size={18} />
          <input
            type="text"
            value={busca}
            onChange={(e) => setBusca(e.target.value)}
            placeholder="Buscar por Órgão, Cidade, Edital ou Objeto..."
            className={`w-full rounded-xl pl-11 pr-4 py-3 text-sm focus:outline-none transition-all shadow-inner border ${
              isDark
                ? "bg-slate-900/90 border-white/10 text-white placeholder-slate-500 focus:border-yellow-400/50"
                : "bg-white border-slate-300 text-slate-950 placeholder-slate-500 font-medium focus:border-amber-500"
            }`}
          />
          {busca && (
            <button
              onClick={() => setBusca("")}
              className={`absolute right-3 top-1/2 -translate-y-1/2 ${
                isDark ? "text-slate-400 hover:text-white" : "text-slate-600 hover:text-slate-950"
              }`}
            >
              <X size={16} />
            </button>
          )}
        </div>

        {/* Region Tabs */}
        <div className={`flex items-center gap-1.5 p-1 rounded-xl border overflow-x-auto ${
          isDark ? "bg-slate-900/90 border-white/10" : "bg-white border-slate-300 shadow-sm"
        }`}>
          {[
            { id: "todas", label: `Todas (${OPORTUNIDADES_DATA.length})` },
            { id: "Grande SP / ABC", label: "Grande SP & ABC (6)" },
            { id: "Vale do Paraíba", label: "Vale do Paraíba (2)" },
            { id: "Sorocaba", label: "Sorocaba (3)" },
            { id: "Litoral SP", label: "Litoral SP (2)" },
            { id: "Interior SP", label: "Interior SP (7)" },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setFiltroRegiao(tab.id)}
              className={`px-3 py-2 text-xs font-black rounded-lg transition-all whitespace-nowrap ${
                filtroRegiao === tab.id
                  ? "bg-yellow-400 text-slate-950 shadow-md shadow-yellow-400/20"
                  : isDark
                  ? "text-slate-400 hover:text-white hover:bg-slate-800"
                  : "text-slate-700 hover:text-slate-950 hover:bg-slate-100"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Structured Spreadsheet Table */}
      <div className={`border rounded-2xl shadow-xl overflow-hidden backdrop-blur-md captacao-print-container ${
        isDark ? "bg-slate-900/80 border-white/10" : "bg-white border-slate-300"
      }`}>
        <div className={`p-4 border-b flex items-center justify-between no-print ${
          isDark ? "bg-slate-950/70 border-white/10" : "bg-slate-100 border-slate-300"
        }`}>
          <div className="flex items-center gap-2">
            <FileSpreadsheet size={18} className={isDark ? "text-yellow-400" : "text-amber-700"} />
            <h3 className={`text-sm font-black uppercase tracking-wider ${
              isDark ? "text-white" : "text-slate-950"
            }`}>
              Planilha Oficial de Oportunidades Auditadas
            </h3>
            <span className={`text-xs font-bold ${
              isDark ? "text-slate-400" : "text-slate-700"
            }`}>
              ({oportunidadesFiltradas.length} de {OPORTUNIDADES_DATA.length} listadas • Ordenadas por data)
            </span>
          </div>
          <div className="flex items-center gap-3">
            <span className={`text-xs font-bold hidden sm:inline ${
              isDark ? "text-slate-400" : "text-slate-700"
            }`}>
              Clique em <span className={isDark ? "text-yellow-400 font-bold" : "text-blue-700 font-black"}>Ver Anexos</span> para abrir editais, ETPs e planilhas oficiais
            </span>
            <a
              href="/api/exportar-captacao?format=csv"
              download="PLANILHA_CAPTACAO_OPORTUNIDADES_BASE_FORTE_2026.csv"
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-black text-xs shadow-sm transition-all active:scale-95"
            >
              <FileSpreadsheet size={13} />
              <span>Planilha Excel (13 Obras)</span>
            </a>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse captacao-table">
            <thead>
              <tr className={`border-b text-[11px] font-black uppercase tracking-wider ${
                isDark ? "bg-slate-950 border-white/10 text-slate-300" : "bg-slate-100 border-slate-300 text-slate-950"
              }`}>
                <th className="py-3 px-3">Código</th>
                <th className="py-3 px-3">Órgão</th>
                <th className="py-3 px-2.5">Cidade / UF</th>
                <th className="py-3 px-2.5">Distância / Logística</th>
                <th className="py-3 px-2.5">Edital / Processo</th>
                <th className="py-3 px-2.5">Valor Estimado</th>
                <th className="py-3 px-2.5">Prazo / Sessão</th>
                <th className="py-3 px-2.5">Site / Portal</th>
                <th className="py-3 px-2.5">Atestado 350 m²</th>
                <th className="py-3 px-3 text-right no-print">Ações & Anexos</th>
              </tr>
            </thead>
            <tbody className={`divide-y text-xs ${
              isDark ? "divide-white/5" : "divide-slate-300"
            }`}>
              {oportunidadesFiltradas.map((item) => (
                <tr
                  key={item.id}
                  className={`transition-colors group ${
                    isDark ? "hover:bg-yellow-400/[0.03]" : "hover:bg-amber-50/40"
                  }`}
                >
                  {/* Código OP */}
                  <td className="py-3 px-3 align-top whitespace-nowrap">
                    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-black tracking-wide bg-blue-600 text-white shadow-sm">
                      {item.num || item.id}
                    </span>
                  </td>

                  {/* Órgão */}
                  <td className="py-3 px-3 align-top">
                    <div className="flex flex-col">
                      <span className={`font-black transition-colors ${
                        isDark ? "text-white group-hover:text-yellow-400" : "text-slate-950 group-hover:text-blue-700"
                      }`}>
                        {item.orgaoCurto}
                      </span>
                      <span className={`text-[11px] line-clamp-2 mt-0.5 max-w-xs leading-snug font-medium ${
                        isDark ? "text-slate-400" : "text-slate-700"
                      }`}>
                        {item.objeto}
                      </span>
                    </div>
                  </td>

                  {/* Cidade / Estado */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <span className={`font-black ${
                        isDark ? "text-slate-200" : "text-slate-950"
                      }`}>
                        {item.cidade}
                      </span>
                      <div className="flex items-center gap-1.5 mt-0.5">
                        <span className={`text-[10px] font-black uppercase ${
                          isDark ? "text-slate-400" : "text-slate-700"
                        }`}>
                          {item.estado}
                        </span>
                        <span className={`text-[9px] px-1.5 py-0.2 rounded font-black border ${
                          isDark ? "bg-slate-800 text-yellow-300 border-white/5" : "bg-slate-100 text-slate-800 border-slate-300"
                        }`}>
                          {item.regiao}
                        </span>
                      </div>
                    </div>
                  </td>

                  {/* Distância e Logística */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <div className={`flex items-center gap-1.5 font-black ${
                        isDark ? "text-white" : "text-slate-950"
                      }`}>
                        <Truck size={13} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                        <span>{item.distanciaKm} km</span>
                        <span className={`text-[10px] font-bold ${
                          isDark ? "text-slate-400" : "text-slate-600"
                        }`}>
                          ({item.tempoEstimado.split(" ")[0]})
                        </span>
                      </div>
                      <span className={`text-[11px] mt-0.5 font-medium ${
                        isDark ? "text-slate-400" : "text-slate-700"
                      }`}>
                        Frete: <strong className={isDark ? "text-emerald-400" : "text-emerald-800 font-black"}>{formatarMoeda(item.custoLogisticoEstimado)}</strong>
                      </span>
                    </div>
                  </td>

                  {/* Edital / Processo (ALTO CONTRASTE) */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <span className={`font-black ${
                        isDark 
                          ? "text-yellow-400" 
                          : "text-blue-900 bg-blue-50/90 px-1.5 py-0.5 rounded border border-blue-200 w-fit"
                      }`}>
                        {item.edital}
                      </span>
                      <span className={`text-[11px] font-semibold mt-0.5 ${
                        isDark ? "text-slate-400" : "text-slate-700"
                      }`}>
                        {item.processo}
                      </span>
                    </div>
                  </td>

                  {/* Valor Estimado */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <span className={`font-black text-sm ${
                        isDark ? "text-white" : "text-slate-950"
                      }`}>
                        {formatarMoeda(item.valorEstimado)}
                      </span>
                      <span className={`text-[10px] font-black ${
                        isDark ? "text-emerald-400" : "text-emerald-800"
                      }`}>
                        Médio: {formatarMoeda(item.cenariosLucro.medio.valor)}
                      </span>
                    </div>
                  </td>

                  {/* Prazo */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <div className={`flex items-center gap-1 font-black ${
                        isDark ? "text-slate-200" : "text-slate-950"
                      }`}>
                        <Calendar size={12} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                        <span>{item.prazoSessao}</span>
                      </div>
                      <span className={`inline-block mt-1 text-[9px] font-black uppercase px-2 py-0.5 rounded border w-fit ${
                        isDark 
                          ? "text-emerald-400 bg-emerald-500/10 border-emerald-500/20" 
                          : "text-emerald-900 bg-emerald-100 border-emerald-300"
                      }`}>
                        Edital Aberto
                      </span>
                    </div>
                  </td>

                  {/* SITE */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <span className={`inline-flex items-center gap-1 text-[10px] font-black uppercase px-2 py-0.5 rounded border ${
                      isDark ? "bg-slate-800 text-slate-300 border-white/5" : "bg-slate-100 text-slate-900 border-slate-300 font-black"
                    }`}>
                      {item.site}
                    </span>
                    {item.uasg && (
                      <span className={`block text-[10px] font-semibold mt-0.5 ${
                        isDark ? "text-slate-400" : "text-slate-600"
                      }`}>
                        {item.uasg}
                      </span>
                    )}
                  </td>

                  {/* Auditoria Técnica do Atestado */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    {item.status_aptidao === "APTO" ? (
                      <div>
                        <div className={`flex items-center gap-1 font-black ${
                          isDark ? "text-emerald-400" : "text-emerald-800"
                        }`}>
                          <CheckCircle2 size={14} />
                          <span className="text-xs font-black">100% APTO</span>
                        </div>
                        <span className={`text-[10px] font-bold block mt-0.5 max-w-[130px] truncate ${
                          isDark ? "text-emerald-300" : "text-emerald-700"
                        }`} title={item.atestadoMetragemMinima}>
                          {item.atestadoMetragemMinima}
                        </span>
                      </div>
                    ) : (
                      <div>
                        <div className={`flex items-center gap-1 font-black ${
                          isDark ? "text-red-400" : "text-red-700"
                        }`}>
                          <X size={14} />
                          <span className="text-xs font-black">INAPTO</span>
                        </div>
                        <span className={`text-[10px] font-semibold block mt-0.5 max-w-[130px] truncate ${
                          isDark ? "text-red-400" : "text-red-600"
                        }`} title={item.motivo_aptidao}>
                          {item.atestadoMetragemMinima}
                        </span>
                      </div>
                    )}
                  </td>

                  {/* Ações */}
                  <td className="py-3 px-3 align-top text-right whitespace-nowrap no-print">
                    <button
                      onClick={() => setOportunidadeModal(item)}
                      className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-black text-xs transition-all shadow-md shadow-yellow-400/20 active:scale-95 ml-auto"
                    >
                      <Layers size={13} />
                      <span>Ver Anexos ({item.documentos.length})</span>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Cards de Inteligência Logística & Margens de Lucro */}
      <div className="space-y-4 no-print">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <TrendingUp size={20} className={isDark ? "text-yellow-400" : "text-amber-700"} />
            <h3 className={`text-lg font-black ${
              isDark ? "text-white" : "text-slate-950"
            }`}>
              Análise Detalhada dos 3 Cenários de Lucro e Logística
            </h3>
          </div>
          <span className={`text-xs font-medium ${
            isDark ? "text-slate-400" : "text-slate-700"
          }`}>
            Despesas de viagem, frete e combustível deduzidos em cada certame
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {oportunidadesFiltradas.slice(0, 9).map((item) => (
            <div
              key={`card-${item.id}`}
              className={`border rounded-2xl p-5 hover:border-yellow-400/40 transition-all flex flex-col justify-between shadow-lg group ${
                isDark ? "bg-slate-900/90 border-white/10" : "bg-white border-slate-300"
              }`}
            >
              <div>
                {/* Header */}
                <div className="flex items-start justify-between gap-2 mb-3">
                  <div>
                    <span className={`text-[10px] font-black uppercase px-2 py-0.5 rounded border ${
                      isDark ? "text-yellow-400 bg-yellow-400/10 border-yellow-400/20" : "text-amber-900 bg-amber-100 border-amber-300"
                    }`}>
                      {item.regiao} • {item.distanciaKm} km da sede
                    </span>
                    <h4 className={`font-black text-base mt-1.5 leading-snug group-hover:text-amber-600 transition-colors ${
                      isDark ? "text-white group-hover:text-yellow-400" : "text-slate-950"
                    }`}>
                      {item.orgaoCurto}
                    </h4>
                  </div>
                  <span className={`text-xs font-black px-2 py-1 rounded border ${
                    isDark ? "text-slate-300 bg-slate-800 border-white/5" : "text-slate-900 bg-slate-100 border-slate-300"
                  }`}>
                    {item.site}
                  </span>
                </div>

                <p className={`text-xs line-clamp-2 mb-4 leading-relaxed font-medium ${
                  isDark ? "text-slate-400" : "text-slate-700"
                }`}>
                  {item.objeto}
                </p>

                {/* Logística Quick View */}
                <div className={`rounded-xl p-3 border mb-4 text-xs space-y-1.5 ${
                  isDark ? "bg-slate-950/60 border-white/5" : "bg-slate-50 border-slate-300"
                }`}>
                  <div className="flex items-center justify-between">
                    <span className={`flex items-center gap-1.5 font-bold ${
                      isDark ? "text-slate-400" : "text-slate-700"
                    }`}>
                      <Truck size={14} className={isDark ? "text-yellow-400" : "text-amber-700"} /> Rota:
                    </span>
                    <span className={`font-black text-right ${
                      isDark ? "text-slate-200" : "text-slate-950"
                    }`}>{item.tempoEstimado}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className={`flex items-center gap-1.5 font-bold ${
                      isDark ? "text-slate-400" : "text-slate-700"
                    }`}>
                      <Fuel size={14} className={isDark ? "text-yellow-400" : "text-amber-700"} /> Custo Transporte:
                    </span>
                    <span className={`font-black ${
                      isDark ? "text-emerald-400" : "text-emerald-800"
                    }`}>
                      {formatarMoeda(item.custoLogisticoEstimado)}
                    </span>
                  </div>
                </div>

                {/* 3 Cenários de Lucro */}
                <div className="space-y-2 mb-4">
                  <span className={`text-[11px] font-black uppercase tracking-wider block ${
                    isDark ? "text-slate-400" : "text-slate-800"
                  }`}>
                    Cenários de Retorno Líquido Base Forte:
                  </span>
                  <div className="grid grid-cols-3 gap-2">
                    <div className={`p-2.5 rounded-xl border text-center ${
                      isDark ? "bg-slate-950/80 border-white/5" : "bg-slate-50 border-slate-300"
                    }`}>
                      <span className={`text-[9px] uppercase font-black block ${
                        isDark ? "text-slate-400" : "text-slate-700"
                      }`}>
                        Mínimo ({item.cenariosLucro.minimo.margem.split(" ")[0]})
                      </span>
                      <span className={`text-xs font-black mt-1 block ${
                        isDark ? "text-slate-200" : "text-slate-950"
                      }`}>
                        {formatarMoeda(item.cenariosLucro.minimo.valor)}
                      </span>
                    </div>

                    <div className={`p-2.5 rounded-xl border text-center ${
                      isDark ? "bg-yellow-400/10 border-yellow-400/30" : "bg-amber-50 border-amber-300"
                    }`}>
                      <span className={`text-[9px] uppercase font-black block ${
                        isDark ? "text-yellow-400" : "text-amber-900"
                      }`}>
                        Médio ({item.cenariosLucro.medio.margem.split(" ")[0]})
                      </span>
                      <span className={`text-xs font-black mt-1 block ${
                        isDark ? "text-yellow-400" : "text-amber-900"
                      }`}>
                        {formatarMoeda(item.cenariosLucro.medio.valor)}
                      </span>
                    </div>

                    <div className={`p-2.5 rounded-xl border text-center ${
                      isDark ? "bg-emerald-500/10 border-emerald-500/30" : "bg-emerald-50 border-emerald-300"
                    }`}>
                      <span className={`text-[9px] uppercase font-black block ${
                        isDark ? "text-emerald-400" : "text-emerald-900"
                      }`}>
                        Máximo ({item.cenariosLucro.maximo.margem.split(" ")[0]})
                      </span>
                      <span className={`text-xs font-black mt-1 block ${
                        isDark ? "text-emerald-400" : "text-emerald-900"
                      }`}>
                        {formatarMoeda(item.cenariosLucro.maximo.valor)}
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Botões de Ação */}
              <div className={`pt-3 border-t flex items-center justify-between gap-2 ${
                isDark ? "border-white/5" : "border-slate-300"
              }`}>
                <button
                  onClick={() => setOportunidadeModal(item)}
                  className={`w-full flex items-center justify-center gap-2 py-2 px-3 rounded-xl text-xs font-black transition-all border ${
                    isDark
                      ? "bg-slate-800 hover:bg-slate-700 text-white border-white/10"
                      : "bg-slate-100 hover:bg-slate-200 text-slate-900 border-slate-300"
                  }`}
                >
                  <FileText size={14} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                  <span>Central de Documentos & Anexos</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Modal / Gaveta de Documentos Oficiais */}
      {oportunidadeModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-fadeIn no-print">
          <div className={`relative w-full max-w-4xl border rounded-3xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh] ${
            isDark ? "bg-slate-900 border-yellow-400/30" : "bg-white border-slate-300"
          }`}>
            {/* Modal Header */}
            <div className={`p-6 border-b flex items-start justify-between gap-4 ${
              isDark ? "bg-slate-950 border-white/10" : "bg-slate-50 border-slate-300"
            }`}>
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs font-black px-2.5 py-0.5 rounded bg-blue-600 text-white shadow-sm">
                    {oportunidadeModal.num || oportunidadeModal.id}
                  </span>
                  <span className={`text-[10px] uppercase font-black tracking-widest px-2.5 py-0.5 rounded border ${
                    isDark ? "text-yellow-400 bg-yellow-400/10 border-yellow-400/20" : "text-amber-900 bg-amber-100 border-amber-300"
                  }`}>
                    {oportunidadeModal.edital} • {oportunidadeModal.site}
                  </span>
                  <span className={`text-[10px] uppercase font-black px-2 py-0.5 rounded border ${
                    isDark ? "text-emerald-400 bg-emerald-500/10 border-emerald-500/20" : "text-emerald-900 bg-emerald-100 border-emerald-300"
                  }`}>
                    Sessão: {oportunidadeModal.prazoSessao}
                  </span>
                </div>
                <h2 className={`text-xl lg:text-2xl font-black ${
                  isDark ? "text-white" : "text-slate-950"
                }`}>
                  {oportunidadeModal.orgao}
                </h2>
                <p className={`text-xs mt-1 font-medium ${
                  isDark ? "text-slate-400" : "text-slate-700"
                }`}>
                  {oportunidadeModal.objeto}
                </p>
              </div>
              <button
                onClick={() => setOportunidadeModal(null)}
                className={`p-2 rounded-xl transition-colors ${
                  isDark ? "bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white" : "bg-slate-200 hover:bg-slate-300 text-slate-800"
                }`}
              >
                <X size={20} />
              </button>
            </div>

            {/* Modal Body */}
            <div className="p-6 overflow-y-auto space-y-6 flex-1">
              {/* Parecer de Auditoria Técnica Real */}
              {oportunidadeModal.motivo_aptidao && (
                <div className={`p-4 rounded-xl border flex items-start gap-3 ${
                  oportunidadeModal.status_aptidao === "APTO"
                    ? isDark ? "bg-emerald-950/40 border-emerald-500/40 text-emerald-200" : "bg-emerald-50 border-emerald-300 text-emerald-900"
                    : isDark ? "bg-red-950/40 border-red-500/40 text-red-200" : "bg-red-50 border-red-300 text-red-900"
                }`}>
                  {oportunidadeModal.status_aptidao === "APTO" ? (
                    <CheckCircle2 className="w-5 h-5 text-emerald-500 shrink-0 mt-0.5" />
                  ) : (
                    <X className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
                  )}
                  <div>
                    <h4 className="text-xs font-black uppercase tracking-wider">
                      {oportunidadeModal.status_aptidao === "APTO"
                        ? "PARECER TÉCNICO: 100% APTO PARA DISPUTA (CONFORME ATESTADO DELVA METAIS 350 M²)"
                        : "PARECER TÉCNICO: DESQUALIFICADO NA AUDITORIA (NÃO PARTICIPAR)"}
                    </h4>
                    <p className="text-xs mt-1 leading-relaxed font-medium">
                      {oportunidadeModal.motivo_aptidao}
                    </p>
                  </div>
                </div>
              )}
              {/* Resumo Logístico & Habilitação Técnica */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className={`p-4 rounded-2xl border space-y-2 ${
                  isDark ? "bg-slate-950/80 border-white/5" : "bg-slate-50 border-slate-300"
                }`}>
                  <h5 className={`text-xs font-black uppercase flex items-center gap-1.5 ${
                    isDark ? "text-yellow-400" : "text-amber-700"
                  }`}>
                    <Truck size={14} /> Análise Logística da Obra
                  </h5>
                  <div className={`text-xs space-y-1 font-medium ${
                    isDark ? "text-slate-300" : "text-slate-800"
                  }`}>
                    <p>
                      <strong>Origem:</strong> Sede Base Forte (Cidade Monções, SP)
                    </p>
                    <p>
                      <strong>Destino:</strong> {oportunidadeModal.cidade} / {oportunidadeModal.estado}
                    </p>
                    <p>
                      <strong>Distância:</strong> {oportunidadeModal.distanciaKm} km ({oportunidadeModal.tempoEstimado})
                    </p>
                    <p>
                      <strong>Custo Logístico Provisionado:</strong>{" "}
                      <span className={isDark ? "text-emerald-400 font-bold" : "text-emerald-800 font-black"}>
                        {formatarMoeda(oportunidadeModal.custoLogisticoEstimado)}
                      </span>
                    </p>
                  </div>
                </div>

                <div className={`p-4 rounded-2xl border space-y-2 ${
                  isDark ? "bg-slate-950/80 border-white/5" : "bg-slate-50 border-slate-300"
                }`}>
                  <h5 className={`text-xs font-black uppercase flex items-center gap-1.5 ${
                    isDark ? "text-emerald-400" : "text-emerald-800"
                  }`}>
                    <ShieldCheck size={14} /> Habilitação Base Forte
                  </h5>
                  <div className={`text-xs space-y-1 font-medium ${
                    isDark ? "text-slate-300" : "text-slate-800"
                  }`}>
                    <p>
                      <strong>Atestado Técnico:</strong> {oportunidadeModal.atestadoStatus}
                    </p>
                    <p>
                      <strong>Demanda da Obra:</strong> {oportunidadeModal.atestadoMetragemMinima}
                    </p>
                    <p>
                      <strong>Capital Exigido:</strong> {formatarMoeda(oportunidadeModal.capitalSocialExigido)} (Temos R$ 500k)
                    </p>
                    <p>
                      <strong>Enquadramento:</strong> {oportunidadeModal.enquadramentoMeEpp}
                    </p>
                  </div>
                </div>
              </div>

              {/* Lista de Documentos Oficiais Disponíveis */}
              <div>
                <h4 className={`text-sm font-black uppercase mb-3 flex items-center gap-2 ${
                  isDark ? "text-white" : "text-slate-950"
                }`}>
                  <FileSpreadsheet size={16} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                  Arquivos Oficiais da Licitação & Dossiês Executivos
                </h4>

                <div className="space-y-2">
                  {oportunidadeModal.documentos.map((doc, idx) => (
                    <div
                      key={`doc-${idx}`}
                      className={`p-3.5 rounded-xl border flex items-center justify-between gap-3 transition-colors group ${
                        isDark
                          ? "bg-slate-950/60 border-white/5 hover:border-yellow-400/30"
                          : "bg-slate-50 border-slate-300 hover:border-blue-400"
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <span
                          className={`p-2 rounded-lg text-xs font-black uppercase ${
                            doc.tipo === "Edital"
                              ? "bg-blue-500/10 text-blue-500 border border-blue-500/20"
                              : doc.tipo === "ETP"
                              ? "bg-purple-500/10 text-purple-500 border border-purple-500/20"
                              : doc.tipo === "TR"
                              ? "bg-amber-500/10 text-amber-500 border border-amber-500/20"
                              : doc.tipo === "Memorial"
                              ? "bg-rose-500/10 text-rose-500 border border-rose-500/20"
                              : doc.tipo === "Planilha"
                              ? "bg-emerald-500/10 text-emerald-500 border border-emerald-500/20"
                              : doc.tipo === "Dossie"
                              ? "bg-yellow-400/10 text-yellow-500 border border-yellow-400/20"
                              : "bg-slate-200 text-slate-800 font-bold"
                          }`}
                        >
                          {doc.tipo}
                        </span>
                        <div>
                          <p className={`font-black text-xs transition-colors ${
                            isDark ? "text-white group-hover:text-yellow-400" : "text-slate-950 group-hover:text-blue-700"
                          }`}>
                            {doc.nome}
                          </p>
                          <p className={`text-[11px] font-mono mt-0.5 ${
                            isDark ? "text-slate-500" : "text-slate-600"
                          }`}>
                            {doc.arquivo}
                          </p>
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        <a
                          href={getDocUrl(oportunidadeModal.pasta, doc.arquivo)}
                          target="_blank"
                          rel="noreferrer"
                          className="flex items-center gap-1.5 px-3 py-1.5 bg-yellow-400 hover:bg-yellow-300 text-slate-950 text-xs font-black rounded-lg transition-colors shadow-sm"
                        >
                          <ExternalLink size={13} />
                          <span>Abrir</span>
                        </a>
                        <a
                          href={getDocUrl(oportunidadeModal.pasta, doc.arquivo)}
                          download={doc.arquivo}
                          className={`p-1.5 rounded-lg transition-colors border ${
                            isDark
                              ? "bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border-white/5"
                              : "bg-slate-200 hover:bg-slate-300 text-slate-800 border-slate-300"
                          }`}
                          title="Download"
                        >
                          <Download size={14} />
                        </a>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Modal Footer */}
            <div className={`p-4 border-t flex items-center justify-between text-xs font-medium ${
              isDark ? "bg-slate-950 border-white/10 text-slate-400" : "bg-slate-50 border-slate-300 text-slate-700"
            }`}>
              <span className="flex items-center gap-1.5">
                <Info size={14} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                Pasta oficial: <code className="font-mono text-[10px]">C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\...</code>
              </span>
              <button
                onClick={() => setOportunidadeModal(null)}
                className={`px-4 py-2 font-black rounded-xl transition-colors ${
                  isDark ? "bg-slate-800 hover:bg-slate-700 text-white" : "bg-slate-200 hover:bg-slate-300 text-slate-900"
                }`}
              >
                Fechar
              </button>
            </div>
          </div>
        </div>
      )}
        </>
      )}
    </div>
  );
}
