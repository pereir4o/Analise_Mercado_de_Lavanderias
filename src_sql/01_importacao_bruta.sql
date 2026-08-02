-- CREATE DATABASE estudo_lavanderias;
USE estudo_lavanderias;


CREATE TABLE estabelecimentos (
    cnpj_basico VARCHAR(8),
    cnpj_ordem VARCHAR(4),
    cnpj_dv VARCHAR(2),
    identificador_matriz_filial CHAR(1),
    nome_fantasia VARCHAR(255),
    situacao_cadastral CHAR(2),
    data_situacao_cadastral VARCHAR(8),
    motivo_situacao_cadastral VARCHAR(4),
    nome_cidade_exterior VARCHAR(255),
    pais VARCHAR(3),
    data_inicio_atividade VARCHAR(8),
    cnae_fiscal_principal VARCHAR(7),
    cnae_fiscal_secundaria TEXT,
    tipo_logradouro VARCHAR(20),
    logradouro VARCHAR(255),
    numero VARCHAR(20),
    complemento VARCHAR(255),
    bairro VARCHAR(255),
    cep VARCHAR(255),
    uf CHAR(255),
    municipio VARCHAR(255),
    ddd_1 VARCHAR(255),
    telefone_1 VARCHAR(255),
    ddd_2 VARCHAR(255),
    telefone_2 VARCHAR(255),
    ddd_fax VARCHAR(255),
    fax VARCHAR(255),
    correio_eletronico VARCHAR(255),
    situacao_especial VARCHAR(255),
    data_situacao_especial VARCHAR(255)
);

SHOW VARIABLES LIKE "secure_file_priv";

-- 1. Desliga os alertas de erro para colunas faltando (transforma erro em aviso)
SET @@GLOBAL.sql_mode = '';
SET @@SESSION.sql_mode = '';

-- arquivo 0 - ok
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y0.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

-- arquivo 1
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y1.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

-- arquivo 2
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y2.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

-- arquivo 3
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y3.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

-- arquivo 4
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y4.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

-- arquivo 5
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y5.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

-- arquivo 6
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y6.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

-- arquivo 7
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y7.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

-- arquivo 8
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y8.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

-- arquivo 9
load data infile 'C:\\ProgramData\\MySQL\\MySQL Server 8.0\\Uploads\\Todos_estabelecimentos\\K3241.K03200Y9.D60110.ESTABELE'
into table estabelecimentos
CHARACTER SET latin1
fields terminated by ';'
enclosed by '"'
lines terminated by '\n'
ignore 1 rows;

select count(*) as total_cnpjs_ativos from estabelecimentos;
-- são 69200255 de cnpj ao total



C:\ProgramData\MySQL\MySQL Server 8.0\Uploads\Todos_estabelecimentos

