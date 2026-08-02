# Fontes de Dados e Decisões Metodológicas

Este documento reúne as referências das bases utilizadas, as escolhas metodológicas relevantes e as limitações que notei na análise. É o lugar certo para consultar antes de questionar um número ou uma escolha de método e também um convite para apontar melhorias. Fique à vontade!

---

## Bases de Dados

### 1. Receita Federal do Brasil — CNPJ Público

- **Órgão:** Ministério da Fazenda / Receita Federal do Brasil
- **Dataset:** Dados Abertos de CNPJ
- **URL original:** https://dados.rfb.gov.br/CNPJ/
- **Filtro aplicado:** CNAE Fiscal Principal `9601701` — *Lavanderias Self-Service*
- **Extração:** Via SQL sobre banco SQL Server local (ver [`src_sql/`](src_sql/))
- **Arquivo resultante:** `data/lavanderias_self.csv`
- **Situação atual da base original:** O arquivo bruto (>30 GB) foi movido ou removido do portal de dados abertos do governo após a extração (último acesso 19/01/2026). O CSV tratado disponibilizado neste repositório é o produto final da extração, garantindo a reprodutibilidade da análise.

### 2. Censo Demográfico 2022 — IBGE

- **Órgão:** Instituto Brasileiro de Geografia e Estatística
- **Dataset:** Resultados do Censo Demográfico 2022
- **URL:** https://cidades.ibge.gov.br/brasil/sp/pesquisa/10102/0?localidade1=33&localidade2=31
- **Variáveis utilizadas:** população total por UF, número de domicílios particulares por tipo (apartamento, casa, outros)
- **Arquivo:** `data/censo_2022_bruto.csv`
- **Data de acesso:** 24/07/2026

### 3. Meta da Taxa Selic — Banco Central do Brasil

- **Órgão:** Banco Central do Brasil
- **Dataset:** Série Histórica da Meta para a Taxa Selic
- **URL:** https://www3.bcb.gov.br/sgspub/consultarvalores/consultarValoresSeries.do?method=consultarValores
- **Variáveis utilizadas:** meta Selic mensal (%) por data de vigência
- **Arquivo:** `data/serie_selic_2018_a_2026.csv`
- **Data de acesso:** 24/07/2026

### 4. Transações PIX por Município — Banco Central do Brasil

- **Órgão:** Banco Central do Brasil
- **Dataset:** Estatísticas do PIX — Transações por Município
- **URL:** https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/aplicacao#!/recursos/TransacoesPixPorMunicipio#eyJmb3JtdWxhcmlvIjp7IiRmb3JtYXQiOiJ0ZXh0L2NzdiIsIiR0b3AiOjEwMDAwLCJEYXRhQmFzZSI6IjIwMTgiLCIkb3JkZXJieSI6IiJ9LCJwcm9wcmllZGFkZXMiOlswLDMsNCw4LDEwXSwicGVzcXVpc2FkbyI6dHJ1ZSwiYWN0aXZlVGFiIjoidGFibGUiLCJncmlkU3RhdGUiOnsDMAM6W3sDQgMiBDAEIiwDQwMsA0UDLANGAywDSANbeyJ0ZXJtIjoiIn1dfSx7A0IDIgQzBCIsA0EDfSx7A0IDIgQ0BCIsA0EDfSx7A0IDIgQ4BCIsA0EDfSx7A0IDIgQxMAQiLANBA31dLAMxAzp7fSwDMgM6W10sAzMDOnt9LAM0Azp7fSwDNQM6e319LCJwaXZvdE9wdGlvbnMiOnsDYQM6e30sA2IDOltdLANjAzo1MDAsA2QDOltdLANlAzpbXSwDZgM6W10sA2cDOiJrZXlfYV90b196IiwDaAM6ImtleV9hX3RvX3oiLANpAzp7fSwDagM6e30sA2sDOjg1LANsAzpmYWxzZSwDbQM6e30sA24DOnt9LANvAzoiQ29udGFnZW0iLANwAzoiVGFibGUifX0=

- **Variáveis utilizadas:** volume total de transações PIX (PF + PJ) agregado por ano em escala nacional
- **Arquivo:** `data/transacoes_pix_por_municipios.csv`
- **Data de acesso:** 24/07/2026

---

## Decisões Metodológicas

