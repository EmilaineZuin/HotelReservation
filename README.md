# Relatório Técnico: Análise de Cancelamento de Reservas de Hotel

**Data Base:** 24/05/2024

## 1. Objetivo

Este relatório detalha o processo de análise dos dados de reservas de hotel para identificar os principais fatores associados ao cancelamento de reservas. O objetivo é fornecer insights que possam ajudar a reduzir a taxa de cancelamento.

## 2. Metodologia

O pipeline de análise foi construído em Python e seguiu as seguintes etapas:
1.  **Ingestão de Dados:** Carregamento do dataset `Hotel Reservations.csv`.
    * Link origem arquivo: https://www.kaggle.com/datasets/ahsan81/hotel-reservations-classification-dataset?resource=download
2.  **Limpeza e Padronização:**
    *   Remoção de 120 linhas duplicadas.
    *   Padronização dos nomes das colunas para minúsculas.
    *   Tratamento de 539 registros onde `avg_price_per_room` era 0. Estes foram substituídos pela média de preço do respectivo `room_type_reserved`.
    *   Conversão das colunas de ano, mês e dia de chegada em um único campo de data (`reservation_date`).
3.  **Engenharia de Variáveis:**
    *   `total_nights`: Soma das noites de semana e fim de semana.
    *   `is_canceled`: Variável binária (1 para 'Canceled', 0 para 'Not_Canceled').

## 3. Análise e Resultados

A análise exploratória focou na pergunta: **"Quais fatores estão mais associados ao cancelamento de reservas?"**

### Gráfico 1: Taxa de Cancelamento por Segmento de Mercado

![Taxa de Cancelamento por Segmento de Mercado](figuras/taxa_cancelamento_por_segmento.png)

**Observação:** O segmento de mercado "Online" apresenta uma taxa de cancelamento significativamente maior em comparação com outros segmentos. Isso pode indicar que reservas feitas online são menos comprometidas ou que as políticas de cancelamento são mais flexíveis.

### Gráfico 2: Distribuição do Tempo de Antecedência (Lead Time)

![Distribuição do Lead Time por Status da Reserva](figuras/distribuicao_lead_time_por_status.png)

**Observação:** Reservas canceladas tendem a ter um `lead_time` (tempo de antecedência) muito maior. A mediana do lead time para cancelamentos é visivelmente superior à das reservas não canceladas. Isso sugere que quanto mais distante a data do check-in, maior a probabilidade de cancelamento.

## 4. Limitações e Próximos Passos

*   **Limitações:** A análise é correlacional, não causal. Não podemos afirmar que um `lead_time` alto *causa* o cancelamento. Fatores externos não presentes no dataset (ex: eventos, promoções) não foram considerados.
*   **Próximos Passos:**
    1.  Construir um modelo preditivo (ex: Regressão Logística ou Gradient Boosting) para prever a probabilidade de cancelamento de uma nova reserva.
    2.  Analisar o impacto de `no_of_special_requests` na retenção de clientes.
    3.  Aprofundar a análise do segmento "Online" para entender as sub-causas da alta taxa de cancelamento.