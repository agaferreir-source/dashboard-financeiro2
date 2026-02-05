import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Configurações da Página
st.set_page_config(page_title="Finanças  | Dashboard", layout="wide", page_icon="💰")

# 2. CSS Customizado para Estética "Premium"
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    div[data-testid="stMetricValue"] { color: #00d4ff; font-weight: bold; }
    .stDataFrame { border: 1px solid #333; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

# 3. Função de Carregamento (Com Cache para Performance)
@st.cache_data
def load_data(file):
    if file is not None:
        df = pd.read_csv(file) if file.name.endswith('.csv') else pd.read_excel(file)
    else:
        # Dados de exemplo mais robustos
        df = pd.DataFrame({
            'Data': pd.to_datetime(['2026-01-01', '2026-01-02', '2026-01-10', '2026-01-15', '2026-01-20', '2026-01-25']),
            'Categoria': ['Salário', 'Aluguel', 'Lazer', 'Freelance', 'Alimentação', 'Investimento'],
            'Valor': [5000.00, 1500.00, 200.00, 1200.00, 600.00, 1000.00],
            'Tipo': ['Receita', 'Despesa', 'Despesa', 'Receita', 'Despesa', 'Despesa']
        })
    df['Data'] = pd.to_datetime(df['Data'])
    return df

# 4. Sidebar - Filtros Interativos
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1077/1077114.png", width=80)
    st.title("Controle Financeiro")
    
    arquivo = st.file_uploader("📥 Importar Transações", type=["csv", "xlsx"])
    df_raw = load_data(arquivo)

    st.divider()
    st.subheader("Filtros")
    # Filtro de Data
    min_date = df_raw['Data'].min().to_pydatetime()
    max_date = df_raw['Data'].max().to_pydatetime()
    dt_range = st.date_input("Período", [min_date, max_date])
    
    # Filtro de Categoria
    cats = st.multiselect("Categorias", options=df_raw['Categoria'].unique(), default=df_raw['Categoria'].unique())

# Aplicando Filtros
df_filtrado = df_raw[(df_raw['Categoria'].isin(cats)) & 
                     (df_raw['Data'] >= pd.to_datetime(dt_range[0])) & 
                     (df_raw['Data'] <= pd.to_datetime(dt_range[1]))]

# 5. Lógica de Negócio (Métricas)
receitas = df_filtrado[df_filtrado['Tipo'] == 'Receita']['Valor'].sum()
despesas = df_filtrado[df_filtrado['Tipo'] == 'Despesa']['Valor'].sum()
saldo = receitas - despesas
pct_gasto = (despesas / receitas) * 100 if receitas > 0 else 0

# 6. Dashboard Principal
st.title("💸 Dashboard de Inteligência Financeira")

# Linha de Métricas (KPIs)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total de Receitas", f"R$ {receitas:,.2f}")
m2.metric("Total de Despesas", f"R$ {despesas:,.2f}", delta=f"{pct_gasto:.1f}% da renda", delta_color="inverse")
m3.metric("Saldo Líquido", f"R$ {saldo:,.2f}", delta="Saudável" if saldo > 0 else "Alerta")
m4.metric("Nº de Transações", len(df_filtrado))

st.markdown("---")

# Layout de Gráficos
col_esq, col_dir = st.columns([1, 1.2])

with col_esq:
    st.subheader("🎯 Gastos por Categoria")
    fig_pizza = px.pie(df_filtrado[df_filtrado['Tipo'] == 'Despesa'], 
                       values='Valor', names='Categoria', hole=0.5,
                       color_discrete_sequence=px.colors.sequential.Tealgrn)
    fig_pizza.update_layout(showlegend=False) # Limpa o visual
    st.plotly_chart(fig_pizza, use_container_width=True)

with col_dir:
    st.subheader("📊 Evolução de Caixa")
    df_evolucao = df_filtrado.groupby(['Data', 'Tipo']).sum().reset_index()
    fig_area = px.area(df_evolucao, x='Data', y='Valor', color='Tipo',
                        line_shape="spline", 
                        color_discrete_map={'Receita': '#00d4ff', 'Despesa': '#ff4b4b'})
    st.plotly_chart(fig_area, use_container_width=True)

# 7. Tabela e Exportação
st.divider()
expander = st.expander("🔍 Ver base de dados completa e exportar")
with expander:
    st.dataframe(df_filtrado.sort_values(by='Data', ascending=False), use_container_width=True)
    csv = df_filtrado.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Baixar CSV para Excel", data=csv, file_name="financas_kainan.csv", mime="text/csv")

st.sidebar.caption(f"v2.0 | Desenvolvido por AGATHA PINHEIRO")