"""
Módulo de Análise de Sobrevivência e Estoque Líquido Operacional
"""
import numpy as np
import pandas as pd

def calcular_estoque_liquido_mensal(df: pd.DataFrame, ano_inicio: int = 2015, ano_fim: int = 2025) -> pd.DataFrame:
    """
    Calcula a série temporal do Estoque Líquido Operacional (Abertas - Baixadas/Inaptas).
    Função reutilizável para EDA, Teste de Mann-Whitney e Regressão ITS.
    """
    datas_mes = pd.date_range(start=f'{ano_inicio}-01-01', end=f'{ano_fim}-12-01', freq='MS')
    estoque_list = []

    for d in datas_mes:
        # Empresas abertas até a data de corte
        abertas = df[df['data_abertura_clean'] <= d]
        # Empresas que fecharam até a data de corte (Códigos 04 e 08)
        fechadas = abertas[
            (abertas['situacao_cadastral'].isin(['04', '08'])) & 
            (abertas['data_situacao_clean'] <= d)
        ]
        saldo_ativo = len(abertas) - len(fechadas)
        estoque_list.append({'data': d, 'estoque_ativo_liquido': saldo_ativo})

    df_serie = pd.DataFrame(estoque_list)
    df_serie['sma_12m'] = df_serie['estoque_ativo_liquido'].rolling(window=12).mean()
    df_serie['crescimento_yoy'] = df_serie['estoque_ativo_liquido'].pct_change(periods=12) * 100
    return df_serie

def calcular_cagr_estoque(df_serie: pd.DataFrame, ano_ini: int = 2018, ano_fim: int = 2025) -> float:
    """Calcula a Taxa de Crescimento Anual Composta (CAGR) sobre o estoque líquido ativo."""
    val_ini = df_serie.loc[df_serie['data'] == f'{ano_ini}-12-01', 'estoque_ativo_liquido'].values
    val_fim = df_serie.loc[df_serie['data'] == f'{ano_fim}-12-01', 'estoque_ativo_liquido'].values

    if len(val_ini) > 0 and len(val_fim) > 0 and val_ini[0] > 0:
        cagr = ((val_fim[0] / val_ini[0]) ** (1 / (ano_fim - ano_ini)) - 1) * 100
        return round(cagr, 2)
    return 0.0

def calcular_ciclo_vida_obitos(df: pd.DataFrame) -> dict:
    """Isola as empresas falidas e calcula estatísticas de longevidade operacional (Viés de Sobrevivência)."""
    df_mortas = df[
        df['situacao_cadastral'].isin(['04', '08']) & 
        df['data_abertura_clean'].notnull() & 
        df['data_situacao_clean'].notnull()
    ].copy()

    df_mortas['ciclo_vida_anos'] = (df_mortas['data_situacao_clean'] - df_mortas['data_abertura_clean']).dt.days / 365.25
    df_mortas = df_mortas[df_mortas['ciclo_vida_anos'] > 0] # Remove inconsistências cadastrais

    return {
        "dataset_mortas": df_mortas,
        "mediana_anos": round(df_mortas['ciclo_vida_anos'].median(), 1),
        "media_anos": round(df_mortas['ciclo_vida_anos'].mean(), 1)
    }