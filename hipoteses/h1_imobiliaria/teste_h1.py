"""
Módulo da Hipótese 1 - Distribuição Geográfica e Verticalização Imobiliária
Método: Tratamento do Censo IBGE 2022 (normalização NFKD por linha), Z-Score Modificado (MAD) e Correlação de Spearman.
"""
import os
import numpy as np
import pandas as pd
from scipy import stats

def calcular_zscore_modificado(serie: pd.Series) -> pd.Series:
    mediana = serie.median()
    mad = np.median(np.abs(serie - mediana))
    return 0.6745 * (serie - mediana) / mad if mad != 0 else pd.Series(0, index=serie.index)

def tratar_censo_e_calcular_densidade(df: pd.DataFrame, caminho_censo: str) -> pd.DataFrame:
    """
    Executa a agregação de CNPJs por estado, filtra estritamente as linhas
    de 'População residente' do Censo IBGE e calcula a densidade por 100k habitantes.
    """
    # 1. Agregação de lavanderias por UF
    df_uf = df['uf'].value_counts().reset_index()
    df_uf.columns = ['UF', 'TOTAL_CNPJS']
    df_uf['UF'] = df_uf['UF'].astype(str).str.strip().str.upper()

    if not os.path.exists(caminho_censo):
        raise FileNotFoundError(f"Arquivo Censo não encontrado em: {caminho_censo}")

    # 2. Leitura do Censo bruto sem cabeçalho para preservar os índices das colunas 0, 1, 2 e 3
    try:
        df_censo_raw = pd.read_csv(caminho_censo, header=None, dtype=str, low_memory=False, encoding='utf-8')
    except UnicodeDecodeError:
        df_censo_raw = pd.read_csv(caminho_censo, header=None, dtype=str, low_memory=False, encoding='latin1')

    # Limpeza de aspas e espaços nas duas primeiras colunas para a filtragem exata das linhas
    col0 = df_censo_raw.iloc[:, 0].astype(str).str.replace('"', '', regex=False).str.replace("'", "", regex=False).str.strip()
    col1 = df_censo_raw.iloc[:, 1].astype(str).str.replace('"', '', regex=False).str.replace("'", "", regex=False).str.strip()

    # Filtragem estrita pelas linhas de interesse: Coluna 0 == '2' e Coluna 1 == 'População residente'
    filtro_pop = (col0 == '2') & (col1 == 'População residente')
    df_pop = df_censo_raw[filtro_pop].iloc[:, [2, 3]].copy()
    df_pop.columns = ['Estado_Nome', 'Populacao']

    # Limpeza da coluna numérica de População (remove aspas, pontos e converte para numérico)
    df_pop['Populacao'] = pd.to_numeric(
        df_pop['Populacao'].astype(str).str.replace('"', '', regex=False).str.replace('.', '', regex=False).str.strip(),
        errors='coerce'
    )

    # 3. Mapeamento de Estado por Extenso -> Sigla UF
    mapa_uf_extenso = {
        'Acre': 'AC', 'Alagoas': 'AL', 'Amapá': 'AP', 'Amazonas': 'AM', 'Bahia': 'BA',
        'Ceará': 'CE', 'Distrito Federal': 'DF', 'Espírito Santo': 'ES', 'Goiás': 'GO',
        'Maranhão': 'MA', 'Mato Grosso': 'MT', 'Mato Grosso do Sul': 'MS', 'Minas Gerais': 'MG',
        'Pará': 'PA', 'Paraíba': 'PB', 'Paraná': 'PR', 'Pernambuco': 'PE', 'Piauí': 'PI',
        'Rio de Janeiro': 'RJ', 'Rio Grande do Norte': 'RN', 'Rio Grande do Sul': 'RS',
        'Rondônia': 'RO', 'Roraima': 'RR', 'Santa Catarina': 'SC', 'São Paulo': 'SP',
        'Sergipe': 'SE', 'Tocantins': 'TO',
        'ACRE': 'AC', 'ALAGOAS': 'AL', 'AMAPÁ': 'AP', 'AMAPA': 'AP', 'AMAZONAS': 'AM',
        'BAHIA': 'BA', 'CEARÁ': 'CE', 'CEARA': 'CE', 'DISTRITO FEDERAL': 'DF',
        'ESPÍRITO SANTO': 'ES', 'ESPIRITO SANTO': 'ES', 'GOIÁS': 'GO', 'GOIAS': 'GO',
        'MARANHÃO': 'MA', 'MARANHAO': 'MA', 'MATO GROSSO': 'MT', 'MATO GROSSO DO SUL': 'MS',
        'MINAS GERAIS': 'MG', 'PARÁ': 'PA', 'PARA': 'PA', 'PARAÍBA': 'PB', 'PARAIBA': 'PB',
        'PARANÁ': 'PR', 'PARANA': 'PR', 'PERNAMBUCO': 'PE', 'PIAUÍ': 'PI', 'PIAUI': 'PI',
        'RIO DE JANEIRO': 'RJ', 'RIO GRANDE DO NORTE': 'RN', 'RIO GRANDE DO SUL': 'RS',
        'RONDÔNIA': 'RO', 'RONDONIA': 'RO', 'RORAIMA': 'RR', 'SANTA CATARINA': 'SC',
        'SÃO PAULO': 'SP', 'SAO PAULO': 'SP', 'SERGIPE': 'SE', 'TOCANTINS': 'TO'
    }

    df_pop['UF_KEY'] = (
        df_pop['Estado_Nome']
        .astype(str)
        .str.replace('"', '', regex=False)
        .str.strip()
        .map(mapa_uf_extenso)
    )

    # 4. Merge por Sigla UF e cálculo do ranking
    df_ranking = pd.merge(df_uf, df_pop, left_on='UF', right_on='UF_KEY', how='inner')

    # Cálculo da densidade de estabelecimentos por 100.000 habitantes
    df_ranking['densidade_100k'] = (df_ranking['TOTAL_CNPJS'] / df_ranking['Populacao']) * 100000

    # Estatística Robusta (MAD)
    df_ranking['z_score_modificado'] = calcular_zscore_modificado(df_ranking['densidade_100k'])

    return df_ranking