### Estoque Líquido vs. Aberturas Brutas (e a fuga da correlação espúria)

A principal métrica de crescimento e EDA utilizada é o **estoque líquido mensal** — o número de CNPJs que estavam efetivamente ativos em cada mês da série. Contudo, para os testes inferenciais de quebra estrutural no tempo (H3), foi estritamente necessário converter o estoque cumulativo em **fluxo líquido** (primeira diferença). O teste ADF (*Augmented Dickey-Fuller*) provou que o uso do estoque enviesaria qualquer regressão por inércia temporal. O uso do fluxo estacionário garantiu rigor econométrico contra correlações espúrias, que é uma falsa impressão de correlação, tipo aquele clássico gráfico da relação do consumo de margarina vs taxa de divórcio.

### Classificação de Franquias por Text Mining

Não existe uma variável oficial de "franquia" na base da RFB. A classificação foi inferida via expressão regular (*regex*) aplicada sobre o campo `nome_fantasia`, buscando palavras-chave de redes conhecidas do mercado. Esse método é uma **proxy** conservadora. Isso significa que ele subestima franquias com nomes locais ou mal preenchidos. Qualquer conclusão sobre a proporção absoluta (*market share*) de franquias deve ser lida com essa ressalva. Até existe uma Associação Brasileira de Franquias, mas não consegui encontrar dados públicos.

### O Triunfo do Sinal sobre a Granularidade (H1)

O teste da Hipótese Imobiliária (H1) foi realizado no nível estadual (N=27 Estados) pela disponibilidade agregada dos dados do Censo de 2022. Geralmente, essa granularidade é considerada arriscada pelo baixo poder estatístico amostral e pelo viés da Falácia Ecológica (onde a média de um estado dilui o adensamento real de sua capital). O rigor analítico, no entanto, provou que o vetor de verticalização é tão massivo que **superou essas limitações matemáticas**, entregando uma correlação de Spearman estatisticamente importante (ρ = 0.91, p < 0.001).

### Janela Temporal da Análise

A série temporal principal cobre **Janeiro/2018 a Dezembro/2025**. O ponto de partida em 2018 foi escolhido por representar o período anterior ao crescimento acelerado observado, oferecendo uma *baseline* limpa. Séries anteriores a 2015 apresentam volume de CNPJs muito baixo (setor nascente), o que introduziria ruído nas distribuições mensais.

### Variáveis de Confusão e Rigor Causal (H3)

A pandemia de COVID-19 (março/2020 – 2021) e o lançamento do PIX (novembro/2020) são eventos contemporâneos (quem não lembra daquele horror, né). Ao aplicar o modelo ITS (*Interrupted Time Series*) com erros padrão robustos (HAC) sobre o fluxo estacionário, os dados **refutaram a quebra estrutural de crescimento no pós-PIX**. A evidência estatística sólida é de que a aceleração já estava contratada pelo mercado organicamente. Se houvesse alguma aceleração detectada, a pandemia ainda atuaria como variável de confusão inseparável neste recorte e a brincadeira fica mais difícil.

### Defasagem de Baixas Cadastrais

O encerramento formal de um CNPJ na RFB pode ocorrer meses ou anos após o encerramento real da atividade comercial. Essa defasagem administrativa natural afeta a análise de mortalidade (EDA): as taxas de mortalidade de empresas fechadas em 2024-2025 tendem a estar subestimadas no recorte atual da base. Entendo essa como uma limitação.

---

## Limitações Conhecidas

| Limitação | Impacto | Seção afetada |
|-----------|---------|---------------|
| Classificador de franquias por *regex* | Subestima o volume absoluto do universo de franquias | H2 |
| Granularidade estadual no Censo | Exigiu sinal de demanda altíssimo para superar a Falácia Ecológica | H1 |
| Pandemia de COVID-19 (2020) | Variável de confusão contemporânea à criação do PIX | H3 |
| Defasagem de baixas cadastrais | Taxa de mortalidade recente (2024-25) subestimada | EDA / H3 |
| Variável "moradia solo" não testada | Elemento da H3 original permanece não validado | H3 |
| Base RFB original indisponível | Reprodutibilidade da *query* SQL requer posse do arquivo `.csv` bruto de 30GB | ETL |

---

*Documento atualizado em: Julho de 2026*  
*Felipe Pereira · [github.com/pereir4o](https://github.com/pereir4o)*