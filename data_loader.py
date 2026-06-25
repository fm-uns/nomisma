import pandas as pd
import requests
import os
import json
from datetime import datetime

CACHE_DIR = "data_cache"
METADATA_FILE = os.path.join(CACHE_DIR, "metadata.json")

def save_metadata(source: str):
    metadata = {}
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "r") as f:
            try:
                metadata = json.load(f)
            except (json.JSONDecodeError, ValueError):
                metadata = {}
    metadata[f"last_update_{source}"] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    with open(METADATA_FILE, "w") as f:
        json.dump(metadata, f)

def get_last_update(source: str = "ipc"):
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "r") as f:
            try:
                data = json.load(f)
            except (json.JSONDecodeError, ValueError):
                return "Desconocida"
            return data.get(f"last_update_{source}", "Desconocida")
    return "Desconocida"

def is_cache_fresh(source: str):
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "r") as f:
            try:
                data = json.load(f)
            except (json.JSONDecodeError, ValueError):
                return False
            last_update_str = data.get(f"last_update_{source}")
            if last_update_str:
                try:
                    last_update = datetime.strptime(last_update_str, "%d/%m/%Y %H:%M:%S")
                    diff = datetime.now() - last_update
                    return diff.total_seconds() < 1800
                except ValueError:
                    return False
    return False

def load_ipc_data():
    url = "https://www.indec.gob.ar/ftp/cuadros/economia/serie_ipc_divisiones.csv"
    cache_path = os.path.join(CACHE_DIR, "ipc_data.csv")
    
    # Intentar usar caché si es reciente
    if is_cache_fresh("ipc") and os.path.exists(cache_path):
        df = pd.read_csv(cache_path)
        df['Periodo'] = pd.to_datetime(df['Periodo'])
        return df.sort_values('Periodo')

    try:
        df = pd.read_csv(url, encoding='latin1', sep=';')
        # Basic filtering as per IPC.ipynb
        df = df[(df['Codigo'] == '0') & (df['Region'] == 'Nacional')]
        df['Periodo'] = pd.to_datetime(df['Periodo'], format='%Y%m')
        df = df.sort_values('Periodo')

        # Clean numeric columns
        for col in ['Indice_IPC', 'v_m_IPC', 'v_i_a_IPC']:
            if col in df.columns:
                df[col] = df[col].astype(str).str.replace(',', '.', regex=True).astype(float)

        df.to_csv(cache_path, index=False)
        save_metadata("ipc")
        return df
    except Exception as e:
        print(f"Error loading IPC from web: {e}")
        if os.path.exists(cache_path):
            df = pd.read_csv(cache_path)
            df['Periodo'] = pd.to_datetime(df['Periodo'])
            return df.sort_values('Periodo')
        else:
            raise Exception("No IPC data available in cache or web.")

def load_dolar_data():
    url = "https://api.bluelytics.com.ar/v2/evolution.json"
    cache_path = os.path.join(CACHE_DIR, "dolar_data.csv")
    
    # Intentar usar caché si es reciente
    if is_cache_fresh("dolar") and os.path.exists(cache_path):
        df = pd.read_csv(cache_path)
        df['date'] = pd.to_datetime(df['date'])
        return df

    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        df = pd.DataFrame(data)
        df = df[df['source'] == 'Blue']
        df['date'] = pd.to_datetime(df['date'])

        df.to_csv(cache_path, index=False)
        save_metadata("dolar")
        return df
    except Exception as e:
        print(f"Error loading Dolar from web: {e}")
        if os.path.exists(cache_path):
            df = pd.read_csv(cache_path)
            df['date'] = pd.to_datetime(df['date'])
            return df
        else:
            raise Exception("No Dolar data available in cache or web.")
