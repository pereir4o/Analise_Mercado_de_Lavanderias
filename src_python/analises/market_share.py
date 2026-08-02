"""
Módulo de Mineração de Naming Comercial e Concentração de Mercado (HHI)
"""
import re
from collections import Counter
import numpy as np
import pandas as pd

def analisar_naming_e_hhi(df: pd.DataFrame) -> dict:
    """
    Extrai tokens dos nomes fantasia, remove stopwords genéricas do setor,
    calcula o share de vocábulos e o Índice Herfindahl-Hirschman (HHI).
    """
    stopwords_setor = {
        'LAVANDERIA', 'LAVANDERIAS', 'SELF', 'SERVICE', 'LTDA', 'ME', 'EPP', 
        'DE', 'DO', 'DA', 'E', 'O', 'A', 'EMPRESA', 'COMERCIO', 'SERVICOS', 'EXPRESS', 'EXPRESSA'
    }
    
    palavras = []
    for nome in df['nome_fantasia'].dropna():
        tokens = re.findall(r'\b[A-Z0-9]{2,}\b', str(nome).upper())
        for token in tokens:
            if token not in stopwords_setor and not token.isdigit():
                palavras.append(token)

    # Top 15 vocábulos comerciais
    contagem = Counter(palavras).most_common(15)
    df_keywords = pd.DataFrame(contagem, columns=['vocabulo_marca', 'frequencia'])
    
    total_mencoes = df_keywords['frequencia'].sum()
    df_keywords['share_relativo_pct'] = (df_keywords['frequencia'] / total_mencoes) * 100
    
    # Cálculo do Índice HHI
    hhi_index = round(np.sum(np.square(df_keywords['share_relativo_pct'])), 1)
    
    if hhi_index < 1500:
        diag = "Mercado FRAGMENTADO e competitivo (Sem monopólio de marca isolada)."
    elif hhi_index < 2500:
        diag = "Mercado MODERADAMENTE CONCENTRADO em redes/franquias líderes."
    else:
        diag = "Mercado ALTAMENTE CONCENTRADO / Monopolizado."

    return {
        "df_keywords": df_keywords,
        "hhi_index": hhi_index,
        "diagnostico": diag
    }