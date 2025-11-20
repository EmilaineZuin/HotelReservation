import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import logging
import os

# Configuração básica de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Definição de caminhos
RAW_DATA_PATH = 'data/raw/Hotel Reservations.csv'
PROCESSED_DATA_PATH = 'data/processed/hotel_reservations_processed.parquet'
FIGURES_PATH = 'reports/figuras'

def carregar_dados(caminho: str) -> pd.DataFrame:
    """Carrega os dados brutos de um arquivo CSV."""
    try:
        logging.info(f"Carregando dados de {caminho}...")
        df = pd.read_csv(caminho)
        logging.info("Dados carregados com sucesso.")
        return df
    except FileNotFoundError:
        logging.error(f"Arquivo não encontrado em {caminho}.")
        raise

def limpar_dados(df: pd.DataFrame) -> pd.DataFrame:
    """Realiza a limpeza e padronização dos dados."""
    logging.info("Iniciando a limpeza dos dados...")
    
    # 1. Remover duplicatas
    duplicatas_antes = df.duplicated().sum()
    df = df.drop_duplicates()
    logging.info(f"{duplicatas_antes} linhas duplicadas removidas.")

    # 2. Padronizar nomes de colunas (lowercase)
    df.columns = df.columns.str.lower().str.strip()

    # 3. Tratar valores ausentes (se houver)
    # Neste dataset específico, não há NAs, mas é uma boa prática verificar.
    zeros_in_price = (df['avg_price_per_room'] == 0).sum()
    if zeros_in_price > 0:
        # Substituir por nulo e depois pela média do tipo de quarto.
        df.loc[df['avg_price_per_room'] == 0, 'avg_price_per_room'] = None
        df['avg_price_per_room'] = df.groupby('room_type_reserved')['avg_price_per_room'].transform(
            lambda x: x.fillna(x.mean())
        )
        logging.info(f"{zeros_in_price} valores de 'avg_price_per_room' iguais a 0 foram tratados.")

    # 4. Corrigir tipos de dados (datas)
    df['reservation_date'] = pd.to_datetime(
        df['arrival_year'].astype(str) + '-' + df['arrival_month'].astype(str) + '-' + df['arrival_date'].astype(str),
        errors='coerce' # Lida com datas inválidas, se houver
    )
    # Remover colunas originais de data
    df = df.drop(['arrival_year', 'arrival_month', 'arrival_date'], axis=1)
    
    logging.info("Limpeza de dados concluída.")
    return df

def engenharia_de_variaveis(df: pd.DataFrame) -> pd.DataFrame:
    """Cria novas variáveis para a análise."""
    logging.info("Iniciando a engenharia de variáveis...")
    
    # 1. Criar variável 'total_nights'
    df['total_nights'] = df['no_of_weekend_nights'] + df['no_of_week_nights']
    
    # 2. Criar variável binária para cancelamento
    df['is_canceled'] = (df['booking_status'] == 'Canceled').astype(int)
    
    logging.info("Engenharia de variáveis concluída.")
    return df

def analisar_e_visualizar(df: pd.DataFrame, output_dir: str):
    """Realiza a análise exploratória e gera gráficos."""
    logging.info("Iniciando a análise exploratória e visualização...")

    # Certificar que o diretório de saída existe
    os.makedirs(output_dir, exist_ok=True)
    
    # Pergunta Orientadora: Quais fatores estão mais associados ao cancelamento de reservas?

    # Gráfico 1: Taxa de cancelamento por tipo de segmento de mercado
    plt.figure(figsize=(10, 6))
    sns.barplot(data=df, x='market_segment_type', y='is_canceled', estimator=lambda x: sum(x) / len(x) * 100)
    plt.title('Taxa de Cancelamento por Segmento de Mercado')
    plt.ylabel('Taxa de Cancelamento (%)')
    plt.xlabel('Segmento de Mercado')
    plt.tight_layout()
    fig1_path = os.path.join(output_dir, 'taxa_cancelamento_por_segmento.png')
    plt.savefig(fig1_path)
    logging.info(f"Gráfico 1 salvo em {fig1_path}")
    plt.close()

    # Gráfico 2: Distribuição do tempo de antecedência (lead time) para reservas canceladas e não canceladas
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x='booking_status', y='lead_time')
    plt.title('Distribuição do Tempo de Antecedência (Lead Time) por Status da Reserva')
    plt.ylabel('Tempo de Antecedência (dias)')
    plt.xlabel('Status da Reserva')
    plt.tight_layout()
    fig2_path = os.path.join(output_dir, 'distribuicao_lead_time_por_status.png')
    plt.savefig(fig2_path)
    logging.info(f"Gráfico 2 salvo em {fig2_path}")
    plt.close()
    
    # Gráfico 3: Relação entre preço médio por quarto e cancelamento
    plt.figure(figsize=(12, 7))
    sns.histplot(data=df, x='avg_price_per_room', hue='booking_status', multiple='stack', bins=30, kde=True)
    plt.title('Distribuição do Preço Médio por Quarto e Status da Reserva')
    plt.xlabel('Preço Médio por Quarto')
    plt.ylabel('Contagem de Reservas')
    plt.tight_layout()
    fig3_path = os.path.join(output_dir, 'distribuicao_preco_por_status.png')
    plt.savefig(fig3_path)
    logging.info(f"Gráfico 3 salvo em {fig3_path}")
    plt.close()
    
    logging.info("Análise e visualização concluídas.")

def salvar_dados(df: pd.DataFrame, caminho: str):
    """Salva o DataFrame processado em formato Parquet."""
    try:
        logging.info(f"Salvando dados processados em {caminho}...")
        df.to_parquet(caminho, index=False)
        logging.info("Dados salvos com sucesso.")
    except Exception as e:
        logging.error(f"Erro ao salvar os dados: {e}")
        raise

def pipeline_completo():
    """Orquestra a execução de todo o pipeline."""
    logging.info("--- INICIANDO PIPELINE DE ANÁLISE DE DADOS ---")
    
    # Etapa 1: Carregar
    df_raw = carregar_dados(RAW_DATA_PATH)
    
    # Etapa 2: Limpar
    df_clean = limpar_dados(df_raw.copy())
    
    # Etapa 3: Engenharia de Variáveis
    df_featured = engenharia_de_variaveis(df_clean.copy())
    
    # Etapa 4: Salvar dados processados
    salvar_dados(df_featured, PROCESSED_DATA_PATH)
    
    # Etapa 5: Validar leitura do arquivo salvo
    df_processed = pd.read_parquet(PROCESSED_DATA_PATH)
    logging.info(f"Validação: Lidos {len(df_processed)} registros do arquivo Parquet.")
    
    # Etapa 6: Análise e Visualização
    analisar_e_visualizar(df_processed, FIGURES_PATH)
    
    logging.info("--- PIPELINE CONCLUÍDO COM SUCESSO ---")

if __name__ == '__main__':
    # Este bloco permite que o script seja executado com 'python src/analise.py'
    pipeline_completo()