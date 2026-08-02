"""
Orquestrador Geral do Projeto - Estudo de Mercado: Lavanderias Self-Service
Executa a Ingestão (ETL), Estatística Descritiva (EDA), Geração de Gráficos e Auditoria de Hipóteses (H1, H2 e H3).
"""
import os
import pandas as pd
import sys

from src_python.etl.carregamento import carregar_cnpjs_receita, auditar_metadados
from src_python.etl.limpeza import higienizar_dataset
from src_python.analises.sobrevivencia import calcular_estoque_liquido_mensal, calcular_cagr_estoque, calcular_ciclo_vida_obitos
from src_python.analises.market_share import analisar_naming_e_hhi
from src_python.visualizacao.plots import (
    plot_estoque_liquido, plot_ciclo_vida_mortas, plot_dinamica_demografica,
    plot_sazonalidade, plot_naming_share, plot_top10_densidade_estados
)

from hipoteses.h1_imobiliaria.teste_h1 import tratar_censo_e_calcular_densidade, testar_correlacao_spearman
from hipoteses.h2_franquias.teste_h2 import testar_independencia_societaria
from hipoteses.h3_cultural.teste_h3 import (
    testar_mann_whitney_u, auditar_estacionariedade_adf, 
    executar_regressao_its, diagnosticar_autocorrelacao_residuos
)

def pausar_etapa(proxima_etapa: str):
    """
    Função auxiliar para pausar a pipeline e perguntar se o usuário deseja prosseguir.
    """
    resposta = input(f"\nContinuar para a {proxima_etapa}? \nResponda sim:(s) ou não:(n):\n ").strip().lower()
    if resposta in ['n', 'nao', 'não']:
        print("\n⏹ Execução interrompida pelo usuário.")
        sys.exit(0)
    elif resposta not in ['s', 'sim']:
        print("Resposta inválida! Por favor, responda com 's' para sim ou 'n' para não.")
        pausar_etapa(proxima_etapa)
    
    print("-" * 85)

