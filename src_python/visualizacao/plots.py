"""
Módulo de Visualização dos Dados - gera gráficos
"""
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Padronização estética corporativa nativa no Matplotlib
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#333333'
plt.rcParams['axes.linewidth'] = 0.8

def salvar_plot(nome_arquivo: str, pasta_destino: str):
    """Cria a pasta de destino se não existir e salva o gráfico em alta resolução (300 DPI)."""
    os.makedirs(pasta_destino, exist_ok=True)
    caminho_completo = os.path.join(pasta_destino, f'{nome_arquivo}.png')
    plt.savefig(caminho_completo, dpi=300, bbox_inches='tight')
    print(f"Gráfico salvo em: {caminho_completo}")

def plot_estoque_liquido(df_serie: pd.DataFrame, cagr: float, pasta_destino: str):
    """Plota a evolução temporal do estoque operacional com média móvel (Módulo 4)."""
    fig, ax = plt.subplots(figsize=(15, 6))
    
    # Blindagem sênior: verifica qual nome de coluna veio do módulo de sobrevivência
    col_estoque = 'estoque_ativo_liquido' if 'estoque_ativo_liquido' in df_serie.columns else 'estoque_vivas'
    
    ax.fill_between(df_serie['data'], df_serie[col_estoque], color='#9ecae1', alpha=0.3, label='Unidades Operando')
    ax.plot(df_serie['data'], df_serie[col_estoque], color='#084594', linewidth=1.5, alpha=0.6)
    ax.plot(df_serie['data'], df_serie['sma_12m'], color='#e41a1c', linewidth=2.5, label='Tendência (Média Móvel 12m)')

    # Marcadores analíticos de eventos temporais
    ax.axvline(pd.to_datetime('2020-03-01'), color='#333333', linestyle=':', alpha=0.7, label='Início COVID-19')
    ax.axvline(pd.to_datetime('2020-11-01'), color='#238b45', linestyle='--', alpha=0.9, label='Lançamento PIX')

    ax.set_title(f'Evolução do Estoque Líquido Operacional (2015–2025)\nCAGR (2018–2025): +{cagr:.2f}% a.a.', fontsize=14, fontweight='bold', pad=15)
    ax.set_ylabel('Total de Lojas Vivas', fontsize=12)
    ax.legend(loc='upper left', frameon=True, facecolor='white')
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    
    salvar_plot('01_evolucao_estoque_liquido', pasta_destino)
    plt.close()