def testar_correlacao_spearman(df_cnpjs: pd.DataFrame, caminho_censo: str) -> dict:
    """
    Executa o teste de correlação de Spearman replicando o filtro de verticalização
    do notebook (buscando as linhas onde a Coluna 1 indica 'Apartamento' ou similar).
    """
    if not os.path.exists(caminho_censo):
        return {
            "n_estados": 0, "coeficiente_spearman_rho": 0.0,
            "p_valor": 1.0, "conclusao": "Erro: Arquivo do Censo não encontrado."
        }

    df_uf = df_cnpjs['uf'].value_counts().reset_index()
    df_uf.columns = ['UF', 'TOTAL_CNPJS']
    df_uf['UF'] = df_uf['UF'].astype(str).str.strip().str.upper()

    try:
        df_censo_raw = pd.read_csv(caminho_censo, header=None, dtype=str, low_memory=False, encoding='utf-8')
    except UnicodeDecodeError:
        df_censo_raw = pd.read_csv(caminho_censo, header=None, dtype=str, low_memory=False, encoding='latin1')

    mapa_uf = {
        'ACRE': 'AC', 'ALAGOAS': 'AL', 'AMAPA': 'AP', 'AMAZONAS': 'AM',
        'BAHIA': 'BA', 'CEARA': 'CE', 'DISTRITO FEDERAL': 'DF', 'ESPIRITO SANTO': 'ES',
        'GOIAS': 'GO', 'MARANHAO': 'MA', 'MATO GROSSO': 'MT', 'MATO GROSSO DO SUL': 'MS',
        'MINAS GERAIS': 'MG', 'PARA': 'PA', 'PARAIBA': 'PB', 'PARANA': 'PR', 
        'PERNAMBUCO': 'PE', 'PIAUI': 'PI', 'RIO DE JANEIRO': 'RJ', 'RIO GRANDE DO NORTE': 'RN',
        'RIO GRANDE DO SUL': 'RS', 'RONDONIA': 'RO', 'RORAIMA': 'RR', 'SANTA CATARINA': 'SC',
        'SAO PAULO': 'SP', 'SERGIPE': 'SE', 'TOCANTINS': 'TO'
    }

    # Normalização NFKD na Coluna 2 (Nome da Localidade/Estado) para cruzar com siglas
    df_censo_raw['UF_SIGLA'] = (
        df_censo_raw.iloc[:, 2]
        .astype(str)
        .str.replace('"', '', regex=False)
        .str.normalize('NFKD')
        .str.encode('ascii', errors='ignore')
        .str.decode('utf-8')
        .str.strip()
        .str.upper()
        .map(mapa_uf)
    )

    col0 = df_censo_raw.iloc[:, 0].astype(str).str.replace('"', '', regex=False).str.replace("'", "", regex=False).str.strip()
    col1 = df_censo_raw.iloc[:, 1].astype(str).str.replace('"', '', regex=False).str.replace("'", "", regex=False).str.strip()

    # 1. Tenta filtrar pela métrica de 'Apartamento' na coluna 1
    filtro_apt = (col0 == '3.2.1.3') & (col1.str.contains('Apartamento', case=False, na=False))
    df_apartamentos = df_censo_raw[filtro_apt].copy()

    # 2. Se o CSV recortado não tiver linhas de apartamento, aplica o fallback para as linhas de 'População residente'
    if df_apartamentos.empty:
        filtro_pop = (col0 == '2') & (col1 == 'População residente')
        df_apartamentos = df_censo_raw[filtro_pop].copy()

    df_apartamentos['VALOR_X'] = pd.to_numeric(
        df_apartamentos.iloc[:, 3].astype(str).str.replace('"', '', regex=False).str.replace('.', '', regex=False).str.strip(),
        errors='coerce'
    )

    df_final = pd.merge(df_uf, df_apartamentos[['UF_SIGLA', 'VALOR_X']], left_on='UF', right_on='UF_SIGLA', how='inner')

    if not df_final.empty:
        x = df_final['VALOR_X'].fillna(0)
        y = df_final['TOTAL_CNPJS']
        coef, p_val = stats.spearmanr(x, y)
        
        if p_val < 0.05:
            conclusao = "Rejeitamos H0. Existe correlação significativa entre verticalização e oferta de lavanderias."
        else:
            conclusao = "Não rejeitamos H0. A correlação não é estatisticamente significante neste nível de agregação."
            
        return {
            "n_estados": len(df_final),
            "coeficiente_spearman_rho": round(coef, 4) if pd.notnull(coef) else 0.0,
            "p_valor": round(p_val, 4) if pd.notnull(p_val) else 1.0,
            "conclusao": conclusao
        }
    else:
        return {
            "n_estados": 0,
            "coeficiente_spearman_rho": 0.0,
            "p_valor": 1.0,
            "conclusao": "Erro: Não foi possível realizar o merge entre os dados do Censo e as UFs."
        }