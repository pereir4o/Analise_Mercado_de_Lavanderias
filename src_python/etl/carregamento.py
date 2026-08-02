"""
Módulo de Carregamento e Auditoria de Dados
"""
import os
import pandas as pd

def carregar_cnpjs_receita(caminho_csv: str) -> pd.DataFrame:
    """Carrega o dataset da Receita Federal com tratamento de tipos e fallback de encoding."""
    if not os.path.exists(caminho_csv):
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho_csv}. Verifique a pasta data/.")
    try:
        return pd.read_csv(caminho_csv, sep=';', encoding='utf-8', dtype=str)
    except UnicodeDecodeError:
        # Fallback para bases governamentais salvas em padrão ISO-8859-1 (Latin-1)
        return pd.read_csv(caminho_csv, sep=';', encoding='latin1', dtype=str)

def auditar_metadados(df: pd.DataFrame) -> dict:
    """Gera um relatório descritivo de metadados e sanidade da base."""
    nulos = df.isnull().sum()
    nulos_pct = (nulos / len(df)) * 100
    df_nulos = pd.DataFrame({'Valores Ausentes': nulos, '% Nulos': nulos_pct}).sort_values(by='% Nulos', ascending=False)
    
    duplicados_completos = df.duplicated().sum()
    duplicados_cnpj = df.duplicated(subset=['cnpj_basico', 'cnpj_ordem', 'cnpj_dv']).sum() if 'cnpj_basico' in df.columns else 0
    
    relatorio = {
        "linhas": df.shape[0],
        "colunas": df.shape[1],
        "memoria_mb": round(df.memory_usage(deep=True).sum() / 1024**2, 2),
        "duplicados_completos": duplicados_completos,
        "duplicados_cnpj_pk": duplicados_cnpj,
        "top_nulos": df_nulos[df_nulos['Valores Ausentes'] > 0].head(10)
    }
    return relatorio