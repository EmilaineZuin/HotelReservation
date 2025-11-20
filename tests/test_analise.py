import pytest
import pandas as pd
from pandas.testing import assert_frame_equal
import os
from io import StringIO

# Importar as funções do nosso script de análise
from src.analise import limpar_dados, engenharia_de_variaveis, pipeline_completo

@pytest.fixture
def sample_raw_df():
    """Cria um DataFrame de exemplo para os testes."""
    data = {
        'Booking_ID': ['INN001', 'INN002', 'INN002'], # Inclui duplicata
        'no_of_adults': [2, 1, 1],
        'no_of_children': [0, 0, 0],
        'no_of_weekend_nights': [1, 2, 2],
        'no_of_week_nights': [2, 1, 1],
        'type_of_meal_plan': ['Meal Plan 1', 'Not Selected', 'Not Selected'],
        'required_car_parking_space': [0, 1, 1],
        'room_type_reserved': ['Room_Type 1', 'Room_Type 2', 'Room_Type 2'],
        'lead_time': [10, 5, 5],
        'arrival_year': [2024, 2024, 2024],
        'arrival_month': [7, 8, 8],
        'arrival_date': [1, 15, 15],
        'market_segment_type': ['Online', 'Offline', 'Offline'],
        'repeated_guest': [0, 1, 1],
        'no_of_previous_cancellations': [0, 0, 0],
        'no_of_previous_bookings_not_canceled': [0, 3, 3],
        'avg_price_per_room': [100.0, 0.0, 0.0], # Inclui preço zero
        'no_of_special_requests': [1, 0, 0],
        'booking_status': ['Not_Canceled', 'Canceled', 'Canceled']
    }
    return pd.DataFrame(data)

def test_limpar_dados(sample_raw_df):
    """Teste de unidade para a função de limpeza."""
    df_cleaned = limpar_dados(sample_raw_df)
    
    # 1. Verifica se as duplicatas foram removidas
    assert df_cleaned.shape[0] == 2, "As duplicatas não foram removidas corretamente."
    
    # 2. Verifica se os nomes das colunas estão em minúsculo
    assert all(col == col.lower() for col in df_cleaned.columns), "Nomes das colunas não foram padronizados."
    
    # 3. Verifica se o preço zero foi tratado (neste caso, não vai ser preenchido pois só há um tipo de quarto com preço 0)
    # A lógica de preenchimento espera mais dados, aqui verificamos se não é mais zero.
    assert df_cleaned[df_cleaned['booking_id'] == 'INN002']['avg_price_per_room'].isnull().all(), "Preço zero não foi tratado."

def test_engenharia_de_variaveis():
    """Teste de unidade para a função de engenharia de variáveis."""
    data = {'no_of_weekend_nights': [1, 0], 'no_of_week_nights': [2, 5], 'booking_status': ['Canceled', 'Not_Canceled']}
    df = pd.DataFrame(data)
    df_featured = engenharia_de_variaveis(df)
    
    # Verifica se a coluna 'total_nights' foi criada corretamente
    assert 'total_nights' in df_featured.columns
    assert df_featured['total_nights'].tolist() == [3, 5]
    
    # Verifica se a coluna 'is_canceled' foi criada corretamente
    assert 'is_canceled' in df_featured.columns
    assert df_featured['is_canceled'].tolist() == [1, 0]

def test_pipeline_integracao(tmp_path, monkeypatch):
    """Teste de integração para o pipeline completo com dados de amostra."""
    # Criar arquivos e diretórios temporários
    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True)
    processed_dir = tmp_path / "data" / "processed"
    processed_dir.mkdir(parents=True)
    reports_dir = tmp_path / "reports" / "figuras"
    reports_dir.mkdir(parents=True)
    
    # Criar um arquivo CSV de amostra
    csv_data = """Booking_ID,no_of_adults,no_of_children,no_of_weekend_nights,no_of_week_nights,type_of_meal_plan,required_car_parking_space,room_type_reserved,lead_time,arrival_year,arrival_month,arrival_date,market_segment_type,repeated_guest,no_of_previous_cancellations,no_of_previous_bookings_not_canceled,avg_price_per_room,no_of_special_requests,booking_status
INN001,2,0,1,2,Meal Plan 1,0,Room_Type 1,10,2024,1,1,Online,0,0,0,120.0,1,Not_Canceled
INN002,1,0,2,1,Meal Plan 2,0,Room_Type 2,5,2024,1,2,Offline,0,0,0,80.0,0,Canceled
"""
    csv_file = raw_dir / "Hotel Reservations.csv"
    csv_file.write_text(csv_data)

    # Usar monkeypatch para substituir os caminhos globais pelos temporários
    monkeypatch.setattr('src.analise.RAW_DATA_PATH', str(csv_file))
    processed_path = processed_dir / "hotel_reservations_processed.parquet"
    monkeypatch.setattr('src.analise.PROCESSED_DATA_PATH', str(processed_path))
    monkeypatch.setattr('src.analise.FIGURES_PATH', str(reports_dir))

    # Executar o pipeline completo
    pipeline_completo()

    # Verificar se os artefatos foram criados
    assert os.path.exists(processed_path), "Arquivo Parquet processado não foi criado."
    assert len(os.listdir(reports_dir)) >= 2, "Os gráficos não foram gerados."