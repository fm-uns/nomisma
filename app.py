import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import base64
from data_loader import load_ipc_data, load_dolar_data, get_last_update
from calculations import calculate_inflation_calc, process_ipc_series, process_dolar_ipc_adjustment
from datetime import datetime

# Configuración de página
st.set_page_config(
    page_title="Nomisma - Monitor de dólar e inflación", 
    layout="wide",
    page_icon="img/favicon/favicon.ico"
)

# Mapeos de meses en español
MONTHS_ES = {
    1: 'Ene', 2: 'Feb', 3: 'Mar', 4: 'Abr', 5: 'May', 6: 'Jun',
    7: 'Jul', 8: 'Ago', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dic'
}
MONTHS_FULL_ES = {
    1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril', 5: 'Mayo', 6: 'Junio',
    7: 'Julio', 8: 'Agosto', 9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
}

def format_currency(val):
    if pd.isna(val): return "-"
    return f"$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

# CSS personalizado
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .main {
        padding: 1rem;
    }
    .footer {
        font-size: 0.8rem;
        color: grey;
        text-align: center;
        margin-top: 2rem;
    }
    [data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
    }
    .metric-container {
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-dolar {
        background-color: #d1e7dd;
        color: #0f5132;
        border: 1px solid #badbcc;
    }
    .metric-ipc {
        background-color: #cfe2ff;
        color: #084298;
        border: 1px solid #b6d4fe;
    }
    .centered-logo-container {
        display: flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 2rem;
        width: 100%;
    }
    .methodology-box {
        padding: 1.5rem;
        background-color: #f1f3f5;
        border-left: 5px solid #adb5bd;
        border-radius: 0.3rem;
        margin-top: 1rem;
        color: #495057;
        font-size: 0.95rem;
    }
    </style>
    """, unsafe_allow_html=True)

# Logo centrado con límite de altura 125px
try:
    logo_base64 = get_base64_of_bin_file("img/logo.png")
    st.markdown(
        f'<div class="centered-logo-container"><img src="data:image/png;base64,{logo_base64}" style="height: 125px;"></div>', 
        unsafe_allow_html=True
    )
except Exception:
    st.title("Nomisma")

# Carga de datos
try:
    with st.spinner('Cargando datos...'):
        ipc_df = load_ipc_data()
        dolar_df = load_dolar_data()
        last_update = get_last_update()
except Exception as e:
    st.error(f"Error crítico cargando datos: Se produjo un error al intentar obtener la información. Por favor, intente más tarde. ({e})")
    st.stop()

# --- MÉTRICAS DESTACADAS ---
col_m1, col_m2 = st.columns(2)

with col_m1:
    last_dolar = dolar_df.sort_values('date').iloc[-1]
    st.markdown(f"""
        <div class="metric-container metric-dolar">
            <div style="font-size: 0.9rem; font-weight: bold;">DÓLAR BLUE</div>
            <div style="font-size: 2.2rem; font-weight: 800; margin: 0.3rem 0;">{format_currency(last_dolar['value_sell'])}</div>
            <div style="font-size: 0.8rem;">{last_dolar['date'].strftime('%d/%m/%Y')}</div>
        </div>
    """, unsafe_allow_html=True)

with col_m2:
    last_ipc = ipc_df.sort_values('Periodo').iloc[-1]
    st.markdown(f"""
        <div class="metric-container metric-ipc">
            <div style="font-size: 0.9rem; font-weight: bold;">ÚLTIMO DATO DE INFLACIÓN</div>
            <div style="font-size: 2.2rem; font-weight: 800; margin: 0.3rem 0;">{last_ipc['v_m_IPC']:.1f}%</div>
            <div style="font-size: 0.8rem;">{MONTHS_FULL_ES[last_ipc['Periodo'].month]} {last_ipc['Periodo'].year}</div>
        </div>
    """, unsafe_allow_html=True)

# --- BLOQUE 1: INFLACIÓN ---
st.header("📊 INFLACIÓN (IPC)")

# 1. Calculadora de Inflación
st.subheader("🧮 Calculadora de Inflación")
with st.container():
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        amount = st.number_input("Importe inicial ($)", min_value=0.0, value=1000.0, step=1000.0)
    with col2:
        ipc_sorted = ipc_df.sort_values('Periodo')
        period_options = ipc_sorted['Periodo'].apply(lambda x: f"{MONTHS_ES[x.month]} {x.year}").unique()
        period_map = {p: d for p, d in zip(period_options, ipc_sorted['Periodo'].unique())}
        start_idx = max(0, len(period_options) - 13)
        start_period = st.selectbox("Mes/Año Origen", options=period_options, index=start_idx)
    with col3:
        end_idx = len(period_options) - 1
        end_period = st.selectbox("Mes/Año Destino", options=period_options, index=end_idx)

    if st.button("Calcular"):
        updated_amount, inflation_pct = calculate_inflation_calc(amount, period_map[start_period], period_map[end_period], ipc_df)
        st.success(f"**Importe actualizado:** {format_currency(updated_amount)}")
        st.info(f"**Inflación acumulada en el período:** {inflation_pct:.2f}%")

# 2. Tabla de Serie de Inflación
st.subheader("📈 Serie Histórica IPC")
processed_ipc = process_ipc_series(ipc_df)
show_all_ipc = st.checkbox("Mostrar toda la serie", value=False)
display_ipc = processed_ipc if show_all_ipc else processed_ipc.head(12)

# Formatear tabla
display_ipc_fmt = display_ipc.copy()
display_ipc_fmt['Periodo'] = display_ipc_fmt['Periodo'].apply(lambda x: f"{MONTHS_FULL_ES[x.month]} {x.year}")
display_ipc_fmt = display_ipc_fmt.rename(columns={
    'Indice_IPC': 'Valor IPC',
    'v_m_IPC': 'Var. Mensual (%)',
    'v_i_a_IPC': 'Var. Anual (%)'
})

# Mostrar tabla con columna Valor IPC al final
st.dataframe(
    display_ipc_fmt[['Periodo', 'Var. Mensual (%)', 'Var. Anual (%)', 'Valor IPC']], 
    hide_index=True, 
    use_container_width=True,
    column_config={
        "Valor IPC": st.column_config.NumberColumn(format="%.2f"),
        "Var. Mensual (%)": st.column_config.NumberColumn(format="%.2f%%"),
        "Var. Anual (%)": st.column_config.NumberColumn(format="%.2f%%")
    }
)

# 3. Gráficos de Inflación
col_g1, col_g2 = st.columns(2)
with col_g1:
    fig_mensual = px.line(processed_ipc, x='Periodo', y='v_m_IPC', title='Variación Mensual (%)', labels={'v_m_IPC': '%'}, color_discrete_sequence=['#0d6efd'])
    fig_mensual.update_layout(xaxis=dict(nticks=20), yaxis=dict(nticks=10))
    st.plotly_chart(fig_mensual, use_container_width=True)
with col_g2:
    fig_anual = px.line(processed_ipc, x='Periodo', y='v_i_a_IPC', title='Variación Anual (%)', labels={'v_i_a_IPC': '%'}, color_discrete_sequence=['#0d6efd'])
    fig_anual.update_layout(xaxis=dict(nticks=20), yaxis=dict(nticks=10))
    st.plotly_chart(fig_anual, use_container_width=True)

# --- BLOQUE 2: DÓLAR ---
st.header("💵 DÓLAR (BLUE)")

# Filtrar dólar: desde el primer IPC hasta el final de los datos de dólar
min_ipc_date = ipc_df['Periodo'].min()
dolar_df_filtered = dolar_df[dolar_df['date'] >= min_ipc_date].copy()

# 1. Tabla de Serie Dólar
st.subheader("📊 Evolución Dólar Blue")
show_all_dolar = st.checkbox("Mostrar toda la serie dólar", value=False)
dolar_display = dolar_df_filtered.sort_values('date', ascending=False)
dolar_table = dolar_display if show_all_dolar else dolar_display.head(15)

dolar_table_fmt = dolar_table.copy()
dolar_table_fmt['date_fmt'] = dolar_table_fmt['date'].dt.strftime('%d/%m/%Y')
dolar_table_fmt['value_buy_fmt'] = dolar_table_fmt['value_buy'].apply(format_currency)
dolar_table_fmt['value_sell_fmt'] = dolar_table_fmt['value_sell'].apply(format_currency)

st.dataframe(
    dolar_table_fmt[['date_fmt', 'value_buy_fmt', 'value_sell_fmt']].rename(columns={
        'date_fmt': 'Fecha',
        'value_buy_fmt': 'Compra',
        'value_sell_fmt': 'Venta'
    }), 
    hide_index=True, 
    use_container_width=True
)

# 2. Gráficos Dólar
st.subheader("📉 Gráficos Dólar Blue")

# Evolución histórica (línea) - Solo venta, sin leyenda
fig_dolar_line = px.line(dolar_df_filtered, x='date', y='value_sell', title='Evolución Histórica', labels={'value_sell': 'Pesos'}, color_discrete_sequence=['#198754'])
fig_dolar_line.update_layout(showlegend=False, xaxis=dict(nticks=20), yaxis=dict(nticks=10))
st.plotly_chart(fig_dolar_line, use_container_width=True)

# Dólar mensual (Boxplots)
dolar_df_filtered['periodo'] = dolar_df_filtered['date'].dt.to_period('M').dt.to_timestamp()
fig_box_nominal = px.box(dolar_df_filtered, x='periodo', y='value_sell', title='Dólar Blue Mensual (Nominal)', labels={'value_sell': 'Pesos'}, color_discrete_sequence=['#198754'])
fig_box_nominal.update_layout(xaxis=dict(nticks=20), yaxis=dict(nticks=10))
st.plotly_chart(fig_box_nominal, use_container_width=True)

# Dólar mensual ajustado por IPC
st.subheader("💸 Dólar Blue ajustado por IPC")

# Selector de rango de fechas con formato DD/MM/YYYY
adjusted_dolar_base = process_dolar_ipc_adjustment(dolar_df_filtered, ipc_df).dropna(subset=['value_sell_adjusted'])
min_date = adjusted_dolar_base['date'].min().date()
max_date = adjusted_dolar_base['date'].max().date()

col_r1, col_r2 = st.columns(2)
with col_r1:
    date_range = st.date_input(
        "Rango de fechas para el ajuste", 
        value=(min_date, max_date), 
        min_value=min_date, 
        max_value=max_date,
        format="DD/MM/YYYY"
    )

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_r, end_r = date_range
    mask = (adjusted_dolar_base['date'].dt.date >= start_r) & (adjusted_dolar_base['date'].dt.date <= end_r)
    adjusted_dolar = adjusted_dolar_base.loc[mask]
else:
    adjusted_dolar = adjusted_dolar_base

# Métricas del rango
if not adjusted_dolar.empty:
    m_max = adjusted_dolar['value_sell_adjusted'].max()
    m_max_date = adjusted_dolar.loc[adjusted_dolar['value_sell_adjusted'].idxmax(), 'date']
    m_min = adjusted_dolar['value_sell_adjusted'].min()
    m_min_date = adjusted_dolar.loc[adjusted_dolar['value_sell_adjusted'].idxmin(), 'date']
    m_avg = adjusted_dolar['value_sell_adjusted'].mean()
    m_med = adjusted_dolar['value_sell_adjusted'].median()

    col_st1, col_st2, col_st3, col_st4 = st.columns(4)
    col_st1.metric("Máximo", format_currency(m_max), help=f"Fecha: {m_max_date.strftime('%d/%m/%Y')}")
    col_st2.metric("Mínimo", format_currency(m_min), help=f"Fecha: {m_min_date.strftime('%d/%m/%Y')}")
    col_st3.metric("Promedio", format_currency(m_avg))
    col_st4.metric("Mediana", format_currency(m_med))

    # Gráfico con línea de promedio
    fig_box_adjusted = px.box(adjusted_dolar, x='periodo', y='value_sell_adjusted', title='Dólar Blue Mensual Ajustado por IPC', labels={'value_sell_adjusted': 'Pesos a hoy'}, color_discrete_sequence=['#198754'])
    fig_box_adjusted.add_hline(y=m_avg, line_dash="dash", line_color="red", annotation_text=f"Promedio: {m_avg:.0f}", annotation_position="top left")
    fig_box_adjusted.update_layout(xaxis=dict(nticks=20), yaxis=dict(nticks=10))
    st.plotly_chart(fig_box_adjusted, use_container_width=True)

# 3. Bloque Metodología y Lectura (Gris)
st.markdown("""
<div class="methodology-box">
    <strong>Metodología y Lectura:</strong><br>
    • <strong>Boxplots:</strong> Cada caja representa la dispersión del precio del dólar en el mes. La línea central es la mediana, y los extremos de la caja son los cuartiles 1 y 3.<br>
    • <strong>Ajuste por IPC:</strong> Los valores históricos de la cotización del dólar se multiplican por el coeficiente de inflación acumulado desde esa fecha hasta el dato más reciente disponible de INDEC, permitiendo traer al presente cotizaciones anteriores de la moneda.<br>
    • <strong>Línea Roja:</strong> Representa el promedio de todos los valores de dólar blue diarios ajustados por IPCen el rango seleccionado.
</div>
""", unsafe_allow_html=True)

# Pie de página
st.markdown(f"""
<div class="footer">
Última lectura de datos: {last_update}
</div>
""", unsafe_allow_html=True)
