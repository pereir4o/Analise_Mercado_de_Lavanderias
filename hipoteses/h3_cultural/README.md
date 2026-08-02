# H3 — Hipótese Cultural / PIX

> *O crescimento das lavanderias self-service está relacionado à popularização dos pagamentos digitais (especialmente o PIX, lançado em 2020), que viabilizou economicamente o modelo de operação 100% unstaffed (sem atendentes) (?)*

---

## Por que essa hipótese faz sentido

Uma lavanderia self-service funciona sem atendente humano. Para que esse modelo seja escalável, a operação exige um mecanismo de pagamento que dispense troco, máquinas de cartão onerosas e recolhimento de moedas. O PIX, implementado pelo Banco Central em novembro de 2020, aparentemente resolveu esse gargalo: é instantâneo, gratuito e exige apenas um QR Code.

A pergunta analítica é: **o lançamento do PIX acelerou estruturalmente o ritmo de abertura de novas lavanderias, mudando o ângulo de crescimento do setor?**

---

## Dados utilizados

| Base | Variável extraída | Fonte |
|------|-------------------|-------|
| `lavanderias_self.csv` | Fluxo líquido mensal de novos CNPJs ativos | Receita Federal |

---

## Estratégia de teste (O Rigor em Séries Temporais)

Testar o impacto de um evento no tempo é perigoso. Se aplicarmos testes estatísticos básicos no "Estoque Total" de empresas, o p-valor sempre será significativo, gerando **correlação espúria**, pois estoques crescem por inércia natural. Para evitar isso, a pipeline utiliza uma bateria restrita e metodologicamente blindada:

### Teste 1 — ADF (Dickey-Fuller): Remoção de Tendência
Converto o "Estoque Acumulado" em **"Fluxo Líquido Mensal"** (aberturas - fechamentos). O teste ADF garante que essa nova série é estacionária (sem inércia). Isso é o pressuposto obrigatório para comparar períodos históricos.

### Teste 2 — Mann-Whitney U: Salto na Mediana do Fluxo
Com a série estacionária, utilizo o teste não-paramétrico de Mann-Whitney U para responder: o ritmo médio de aberturas de lojas no mês deu um "salto" estatístico significativo após novembro de 2020?

### Teste 3 — ITS (Interrupted Time Series) com Erros HAC
Para verificar se o ângulo da curva inteira mudou, utilizo uma regressão linear múltipla (ITS). No entanto, testes de diagnóstico provaram que os resíduos têm autocorrelação extrema (Durbin-Watson = 0.09). Para corrigir essa falha e não gerar p-valores mentirosos, a regressão foi parametrizada com estimadores consistentes para heterocedasticidade e autocorrelação (HAC / Newey-West).

---

## Resultados

### 1. ADF — Estacionariedade
| P-valor | Conclusão |
|---------|-----------|
| 0,0020 | **Série estacionária.** A conversão de Estoque para Fluxo Mensal foi bem sucedida. Pressupostos estatísticos validados. |

### 2. Mann-Whitney U — Salto Imediato (Fluxo Mensal)
| Estatística | Valor |
|-------------|-------|
| P-valor | 0,9607 |
| Conclusão | **Falha em rejeitar H₀.** O ritmo mensal de aberturas antes e depois do PIX é estatisticamente o mesmo. |

### 3. ITS (HAC) — Mudança Estrutural na Trajetória
| Indicador | Valor |
|-----------|-------|
| Aceleração (β₃) | +0,32 lojas/mês |
| P-valor | 0,3885 |
| Conclusão | **Falha em rejeitar H₀.** Sem evidências robustas de que a inclinação histórica sofreu quebra no período. |

---

## Interpretação Metodológica: Uma "Falha" de Sucesso

Ter todos os testes falhando em rejeitar H₀ é a **maior vitória metodológica do modelo**. 

A intuição de negócios sugeria fortemente que o PIX causou o boom das lavanderias unstaffed. Contudo, ao aplicarmos rigor econométrico real, os dados provam o contrário: o mercado já estava em uma trajetória agressiva de franca expansão orgânica muito antes de novembro de 2020. 

A hipótese inicial propunha uma relação causal direta. A verdade matemática é mais sóbria: o PIX reduziu o atrito operacional (cortou custos de hardware adquirente), mas **não foi o motor causal da expansão**. O crescimento já estava contratado e em andamento, tracionado por vetores imobiliários (comprovados na H1) e mercadológicos.

---

## Classificação final

> **Refutada** - A introdução do PIX não causou quebra estrutural significativa na série temporal, nem alterou estatisticamente a mediana de fluxo de aberturas do setor. O PIX atuou como um facilitador de microeconomia operacional, mas a tese de que ele foi o catalisador temporal do crescimento explosivo no mercado não se sustenta à luz da econometria moderna.

---

## Como executar

```bash
python main.py
# Escolha a opção 'c' ou '3' no menu interativo.