def plot_ciclo_vida_mortas(df_mortas: pd.DataFrame, mediana: float, media: float, pasta_destino: str):
    """Plota o histograma do ciclo de vida das empresas encerradas (Gráfico 2)."""
    plt.figure(figsize=(10, 6))
    plt.hist(df_mortas['ciclo_vida_anos'], bins=20, color='#74a9cf', edgecolor='#08306b', linewidth=1.2, alpha=0.85)
    
    plt.axvline(mediana, color='#e41a1c', linestyle='--', linewidth=2.5, label=f'Mediana de Sobrevivência: {mediana:.1f} anos')
    plt.axvline(media, color='#238b45', linestyle=':', linewidth=2, label=f'Média Geral: {media:.1f} anos')
    
    plt.title('Ciclo de Vida Operacional (Empresas Encerradas / Baixadas)', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Tempo de Atividade Efetiva até a Baixa (Anos)', fontsize=12)
    plt.ylabel('Frequência de Óbitos Cadastrais', fontsize=12)
    plt.legend(frameon=True, facecolor='white')
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    
    salvar_plot('02_ciclo_vida_empresas_mortas', pasta_destino)
    plt.close()

def plot_sazonalidade(df: pd.DataFrame, pasta_destino: str):
    """Plota o mapa de calor da sazonalidade de aberturas usando Matplotlib puro (pcolormesh)."""
    df_saz = df[(df['ano_abertura'] >= 2018) & (df['ano_abertura'] <= 2025)].copy()
    tabela = df_saz.groupby(['mes_abertura', 'ano_abertura']).size().unstack(fill_value=0)

    fig, ax = plt.subplots(figsize=(12, 6))
    c = ax.pcolormesh(tabela.columns, tabela.index, tabela.values, cmap='Blues', edgecolor='white', linewidth=1)
    
    fig.colorbar(c, ax=ax, label='Novos CNPJs Ativados')
    
    # Anotações em texto célula a célula (Matplotlib nativo)
    for i in range(len(tabela.index)):
        for j in range(len(tabela.columns)):
            val = tabela.values[i, j]
            ax.text(tabela.columns[j], tabela.index[i], str(val), ha='center', va='center',
                    color='white' if val > tabela.values.max()/2 else 'black', fontweight='bold', fontsize=10)

    ax.set_title('Sazonalidade de Abertura de Lavanderias Self-Service (2018–2025)', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Ano de Abertura', fontsize=12)
    ax.set_ylabel('Mês de Abertura', fontsize=12)
    ax.set_yticks(tabela.index)
    ax.set_yticklabels(['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'])
    ax.set_xticks(tabela.columns)
    
    salvar_plot('03_sazonalidade_aberturas', pasta_destino)
    plt.close()

def plot_naming_share(df_plot: pd.DataFrame, hhi_index: float, pasta_destino: str):
    """Plota o ranking horizontal das marcas / palavras-chave de mineração de texto (Gráfico 4)."""
    fig, ax = plt.subplots(figsize=(12, 7))
    df_plot_sorted = df_plot.iloc[::-1].copy()  # Inverte para barra maior no topo
    cores = plt.cm.Blues(np.linspace(0.3, 0.9, len(df_plot_sorted)))

    # BLINDAGEM: Identifica dinamicamente se o DF está no padrão novo (snake_case) ou antigo
    col_vocabulo = 'vocabulo_marca' if 'vocabulo_marca' in df_plot_sorted.columns else 'Palavra_Chave_Marca'
    col_share = 'share_relativo_pct' if 'share_relativo_pct' in df_plot_sorted.columns else 'Market_Share_%'

    bars = ax.barh(df_plot_sorted[col_vocabulo], df_plot_sorted[col_share], color=cores, edgecolor='#333333', linewidth=0.5)
    ax.bar_label(bars, fmt='%.1f%%', padding=5, fontweight='bold', color='#333333', fontsize=10)

    ax.set_title(f'Share de Vocábulos Comerciais (Estratégia de Naming)\nÍndice HHI: {hhi_index:.1f} (Mercado Moderadamente Concentrado)', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Market Share Relativo (%)', fontsize=12)
    ax.set_ylabel('Vocábulo / Marca Identificada', fontsize=12)
    ax.set_xlim(0, df_plot_sorted[col_share].max() * 1.15)
    ax.grid(axis='x', linestyle='--', alpha=0.3)
    plt.tight_layout()
    
    salvar_plot('04_share_vocabulo_naming', pasta_destino)
    plt.close()

def plot_top10_densidade_estados(df_ranking: pd.DataFrame, pasta_destino: str):
    """
    Plota o ranking horizontal das 10 unidades federativas com maior densidade 
    de lavanderias self-service por 100.000 habitantes.
    """
    import matplotlib.pyplot as plt
    import numpy as np

    # Ordenação e seleção do Top 10 (lógica do Módulo 5 do notebook)
    df_plot = df_ranking.sort_values('densidade_100k', ascending=False).head(10).copy()
    
    # Inverter para a maior barra no topo do gráfico horizontal
    df_plot = df_plot.iloc[::-1]

    fig, ax = plt.subplots(figsize=(10, 6))
    
    cores = plt.cm.Blues(np.linspace(0.4, 0.9, len(df_plot)))
    
    bars = ax.barh(
        df_plot['UF'],
        df_plot['densidade_100k'],
        color=cores,
        edgecolor='#333333',
        linewidth=0.8
    )

    # Rótulos de dados
    ax.bar_label(
        bars,
        fmt='%.2f',
        padding=5,
        fontweight='bold',
        color='#333333',
        fontsize=10
    )

    ax.set_title(
        'Top 10 Estados: Densidade de Lavanderias Self-Service\n(Estabelecimentos por 100.000 habitantes)',
        fontsize=14,
        fontweight='bold',
        pad=15
    )
    ax.set_xlabel('Lavanderias por 100k habitantes', fontsize=12)
    ax.set_ylabel('Unidade Federativa (UF)', fontsize=12)
    
    # Margem para evitar corte no texto do rótulo
    ax.set_xlim(0, df_plot['densidade_100k'].max() * 1.15)
    ax.grid(axis='x', linestyle='--', alpha=0.4)

    plt.tight_layout()
    salvar_plot('05_top10_densidade_estados', pasta_destino)
    plt.close()



def plot_dinamica_demografica(df: pd.DataFrame, caminho: str = None) -> None:
    """Gera o gráfico de dinâmica demográfica (Aberturas vs. Mortalidade Fiscal).

    Args:
        df (pd.DataFrame): O DataFrame principal contendo os dados do CNPJ.
        caminho (str, opcional): O caminho para salvar o gráfico. Se None, o gráfico será exibido. Defaults to None.
    """
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    # Extraindo o ano do óbito fiscal
    df['ano_situacao'] = pd.to_datetime(
        df['data_situacao_cadastral'], errors='coerce'
    ).dt.year

    # Agregando Aberturas vs. Fechamentos por ano (2015 a 2025)
    anos_janela = range(2015, 2026)
    aberturas_s = (
        df[df['ano_abertura'].isin(anos_janela)]
        .groupby('ano_abertura')
        .size()
        .reindex(anos_janela, fill_value=0)
    )
    fechamentos_s = (
        df[
            df['situacao_cadastral'].isin(['04', '08'])
            & (df['ano_situacao'].isin(anos_janela))
        ]
        .groupby('ano_situacao')
        .size()
        .reindex(anos_janela, fill_value=0)
    )

    df_dinamica = pd.DataFrame(
        {'aberturas_brutas': aberturas_s, 'obitos_cadastrais': fechamentos_s}
    )
    df_dinamica['taxa_mortalidade_ano'] = (
        df_dinamica['obitos_cadastrais']
        / df_dinamica['aberturas_brutas'].replace(0, np.nan)
    ) * 100

    # Construção do Gráfico Dual-Axis (Barras vs Linha)
    fig, ax1 = plt.subplots(figsize=(12, 6))

    x_idx = np.arange(len(df_dinamica))
    width = 0.35

    ax1.bar(
        x_idx - width / 2,
        df_dinamica['aberturas_brutas'],
        width,
        label='Inaugurações (Aberturas)',
        color='#327da8',
    )
    ax1.bar(
        x_idx + width / 2,
        df_dinamica['obitos_cadastrais'],
        width,
        label='Fechamentos (Baixadas/Inaptas)',
        color='#bed7e6',
    )
    ax1.set_xlabel('Ano de Referência', fontsize=12)
    ax1.set_ylabel('Quantidade de CNPJs', fontsize=12)
    ax1.set_xticks(x_idx)
    ax1.set_xticklabels(df_dinamica.index)
    ax1.grid(axis='y', linestyle='--', alpha=0.3)

    # Eixo 2: Linha de Taxa de Mortalidade
    ax2 = ax1.twinx()
    ax2.plot(
        x_idx,
        df_dinamica['taxa_mortalidade_ano'],
        color='#bf0a0a',
        marker='o',
        linewidth=2.5,
        label='Taxa de Mortalidade Relativa \n Aberturas/Fechamentos',
    )
    ax2.set_ylabel('Mortalidade no Ano (%)', fontsize=12, color='#bf0a0a')
    ax2.tick_params(axis='y', labelcolor='#bf0a0a')

    plt.title(
        'Dinâmica Demográfica do Setor:\n Aberturas vs. Mortalidade Fiscal (2015-2025)',
        fontsize=14,
        fontweight='bold',
        pad=15,
    )

    # Legenda unificada
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', frameon=True)

    plt.tight_layout()
    if caminho:
        plt.tight_layout()
        salvar_plot('06_dinamica_demografica', caminho)
        plt.close()
        
    else:
        plt.show()