def main():
    print("\n" + "="*85)
    print(" PIPELINE: ANALYTICS & ECONOMETRIA DE LAVANDERIAS SELF-SERVICE (2015-2025)")
    print("="*85)

    base_dir = os.path.abspath(os.path.dirname(__file__))
    caminho_cnpjs = os.path.join(base_dir, 'data', 'lavanderias_self.csv')
    caminho_censo = os.path.join(base_dir, 'data', 'censo_2022_bruto.csv')
    caminho_selic = os.path.join(base_dir, 'data', 'serie_selic_2018_a_2026.csv')
    caminho_pix = os.path.join(base_dir, 'data', 'transacoes_pix_por_municipios.csv')
    pasta_imagens = os.path.join(base_dir, 'imagens')

    # =================================================================================
    # [ETAPA 1/4] ETL
    # =================================================================================
    print("\n[ETAPA 1/4] Executando Ingestao e Limpeza de Dados (RFB)...")
    df_bruto = carregar_cnpjs_receita(caminho_cnpjs)
    meta = auditar_metadados(df_bruto)
    print(f" -> Base carregada: {meta['linhas']:,} linhas | Memoria: {meta['memoria_mb']} MB")
    df = higienizar_dataset(df_bruto)
    print(f" -> Higienizacao concluida. Total de CNPJs processados: {len(df):,}")

    pausar_etapa("[ETAPA 2/4] EDA & GRAFICOS")

    # =================================================================================
    # [ETAPA 2/4] EDA & GRAFICOS
    # =================================================================================
    print(f"\n[ETAPA 2/4] Gerando Analises e Exportando Graficos para '{pasta_imagens}'...\n")
    df_estoque_mensal = calcular_estoque_liquido_mensal(df)
    cagr = calcular_cagr_estoque(df_estoque_mensal)
    plot_estoque_liquido(df_estoque_mensal, cagr, pasta_imagens)
    
    obitos_stats = calcular_ciclo_vida_obitos(df)
    plot_ciclo_vida_mortas(obitos_stats['dataset_mortas'], obitos_stats['mediana_anos'], obitos_stats['media_anos'], pasta_imagens)
    plot_sazonalidade(df, pasta_imagens)
    naming_stats = analisar_naming_e_hhi(df)
    plot_naming_share(naming_stats['df_keywords'].head(10), naming_stats['hhi_index'], pasta_imagens)

    # Gera gráfico do Top 10 Densidades
    if os.path.exists(caminho_censo):
        try:
            df_ranking = tratar_censo_e_calcular_densidade(df, caminho_censo)
            plot_top10_densidade_estados(df_ranking, pasta_imagens)
        except Exception as e:
            print(f" -> Falha ao renderizar grafico de densidade: {str(e)}")
            
    plot_dinamica_demografica(df, pasta_imagens)

    print("\n -> Graficos analiticos renderizados e salvos com sucesso.")

    pausar_etapa("[ETAPA 3/4] TESTES DAS HIPÓTESES")

    # =================================================================================
    # [ETAPA 3/4] HIPOTESES (MENU INTERATIVO)
    # =================================================================================
    print("\n[ETAPA 3/4] Executando Testes Estatisticos e Econometricos das Hipoteses...")
    print("-" * 85)

    while True:
        print("\nQual hipótese deseja verificar?")
        print("  a - Hipótese 1: Verticalização Imobiliária (Densidade por 100k hab vs. Censo IBGE)")
        print("  b - Hipótese 2: Expansão via Franchising e Estrutura Societária (Matriz vs. Filial)")
        print("  c - Hipótese 3: O PIX como Habilitador Operacional")
        print("  d - Avançar para a conclusão (Sair do menu)")
        
        #escolha = input("\n Digite a opção desejada (a /b /c /d ): \n").strip().lower()

        try:
            escolha = input("\n Digite a opção desejada (a /b /c /d ): \n").strip().lower()
        except KeyboardInterrupt:
            print("\n\n Execução interrompida forçadamente pelo usuário. Encerrando...")
            import sys
            sys.exit(0)    



        if escolha in ['a', '1', 'hipotese 1']:
            print("\n" + "=" * 85)
            print(" HIPOTESE 1: Verticalizacao Imobiliaria (Densidade por 100k hab vs. Censo IBGE)")
            if os.path.exists(caminho_censo):
                try:
                    spearman_res = testar_correlacao_spearman(df, caminho_censo)
                    
                    print("TESTE ESTATISTICO: CORRELACAO DE SPEARMAN (HIPOTESE 1)")
                    print("-" * 60)
                    print("  VALIDAÇÃO DOS PRESSUPOSTOS: SPEARMAN")
                    print(" I Variáveis ordinais (que podem ser ranqueadas) Contínuas ou Discretas (Habitantes/km² e Qtd Lojas)")
                    print(" II Distribuição Assimétrica (Justifica uso de Spearman vs Pearson)")
                    print(" III Relação Monotônica")
                    print("-" * 60)
                    print("- Hipótese Nula (H0): Não há correlação entre a densidade demográfica (verticalização) e a oferta de lavanderias.")
                    print("- Hipótese Alternativa (H1): Existe correlação positiva e significativa entre a densidade demográfica e a oferta de lavanderias.")
                    print("-" * 60)
                    print(f"- Estados analisados: {spearman_res['n_estados']}")
                    print(f"- Coeficiente rho: {spearman_res['coeficiente_spearman_rho']:.4f}")
                    print(f"- P-valor: {spearman_res['p_valor']:.4f}")
                    print(f"- Resultado: {spearman_res['conclusao']}")
                except Exception as e:
                    print(f"ERRO ao processar dados do Censo: {str(e)}")
            else:
                print(f"Aviso: Arquivo do censo nao encontrado em {caminho_censo}. Teste H1 ignorado.")
            print("=" * 85)

        elif escolha in ['b', '2', 'hipotese 2']:
            print("\n" + "=" * 85)
            print(" HIPOTESE 2: Expansao via Franchising e Estrutura Societaria (Matriz vs. Filial)")
            testar_independencia_societaria(df)
            print("=" * 85)

        elif escolha in ['c', '3', 'hipotese 3']:
            print("\n" + "=" * 85)
            print(" HIPOTESE 3: O PIX como Habilitador Operacional ")
            print("-" * 85)
            print("  VALIDAÇÃO DOS PRESSUPOSTOS: (MANN-WHITNEY U")
            print("  I Variável Quantitativa (Fluxo de Novas Lojas/Mês)")
            print("  II Amostras Independentes (Corte temporal restrito Pré e Pós-PIX)")
            print("  III Independência das Observações: Garantida via conversão para série estacionária")
            print("-" * 85)
            print("- Hipótese Nula (H0): A introdução do PIX não alterou o ritmo mensal de aberturas nem a inclinação histórica de crescimento do mercado.")
            print("- Hipótese Alternativa (H1): A introdução do PIX gerou um aumento significativo no fluxo de aberturas ou na aceleração do setor.")
            print("-" * 85)

            # 1. Roda o ADF no fluxo mensal
            col_est = 'estoque_ativo_liquido' if 'estoque_ativo_liquido' in df_estoque_mensal.columns else 'estoque_vivas'
            fluxo = df_estoque_mensal[col_est].diff().fillna(0)
            adf_res = auditar_estacionariedade_adf(fluxo)
            print(f"- Teste ADF (Fluxo Mensal): p-valor = {adf_res['p_valor']} -> {adf_res['alerta_metodologico']}\n")

            # 2. Compara Medianas usando o Fluxo Mensal
            mw_res = testar_mann_whitney_u(df_estoque_mensal)
            print(f"- Teste Mann-Whitney U (Fluxo Mensal): Estatística = {mw_res['u_stat']} | p-valor = {mw_res['p_valor']}")
            print(f"- Conclusão Mann-Whitney: {mw_res['conclusao']}\n")
            
            # 3. Roda a Regressão corrigida (HAC)
            modelo_its = executar_regressao_its(df_estoque_mensal)
            dw_stat = diagnosticar_autocorrelacao_residuos(modelo_its['modelo_fit'])
            print(f"- Aceleração de Inclinação Pós-PIX (Beta P): +{modelo_its['beta_aceleracao_pos_pix']} lojas extras/mês")
            print(f"- Significância (p-valor c/ erro robusto): {modelo_its['p_valor_aceleracao']} | Durbin-Watson: {dw_stat}")
            print(f"- Conclusão ITS: {modelo_its['conclusao']}")
            print("=" * 85)

        elif escolha in ['d', '4', 'sair', 'concluir']:
            pausar_etapa("[ETAPA 4/4] CONCLUSÃO")
            break  

        else:
            print("\n (!!!) Opção inválida. Por favor, digite 'a', 'b', 'c' ou 'd'.")

    

    # =================================================================================
    # [ETAPA 4/4] FINALIZAÇÃO
    # =================================================================================
    print("\n[ETAPA 4/4] Pipeline finalizada com sucesso!")
    print(f" Todos os relatorios impressos no console e graficos armazenados em:\n    -> {pasta_imagens}\n")
    print("="*85 + "\n")

if __name__ == '__main__':
    main()