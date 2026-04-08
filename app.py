import pandas as pd
import streamlit as st
from plotly import express as px

# Configura a página em full screen e com título Customizado
st.set_page_config(layout='wide', page_title='Análise de Vendas', page_icon='📈')

# Estilo Customizado (CSS) para a UI
st.markdown("""
<style>
/* CSS para o Tema Original (Dark) */
[data-testid="stMetricValue"] {
    font-size: 2.2rem;
    color: #4A90E2;
    font-weight: 700;
}
[data-testid="stMetricLabel"] {
    font-size: 1.1rem;
    font-weight: 500;
    color: #A0A0B0;
}
div[data-testid="metric-container"] {
    background-color: #1E1E2E;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 2px 2px 10px rgba(0, 0, 0, 0.5);
    border-left: 5px solid #4A90E2;
}
.title-header {
    font-size: 2.2rem;
    font-weight: 700;
    margin-bottom: 0px;
    padding-bottom: 0px;
    color: #FFFFFF;
}
.subtitle {
    font-size: 1.1rem;
    color: #A0A0B0;
    margin-bottom: 30px;
}
</style>
""", unsafe_allow_html=True)

# Título Customizado
st.markdown('<p class="title-header">Dashboard de Análise de Vendas</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Análise consolidada de vendas, faturamento e lucros operacionais.</p>', unsafe_allow_html=True)

# SIDEBAR: Entradas de Dados e Configurações
with st.sidebar:
    st.header("Configurações")
    
    try:
        with open("vendas.csv", "rb") as file:
            st.download_button(
                label="📥 Baixar arquivo para teste",
                data=file,
                file_name="vendas.csv",
                mime="text/csv",
                use_container_width=True
            )
    except FileNotFoundError:
        pass
        
    uploaded_file = st.file_uploader('Upload de Arquivo de Vendas', type=['csv', 'xlsx'])

if uploaded_file is None:
    st.info('👉 Por favor, faça o upload de um arquivo de Vendas na barra lateral para continuar.')
    st.stop()

# Processamento de Dados (suporta ms CSV e suporte a Excel extra adicionado se usuário passar .xlsx)
try:
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
except Exception as e:
    st.error(f"Erro ao ler o arquivo: {e}")
    st.stop()

# Garantir que temos as colunas necessárias
if 'Dia' not in df.columns or 'Faturamento' not in df.columns or 'Lucro' not in df.columns:
    st.error("O arquivo não possui as colunas obrigatórias: 'Dia', 'Faturamento' e 'Lucro'.")
    st.stop()

df['Dia'] = pd.to_datetime(df['Dia'])

with st.sidebar:
    st.markdown("---")
    st.subheader("Filtros de Data")
    
    data_inicio = st.date_input('Data Início', value=df['Dia'].min(), format="DD/MM/YYYY")
    data_fim = st.date_input('Data Fim', value=df['Dia'].max(), format="DD/MM/YYYY")
    
    filtrar = st.button('Aplicar Filtros', use_container_width=True, type='primary')

if filtrar or not filtrar:
    df_filtered = df[(df['Dia'] >= pd.to_datetime(data_inicio)) & (df['Dia'] <= pd.to_datetime(data_fim))]
else:
    df_filtered = df

if df_filtered.empty:
    st.warning("Nenhum dado encontrado para o período selecionado.")
    st.stop()

# Corpo Principal - KPIs
col1, col2, col3 = st.columns(3)

faturamento_total = df_filtered['Faturamento'].sum()
lucro_total = df_filtered['Lucro'].sum()
quantidade_vendas = df_filtered.shape[0]

with col1:
    st.metric(
        label='Total Sales', 
        value=f"R$ {faturamento_total:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )
with col2:
    st.metric(
        label='Profit', 
        value=f"R$ {lucro_total:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )
with col3:
    st.metric(
        label='Total Volume', 
        value=f"{quantidade_vendas:,}".replace(",", ".")
    )

st.markdown("<br>", unsafe_allow_html=True)

# Layout de Gráficos e Tabelas
st.markdown('<p class="title-header" style="font-size: 1.5rem;">Store Sales Trend</p>', unsafe_allow_html=True)
col_chart1, col_chart2 = st.columns([2, 1])

# Gráfico de Faturamento por Marca
marca_faturamento = df_filtered.groupby('Marca', as_index=False)['Faturamento'].sum().sort_values(by='Faturamento', ascending=False)
fig1 = px.bar(
    marca_faturamento, 
    x='Marca', 
    y='Faturamento', 
    template='plotly_dark',
    color_discrete_sequence=['#53B0FF'] # Azul claro mantido
)
fig1.update_layout(
    plot_bgcolor='rgba(0,0,0,0)', 
    paper_bgcolor='rgba(0,0,0,0)',
    margin=dict(t=20, b=20, l=20, r=20),
    xaxis_title=None,
    yaxis_title=None
)

# Gráfico de Lucro por Tipo (Simulando o "Sales Ranking")
tipo_lucro = df_filtered.groupby('Tipo', as_index=False)['Lucro'].sum().sort_values(by='Lucro', ascending=True)
fig2 = px.bar(
    tipo_lucro, 
    x='Lucro', 
    y='Tipo', 
    orientation='h',
    template='plotly_dark',
    color_discrete_sequence=['#3B82F6']
)
fig2.update_layout(
    plot_bgcolor='rgba(0,0,0,0)', 
    paper_bgcolor='rgba(0,0,0,0)',
    margin=dict(t=20, b=20, l=20, r=20),
    xaxis_title=None,
    yaxis_title=None
)

with col_chart1:
    st.plotly_chart(fig1, use_container_width=True)
    
with col_chart2:
    st.markdown("**Sales Ranking (by Type)**")
    st.plotly_chart(fig2, use_container_width=True)

# Tabela na aba caso prefira ou dados brutos embaixo
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<p class="title-header" style="font-size: 1.5rem;">Raw Data</p>', unsafe_allow_html=True)
st.dataframe(
    df_filtered, 
    use_container_width=True, 
    hide_index=True,
)
