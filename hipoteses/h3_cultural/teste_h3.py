"""
Teste Estatistico H3 - Catalisador Tecnologico (O Efeito PIX no Estoque Sobrevivente)
Metodo: Teste de Mann-Whitney U, Teste ADF e Regressao ITS.
"""
import os
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller
from scipy import stats


def testar_mann_whitney_u(df_estoque_mensal: pd.DataFrame, data_choque: str = '2020-11-01') -> dict:
    """Executa o Teste de Mann-Whitney U no FLUXO MENSAL (aberturas líquidas), comparando pré e pós-PIX."""
    # 1. Garante que a coluna de data é efetivamente um datetime para o filtro não falhar
    df_estoque_mensal['data'] = pd.to_datetime(df_estoque_mensal['data'])
    dt_pix = pd.to_datetime(data_choque)
    
    col_est = 'estoque_ativo_liquido' if 'estoque_ativo_liquido' in df_estoque_mensal.columns else 'estoque_vivas'
    
    # 2. Calcula o fluxo (diferença mês a mês)
    fluxo_liquido = df_estoque_mensal[col_est].diff().fillna(0)
    
    # 3. O SEGREDO DO BUG RESOLVIDO: Passar os valores puros como Numpy Arrays (.dropna().values)
    fluxo_pre = fluxo_liquido[df_estoque_mensal['data'] < dt_pix].dropna().values
    fluxo_pos = fluxo_liquido[df_estoque_mensal['data'] >= dt_pix].dropna().values
    
    # 4. Rodar o teste com a garantia de que NaNs serão omitidos, se houver
    u_stat, p_val_u = stats.mannwhitneyu(fluxo_pre, fluxo_pos, alternative='less', nan_policy='omit')
    
    if p_val_u < 0.05:
        conclusao = "Rejeitamos H0. O ritmo mensal de aberturas (fluxo) aumentou significativamente pós-PIX."
    else:
        conclusao = "Não rejeitamos H0. O ritmo mensal de aberturas não teve salto estatisticamente significante."

    return {
        "u_stat": round(float(u_stat), 4),
        "p_valor": round(float(p_val_u), 4),
        "conclusao": conclusao,
    }

def auditar_estacionariedade_adf(serie: pd.Series) -> dict:
    """Roda o teste de Dickey-Fuller Aumentado para confirmar estacionariedade."""
    res = adfuller(serie.dropna())
    p_valor = round(res[1], 4)
    
    if p_valor < 0.05:
        alerta = "Série Estacionária! Teste estático de mediana (Mann-Whitney) é estatisticamente válidos."
    else:
        alerta = "Série Não-Estacionária (Forte inércia). Testes estáticos podem gerar correlação espúria."
        
    return {
        "estatistica_adf": round(res[0], 4),
        "p_valor": p_valor,
        "serie_estacionaria": p_valor < 0.05,
        "alerta_metodologico": alerta
    }

def executar_regressao_its(df_serie: pd.DataFrame, data_choque: str = '2020-11-01') -> dict:
    """Executa ITS (Interrupted Time Series) com Erros Padrões Robustos (HAC - Newey-West)."""
    df_its = df_serie.copy().reset_index(drop=True)
    dt_pix = pd.to_datetime(data_choque)
    
    df_its['T'] = df_its.index
    df_its['D'] = np.where(df_its['data'] >= dt_pix, 1, 0)
    idx_pix = df_its[df_its['data'] >= dt_pix].index[0]
    df_its['P'] = np.where(df_its['data'] >= dt_pix, df_its['T'] - idx_pix, 0)
    
    X = sm.add_constant(df_its[['T', 'D', 'P']])
    col_y = 'estoque_ativo_liquido' if 'estoque_ativo_liquido' in df_its.columns else 'estoque_vivas'
    
    # O SEGREDO AQUI: cov_type='HAC' corrige a distorção apontada pelo Durbin-Watson
    modelo = sm.OLS(df_its[col_y], X).fit(cov_type='HAC', cov_kwds={'maxlags': 1})
    
    p_val_p = modelo.pvalues['P']
    
    if p_val_p < 0.05:
        conclusao = "Aceleração consistente: O PIX alterou a inclinação histórica de aberturas."
    else:
        conclusao = "Sem evidências robustas de alteração na inclinação histórica (tendência já existia)."

    return {
        "modelo_fit": modelo,
        "beta_aceleracao_pos_pix": round(modelo.params['P'], 2),
        "p_valor_aceleracao": round(p_val_p, 4),
        "conclusao": conclusao
    }

def diagnosticar_autocorrelacao_residuos(modelo_fit) -> float:
    return round(sm.stats.durbin_watson(modelo_fit.resid), 2)