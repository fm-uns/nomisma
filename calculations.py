import pandas as pd
import numpy as np

def calculate_inflation_calc(amount, start_date, end_date, ipc_df):
    """
    Calcula el importe actualizado por inflación.
    """
    ipc_df = ipc_df.sort_values('Periodo')
    start_val = ipc_df[ipc_df['Periodo'] <= start_date].iloc[-1]['Indice_IPC']
    end_val = ipc_df[ipc_df['Periodo'] <= end_date].iloc[-1]['Indice_IPC']
    
    inflation_pct = (end_val / start_val - 1) * 100
    updated_amount = amount * (end_val / start_val)
    
    return updated_amount, inflation_pct

def process_ipc_series(df):
    """
    Procesa la serie IPC para mostrar en tabla y gráficos.
    Calcula Variación Acumulada.
    """
    df = df.sort_values('Periodo', ascending=False).copy()
    
    # Calcular Variación Acumulada del año (desde el último diciembre)
    df['Year'] = df['Periodo'].dt.year
    df = df.sort_values('Periodo')
    
    # Acumulada año actual: producto de (1 + v_m/100) desde enero
    def calc_acum(group):
        return (1 + group['v_m_IPC'] / 100).cumprod() - 1
    
    df['v_a_IPC'] = df.groupby('Year', group_keys=False).apply(calc_acum) * 100
    
    return df.sort_values('Periodo', ascending=False)

def process_dolar_ipc_adjustment(dolar_df, ipc_df):
    """
    Ajusta el valor del dólar blue por IPC.
    Incluye periodos posteriores al último IPC disponible usando el último índice conocido.
    """
    dolar_df = dolar_df.copy()
    dolar_df['periodo'] = dolar_df['date'].dt.to_period('M').dt.to_timestamp()
    
    ipc_sorted = ipc_df.sort_values('Periodo')
    latest_ipc_val = ipc_sorted.iloc[-1]['Indice_IPC']
    ipc_subset = ipc_sorted[['Periodo', 'Indice_IPC']].rename(columns={'Periodo': 'periodo', 'Indice_IPC': 'ipc'})
    
    merged = pd.merge(dolar_df, ipc_subset, on='periodo', how='left')
    
    # Para periodos sin IPC (ej. el mes actual), usamos el último IPC disponible como referencia 1:1
    merged['ipc'] = merged['ipc'].fillna(latest_ipc_val)
    
    # Coeficiente de ajuste: IPC_ultimo / IPC_periodo
    merged['coeficiente_ajuste'] = latest_ipc_val / merged['ipc']
    
    merged['value_sell_adjusted'] = merged['value_sell'] * merged['coeficiente_ajuste']
    merged['value_buy_adjusted'] = merged['value_buy'] * merged['coeficiente_ajuste']
    
    return merged
