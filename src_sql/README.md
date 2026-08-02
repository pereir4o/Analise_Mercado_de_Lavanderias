# Pipeline SQL: Extraindo dados de 30GB no meu PC localmente

Esta pasta guarda os scripts SQL que escrevi para ler, limpar e filtrar a base pública do Cadastro Nacional da Pessoa Jurídica (CNPJ) da Receita Federal, isolando apenas as lavanderias self-service do Brasil.

Como estou aprendendo SQL e Big Data, quis me desafiar com um volume de dados real em vez de pegar tabelas prontas da internet.
Só não imaginava que lidar com mais de **69 milhões de registros** na minha própria máquina daria tanto trabalho! hehe
Esse é um projeto que estava tocando em jan/2026 e retomei a pouco para testar hipoteses.

## Por que os arquivos originais da Receita não estão nesta pasta?

Os dados brutos de estabelecimentos da Receita Federal vêm divididos em 10 arquivos `.txt/.csv` que, somados, pesam **mais de 30 GB**(!) 

Como o GitHub tem limites de tamanho de arquivo (e não faria sentido subir 30 GB de dados brutos só para extrair uma tabela final pequena), deixei aqui apenas o código que construiu o dataset. 

O arquivo limpo e final gerado por este código (`lavanderias_self.csv`) tem cerca de 1.000 linhas e já está disponível na pasta `../data/` na raiz do projeto.

---

## O que cada script faz e os desafios que resolvi

### `01_importacao_bruta.sql`
Este script cria o banco `estudo_lavanderias`, monta a tabela `estabelecimentos` com as 30 colunas oficiais da Receita e puxa os 10 arquivos pesados para dentro do MySQL.

* **O desafio:** Inserir 69 milhões de linhas com `INSERT INTO` levaria dias.
* **Como resolvi:** Descobri e usei o comando `LOAD DATA INFILE`, que faz o MySQL ler o arquivo direto do meu SSD para dentro da tabela de forma muito mais rápida (mas confesso que ainda assim demorou um pouco, quase 5h).
* **Truque da formatação (`sql_mode = ''`):** Como bases públicas têm muitas linhas com caracteres quebrados ou formatação inconsistente, o MySQL cancelava a importação no meio. Desliguei o modo estrito de erros na sessão antes de rodar a carga. Assim, erros de formatação viraram "avisos" e a importação terminava com sucesso.

### `02_ETL_e_mineracao.sql`
Com os 30 GB no banco, eu precisava filtrar quem tinha o CNAE `9601701` (Lavanderias) e exportar. Foi aí que travei no **Erro 1206 (The total number of locks exceeds the lock table size)**.

Minha máquina não tinha memória RAM para rodar um `SELECT` ou `INSERT` filtrando 69 milhões de linhas de uma vez só (tenho 8GB de RAM).

* **Como contornei a memória (`READ UNCOMMITTED`):** 
  Usei o comando `SET SESSION TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;` para dizer ao MySQL para fazer uma "leitura suja", gastando menos memória sem tentar travar (*lock*) a tabela inteira enquanto lia os dados.
* **Divisão em 10 lotes (`LIKE '0%'`):** 
  Em vez de puxar tudo de uma vez, dividi a consulta pelo primeiro dígito do CNPJ (rodando de `0%` até `9%`). Além de não estourar a memória, se o lote `4%` desse erro, eu não perdia o processamento dos anteriores!
* **Text Mining nos Nomes Fantasia:** 
  O CNAE de lavanderias mistura lavanderias de bairro, industriais e hospitalares. Para pegar só as de **autoatendimento (self-service)**, usei comandos `LIKE` e `NOT LIKE` buscando termos como *EXPRESS*, *60 MIN*, *SELF*, *LAVO* e excluindo *ATELIE*, *TINTURARIA*, *MECANICA*, etc.
* **Limpeza do HD:** 
  No final do script, rodo um `DROP TABLE estabelecimentos;` para apagar a tabela bruta de 30 GB e devolver o espaço do meu PC.

---

## Como testar no seu MySQL

Se você quiser rodar essa extração do zero na sua máquina:
1. Baixe os 10 arquivos de "Estabelecimentos" no [Portal de Dados Abertos da Receita Federal](https://dados.gov.br).
2. Salve em uma pasta onde o seu MySQL tenha permissão de leitura (verifique rodando `SHOW VARIABLES LIKE "secure_file_priv";` no Workbench).
3. Abra o script `01_importacao_bruta.sql` e mude os caminhos (`C:\\ProgramData\\SQLServer...`) apontando para onde você salvou os arquivos.
4. Rode o script `01` (vai demorar um bom tempo!) e depois rode o `02` para extrair e limpar a base.