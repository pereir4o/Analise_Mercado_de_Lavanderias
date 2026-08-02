-- criando a tabela de lavanderias

create table lavanderias like estabelecimentos;

-- 1. Limpa a tabela para garantir que não haja duplicatas de tentativas anteriores
TRUNCATE TABLE lavanderias; 

-- 2. Truque para diminuir o uso de memória : 
SET SESSION TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

-- 3. Agora rodamos os lotes por número inicial do CNPJ (0 a 9)
-- Se algum falhar, basta rodar novamente apenas o que falhou.

INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '0%';
INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '1%';
INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '2%';
INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '3%';
INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '4%';
INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '5%';
INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '6%';
INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '7%';
INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '8%';
INSERT INTO lavanderias SELECT * FROM estabelecimentos WHERE cnae_fiscal_principal = '9601701' AND cnpj_basico LIKE '9%';

select count(*) as cnpj_basico from lavanderias;
select * from lavanderias;

drop table estabelecimentos;

CREATE TABLE lavanderias_self AS
SELECT *
FROM lavanderias
WHERE 
    -- 1. O Filtro Positivo (Garante que é Self-Service)
    (
    nome_fantasia LIKE '%SELF%' OR
    nome_fantasia LIKE '%AUTO%' OR 
    nome_fantasia LIKE '%EXPRESS%' OR
    nome_fantasia LIKE '%LAUNDRY%' OR 
    nome_fantasia LIKE '%LAVAGEM RAPIDA%' OR
    nome_fantasia LIKE '%MINUTOS%' OR
    nome_fantasia LIKE '%60 MIN%' OR
    nome_fantasia LIKE '%24 HORAS%' OR
    nome_fantasia LIKE '%24H%' OR
    nome_fantasia LIKE '%OMO%' OR 
    nome_fantasia LIKE '%LAUNDROMAT%' OR
    nome_fantasia LIKE '%LAVO%'
    )
    -- 2. O Filtro Negativo (Garante que não pegamos um "Atelie Express" por engano)
    AND nome_fantasia NOT LIKE '%ATELIE%'
    AND nome_fantasia NOT LIKE '%COSTURA%'
    AND nome_fantasia NOT LIKE '%TINTURARIA%'
    AND nome_fantasia NOT LIKE '%MECANICA%'; -- Para evitar "Auto Mecanica"
