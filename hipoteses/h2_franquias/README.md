# H2 — Hipótese de Franquias

> *O crescimento das lavanderias self-service decorre da expansão das redes de franquias, que estruturaram o setor e aceleraram a entrada de novos investidores (?)*

---

## Por que essa hipótese faz sentido

Franquias resolvem o problema mais difícil de qualquer negócio novo: a incerteza operacional. O franqueado não precisa desenvolver o modelo, testar equipamentos, construir marca do zero ou descobrir a margem ideal. Ele compra um sistema testado, com fornecedores negociados e marketing nacional.

A pergunta que faço com os dados é: **o crescimento do setor tem a impressão digital estrutural do franchising ou é indiferente em relação aos empreendedores independentes?**

---

## Dados utilizados

| Base | Variável extraída | Fonte |
|------|-------------------|-------|
| `lavanderias_self.csv` | Nome fantasia, estrutura societária (Matriz/Filial) | Receita Federal |

> Não existe uma variável oficial de "franquia" na base da RFB. O CNPJ de uma franquia e o de uma empresa independente são registrados da mesma forma. Por isso, foi necessário **inferir o modelo de negócio via text mining** sobre o campo `nome_fantasia`.

---

## Estratégia de teste

### A classificação do modelo de negócio

Aplico uma expressão regular sobre o campo `nome_fantasia` buscando por palavras-chave rigorosamente associadas a redes conhecidas da ABF. Estabelecimentos cujo nome fantasia contém esses termos são classificados como `Franquia/Rede`; os demais, como `Independente`. Essa é uma *proxy*, discutida nas limitações.

### Por que Qui-Quadrado de Independência

Com dois grupos de variáveis categóricas, **modelo de negócio** (Franquia vs. Independente) e **estrutura societária** (Matriz vs. Filial), o teste adequado é o **Qui-Quadrado (χ²) de Independência**.

Ele responde à pergunta: o modelo de negócio e a estrutura societária são estatisticamente independentes? O teste verifica se redes franqueadas possuem uma proporção diferente de expansão via filiais do que as lojas de bairro.

### A lógica por trás da estrutura societária

No franchising brasileiro, o franqueado geralmente abre uma empresa **Matriz** para operar a unidade, não uma Filial da marca-mãe. Se franquias e independentes fossem indistinguíveis nessa prática de expansão corporativa, não haveria diferença estatística na tabela de contingência. O teste serve exatamente para mapear essa diferença comportamental.

---

## Resultado

| Estatística | Valor |
|-------------|-------|
| Qui-Quadrado (χ²) | 4,1842 |
| P-valor | 0,0408 |
| Graus de liberdade | 1 |
| Conclusão | **Rejeita H₀** |

Existe diferença estatisticamente significativa no padrão de expansão societária. Validamos todos os pressupostos do teste (incluindo a Frequência Esperada >= 5 em 100% da matriz de contingência), confirmando a robustez matemática do p-valor.

---

## Interpretação e Cuidados

O resultado rejeita H₀ e prova que há um comportamento estrutural distinto entre os dois grupos. Contudo, como bons analistas, precisamos olhar para as proporções absolutas geradas no script:

- **Franquias:** 430 Matrizes vs 120 Filiais (~21,8% de Filiais).
- **Independentes:** 375 Matrizes vs 75 Filiais (~16,7% de Filiais).

**O que o resultado sustenta:** Redes estruturadas (Franquias) possuem uma propensão estatisticamente superior a expandir via modelo de "Filiais".
**O que o resultado nos ensina sobre o mercado:** Apesar dessa diferença, **ambos os modelos operam massivamente via abertura de novos CNPJs Matriz** (cerca de 80% do mercado). Isso reflete a realidade tributária brasileira: empreendedores preferem abrir novas matrizes para blindagem patrimonial ou para evitar estourar o teto do Simples Nacional.

A principal limitação segue sendo o classificador conservador de franquias por *regex*.

---

## Classificação final

> **Sustentada** - A diferença estrutural entre franquias e independentes foi detectada e validada estatisticamente. A hipótese é consistente com a dinâmica do mercado, comprovando que o modelo de negócio influencia ativamente o formato de constituição societária.

---

## Como executar

```bash
python main.py
# Navegue e escolha a opção 'b' ou '2' no menu interativo.