"""
Teste Estatístico H2 - Expansão por Franchising e Estrutura Societária
Método: Teste Qui-Quadrado de Independência (Crosstab: Modelo de Negócio x Tipo Unidade).
"""
import os
import pandas as pd
from scipy import stats

def verificar_pressuposto_chi2(tabela_esperada: pd.DataFrame) -> bool:
    """Verifica se 100% das frequências esperadas na tabela de contingência são maiores ou iguais a 5."""
    return (tabela_esperada >= 5).all().all()

#def testar_independencia_societaria(df: pd.DataFrame) -> dict:
    """
    Gera a tabela de contingência entre Modelo de Negócio e Tipo Societário (Matriz/Filial),
    aplica o teste Qui-Quadrado de Independência e valida pressupostos.
    """
    # Criação da Tabela de Contingência Observada
#    tabela_obs = pd.crosstab(df['modelo_negocio'], df['desc_matriz_filial'])
    
    # Execução do Teste Qui-Quadrado
#    chi2_stat, p_val, dof, tabela_esp_arr = stats.chi2_contingency(tabela_obs)
#    tabela_esp = pd.DataFrame(tabela_esp_arr, index=tabela_obs.index, columns=tabela_obs.columns)
#    
#    # Auditoria de pressuposto
#    pressuposto_valido = verificar_pressuposto_chi2(tabela_esp)
#    
#    # Calibração sênior da linguagem de conclusão
#    if p_val < 0.001:
#        veredicto = "Diferença estrutural altamente significativa (p < 0.001)"
#    elif p_val < 0.05:
#        veredicto = "Diferença estrutural marginalmente significativa no limiar de 5%"
#    else:
#        veredicto = "Evidência insuficiente para rejeitar a independência societária"
#    
#    return {
#        "tabela_observada": tabela_obs,
#        "tabela_esperada": round(tabela_esp, 2),
#        "pressuposto_frequencia_minima": pressuposto_valido,
#        "chi2_stat": round(chi2_stat, 4),
#        "p_valor": round(p_val, 4),
#        "significativo_5pct": p_val < 0.05,
#        "veredicto": veredicto
#    }

import pandas as pd
from scipy import stats

def testar_independencia_societaria(df_input: pd.DataFrame) -> None:
    """
    Executa o teste Qui-Quadrado de Independência entre o modelo de negócio 
    e a estrutura societária (Matriz/Filial) com validação de pressupostos.
    """
    df_analise = df_input[df_input['desc_matriz_filial'].isin(['MATRIZ', 'FILIAL'])].copy()
    tabela_contingencia = pd.crosstab(df_analise['modelo_negocio'], df_analise['desc_matriz_filial'])
    
    chi2_stat, p_val_chi2, dof, expec = stats.chi2_contingency(tabela_contingencia, correction=False)
    
    # Verificando computacionalmente o pressuposto mais importante do Qui-Quadrado
    freq_minima_ok = (expec >= 5).all()

    print("\nTESTE ESTATÍSTICO FORMAL: QUI-QUADRADO DE INDEPENDÊNCIA (HIPÓTESE 2)")
    print("-" * 75)
    print("  VALIDAÇÃO DOS PRESSUPOSTOS: QUI-QUADRADO")
    print(" I Variáveis Categóricas e Mutuamente Excludentes")
    print(" II Independência das Observações (CNPJs únicos)")
    print(f" III Frequência Esperada >= 5 em todas as células: {'Sim' if freq_minima_ok else 'Não (Alerta!)'}")
    print("-" * 75)
    print("Tabela de Contingência Observada:")
    print(tabela_contingencia)
    print("-" * 75)
    print("- Hipótese Nula (H0): O modelo de negócio (Franquia vs Independente) é independente da estrutura societária (Matriz vs Filial).")
    print("- Hipótese Alternativa (H1): Redes franqueadas possuem proporção significativamente diferente de expansão via filiais/redes.")
    print(f"- Estatística do Teste (Chi^2): {chi2_stat:.4f}")
    print(f"- P-valor: {p_val_chi2:.4e}")
    
    if p_val_chi2 < 0.05:
        print("Resultado: Rejeitamos H0. Há diferença estrutural estatísticamente significativa no padrão de expansão societária.")
    else:
        print("Resultado: Falhamos em rejeitar H0.")
    print("-" * 75)

# Exemplo de uso:
# testar_independencia_societaria(df)
