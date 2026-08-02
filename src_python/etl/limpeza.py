"""
Módulo de Limpeza e Engenharia de Atributos (Feature Engineering)
"""
import warnings
import numpy as np
import pandas as pd

# Suprime warnings esperados do Pandas para expressões regulares com grupos
warnings.filterwarnings('ignore', category=UserWarning, module='pandas')

def higienizar_dataset(df: pd.DataFrame, data_referencia: str = '2026-07-01') -> pd.DataFrame:
    """
    Executa a pipeline de limpeza, tratamento de nulos, conversão de datas 
    e engenharia de features analíticas (Idade, Franquias via Text Mining).
    """
    df_limpo = df.copy()

    # 1. Padronização de Strings
    cols_strings = ['nome_fantasia', 'municipio', 'uf', 'bairro', 'logradouro']
    for col in cols_strings:
        if col in df_limpo.columns:
            df_limpo[col] = df_limpo[col].astype(str).str.strip().str.upper()
            df_limpo[col] = df_limpo[col].replace({'NAN': np.nan, 'NONE': np.nan, 'NULL': np.nan, '': np.nan})

    # 2. Conversão de Datas (Padrão RFB YYYYMMDD)
    if 'data_inicio_atividade' in df_limpo.columns:
        df_limpo['data_abertura_clean'] = pd.to_datetime(
            df_limpo['data_inicio_atividade'].astype(str).str.split('.').str[0],
            format='%Y%m%d', errors='coerce'
        )
        df_limpo['ano_abertura'] = df_limpo['data_abertura_clean'].dt.year
        df_limpo['mes_abertura'] = df_limpo['data_abertura_clean'].dt.month
        df_limpo['ano_mes_abertura'] = df_limpo['data_abertura_clean'].dt.to_period('M')

        # Cálculo de Idade Operacional
        dt_ref = pd.to_datetime(data_referencia)
        df_limpo['idade_anos'] = (dt_ref - df_limpo['data_abertura_clean']).dt.days / 365.25

    # 3. Tratamento de Datas de Situação Cadastral (para cálculo de sobrevivência)
    if 'data_situacao_cadastral' in df_limpo.columns:
        df_limpo['data_situacao_clean'] = pd.to_datetime(
            df_limpo['data_situacao_cadastral'].astype(str).str.split('.').str[0],
            format='%Y%m%d', errors='coerce'
        )

    # 4. Decodificação Cadastral e Societária
    mapa_situacao = {'01': 'NULA', '02': 'ATIVA', '03': 'SUSPENSA', '04': 'INAPTA', '08': 'BAIXADA'}
    mapa_matriz = {'1': 'MATRIZ', '2': 'FILIAL'}
    
    df_limpo['desc_situacao_cadastral'] = df_limpo.get('situacao_cadastral', pd.Series()).map(mapa_situacao).fillna('OUTROS')
    df_limpo['desc_matriz_filial'] = df_limpo.get('identificador_matriz_filial', pd.Series()).map(mapa_matriz).fillna('DESCONHECIDO')

    # 5. Text Mining: Classificação Indireta de Franquias (Dicionário ABF + Anglicismos/Gatilhos)
    #padrao_franquias = r'(60\s*MIN|MINUTOS|LAVO|BUBBLES|USE\s*E\s*LAVE|LAUNDRY|LAVANDERIA\s*EXPRESSA|FACIL\s*LAV|LAVA\s*E\s*LEVA|WASH|CLEAN|ACQUA|LUX|EXPRESS)'
    padrao_franquias = r'60\s*MIN|MINUTOS|LAVO|BUBBLES|USE\s*E\s*LAVE|LAUNDRY|LAVANDERIA\s*EXPRESSA|FACIL\s*LAV|LAVA\s*E\s*LEVA'
    df_limpo['ind_franquia_provavel'] = df_limpo['nome_fantasia'].str.contains(padrao_franquias, regex=True, na=False)
    df_limpo['modelo_negocio'] = np.where(df_limpo['ind_franquia_provavel'], 'Franquia / Rede Autônoma', 'Independente / Bairro')

    # 6. Deduplicação por chave primária composta
    if 'cnpj_basico' in df_limpo.columns and 'cnpj_ordem' in df_limpo.columns:
        df_limpo['cnpj_completo'] = df_limpo['cnpj_basico'] + df_limpo['cnpj_ordem'] + df_limpo.get('cnpj_dv', '')
        df_limpo = df_limpo.drop_duplicates(subset=['cnpj_completo'], keep='first')

    return df_limpo