# Análise de Mercado: O Boom das Lavanderias Self-Service no Brasil

> **Área:** Market Intelligence - Business Analytics - Data Analytics  
> **Autor:** Felipe Pereira - [@pereir4o](https://github.com/pereir4o)  

---

## 💡 O que é esse projeto

Nos últimos anos, ficou difícil andar por qualquer cidade brasileira sem cruzar com uma lavanderia de autoatendimento (*self-service*). Esse crescimento visível chamou minha atenção e virou uma pergunta de negócios: **o que exatamente está por trás desse boom?**

Este projeto investiga o crescimento acelerado desse mercado no Brasil usando dados públicos: Receita Federal, IBGE e Banco Central. A análise foi estruturada em torno de três hipóteses explicativas (demográfica, corporativa e tecnológica), cada uma testada com dados reais e rigor econométrico.

Esta análise faz parte da trilha de desenvolvimento que venho percorrendo nos campos de **Big Data e Análise de Dados**. Decidi investigar se essa sensação era um fato ou apenas impressão empírica, e este repositório documenta todo o meu processo de ETL, modelagem e teste de hipóteses.

---

## 🔍 As três hipóteses levantadas

| # | Hipótese | Ideia central | Resultado |
|---|----------|---------------|-----------|
| [H1](hipoteses/h1_imobiliaria/README.md) | **Imobiliária** | Apartamentos menores, sem área de serviço, impulsionam a demanda. | **Confirmada** - Correlação fortíssima (Spearman ρ=0.91) e estatisticamente significativa provou a influência da verticalização. |
| [H2](hipoteses/h2_franquias/README.md) | **Franquias** | A expansão das redes de franquias moldou e acelerou o setor. | **Sustentada** - Diferença estrutural confirmada no padrão de expansão societária via matriz/filial. |
| [H3](hipoteses/h3_cultural/README.md) | **Cultural / PIX** | A digitalização via PIX viabilizou o modelo autônomo e causou o boom. | **Refutada** - Testes de regressão (ITS) provaram que o mercado já estava em expansão acelerada antes do PIX. A tecnologia foi facilitadora, não causadora. |

---

## 📈 Principais achados

- **O mercado realmente cresceu de forma consistente** — O estoque líquido de lavanderias ativas apresentou CAGR agressivo (crescimento orgânico constante), provando que não era apenas uma impressão empírica; o número de lojas está de fato se multiplicando velozmente.
- **A verticalização imobiliária dita a demanda** — A correlação estadual entre habitantes vivendo em apartamentos e a quantidade de lojas por 100k/hab se mostrou fortíssima (Spearman ρ = 0,91). O sinal dos dados superou as limitações de granularidade (N=27), confirmando que a redução da metragem dos lares é o vetor-base do negócio.
- **O franchising estruturou o mercado** — Diferenças estatisticamente validadas via Qui-Quadrado apontam que o modelo de franquia foi o principal vetor de organização do setor, embora a expansão ainda ocorra massivamente via novos CNPJs Matriz, por razões tributárias e patrimoniais.
- **O PIX foi infraestrutura, não gatilho** — A aplicação de modelagem de Séries Temporais Interrompidas (ITS) com erros robustos (HAC) desconstruiu a intuição inicial de que o PIX causou o boom do mercado. O mercado já estava em franca expansão; o PIX apenas viabilizou reduções de custos (como totens de cartão), atuando como facilitador microeconômico de um crescimento que já estava contratado.

---

## 📂 Como o projeto está organizado

```text
lavanderias-self-service-br/
│
├── README.md                                   <- Você está aqui !!!
├── main.py                                     <- Master Pipeline (Interface CLI Interativa)
│
├── src_python/                                 <- Módulos Python reutilizáveis
│   ├── etl/
│   │   ├── carregamento.py                     <- Carregamento e validação dos CSVs
│   │   └── limpeza.py                          <- Pipeline de limpeza e engenharia de atributos
│   ├── analises/
│   │   ├── sobrevivencia.py                    <- Cálculo de estoque líquido e coortes
│   │   └── market_share.py                     <- Text mining e HHI de marcas
│   └── visualizacao/
│       └── plots.py                            <- Funções de visualização reutilizáveis
│
├── hipoteses/                                  <- Uma pasta por hipótese, com README próprio
│   ├── h1_imobiliaria/
│   │   ├── README.md                           <- Contexto, método, resultado e limitações da H1
│   │   └── teste_h1.py                         <- Teste estatístico da H1 (Spearman)
│   ├── h2_franquias/
│   │   ├── README.md                           <- Contexto, método, resultado e limitações da H2
│   │   └── teste_h2.py                         <- Teste estatístico da H2 (Qui-Quadrado)
│   └── h3_cultural/
│       ├── README.md                           <- Contexto, método, resultado e limitações da H3
│       └── teste_h3.py                         <- Testes da H3 (Mann-Whitney, ITS, ADF)
│
├── src_sql/
│   ├── 01_importacao_bruta.sql                 <- Query de extração da base da RFB
│   └── 02_ETL_e_mineracao.sql                  <- Query de filtragem da base da RFB
│
├── data/
│   ├── lavanderias_self.csv                    <- Base tratada (extraída via SQL da RFB)
│   ├── censo_2022_bruto.csv                    <- Dados do último censo (2022)
│   ├── cod_SIAFI_municipios.csv                <- Código dos municípios
│   ├── serie_selic_2018_a_2026.csv             <- Dados da série histórica da SELIC
│   └── transacoes_pix_por_municipios.csv       <- Relação das transações PIX
│
├── imagens/                                    <- Gráficos gerados e exportados
│   ├── 01_evolucao_estoque_liquido.png         
│   ├── 02_ciclo_vida_empresas_mortas.png       
│   ├── 03_sazonalidade_aberturas.png  
│   ├── 04_share_vocabulo_naming.png      
│   └── 05_top10_densidade_estados.png                    
│
├── fontes_e_metodologia.md                     <- Citações formais, decisões metodológicas, limitações !!!
│
├── LICENSE
│
├── .gitignore
│
└── requirements.txt
```

---

## 📊 Dados utilizados

| Base | Fonte | Período | Disponibilidade |
|------|--------|---------|-----------------|
| CNPJs CNAE 9601701 (Lavanderias Self-Service) | Base tratada - RFB | 2000–2026 | `data/lavanderias_self.csv` |
| Censo Demográfico 2022 | IBGE | 2022 | `data/censo_2022_bruto.csv` |
| Meta Selic diária | Banco Central do Brasil | 2018–2026 | `data/serie_selic_2018_a_2026.csv` |
| Transações PIX por município | Banco Central do Brasil | 2020–2024 | `data/transacoes_pix_por_municipios.csv` |

> ⚠️ **Nota sobre a base da RFB:** O arquivo bruto original da Receita Federal (>30 GB) foi movido do portal de dados abertos do governo. Essa volatilidade foi uma das motivações para documentar e publicar este estudo no GitHub. A base `lavanderias_self.csv` disponibilizada aqui é o resultado já tratado, extraído via SQL -> ver query em [`src_sql/02_ETL_e_mineracao.sql`](src_sql/02_ETL_e_mineracao.sql).

---

## 💻 Como reproduzir

Toda a arquitetura do projeto foi modularizada e centralizada em uma interface de terminal (*Command Line Interface*).

```bash
# 1. Clone o repositório
git clone https://github.com/pereir4o/Analise_Mercado_de_Lavanderias
cd Analise_Mercado_de_Lavanderias

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Execute a Pipeline (Menu interativo)
python main.py
```

---

## 🛠️ Stack técnica

`Python 3.11` - `pandas` - `numpy` - `matplotlib` - `scipy` - `statsmodels` - `SQL`

---

## ⚖️ Licença

MIT License. Os dados derivam de fontes públicas do governo brasileiro.

---

💬 **Dúvidas ou sugestões sobre o estudo?**  
Sinta-se à vontade para abrir uma [Issue](https://github.com/pereir4o/Analise_Mercado_de_Lavanderias/issues) neste repositório ou entrar em contato pelo e-mail: `felipe.pereira2@ufpe.br`.