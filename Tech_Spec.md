# Technical Specifications

## Stack Tecnológico
- **Lenguaje:** Python 3.x
- **Framework Web:** Streamlit (Mobile First, uso de `st.columns` responsivas).
- **Librería de Gráficos:** Plotly (deben ser interactivos con tooltips detallados en hover).
- **Manipulación de Datos:** Pandas.
- **Entorno:** `venv` (exclusivo, se debe generar un `requirements.txt`).

## Estrategia de Datos y Caché (Resiliencia)
1. **Extracción:** La aplicación debe intentar obtener los datos en tiempo real de las mismas URLs/APIs utilizadas en el notebook `IPC.ipynb`.
2. **Almacenamiento Local (Caché):** Cada vez que la extracción es exitosa, los DataFrames resultantes deben guardarse en formato CSV o Parquet en una carpeta llamada `data_cache/`. Esta carpeta NO debe ser expuesta en la web.
3. **Fallback:** Si la petición HTTP a la fuente original falla (timeout, error 500, desconexión), la aplicación debe capturar la excepción de forma silenciosa y cargar la última versión disponible en la carpeta `data_cache/`.
4. **Metadatos:** Almacenar en un pequeño archivo `metadata.json` dentro de `data_cache/` la fecha de la última actualización exitosa para mostrarla en el footer de la UI.

## Restricciones
- No utilizar componentes o librerías que no sean compatibles de forma nativa con Streamlit y Plotly.
- El código debe estar modularizado: separar la lógica de extracción de datos (`data_loader.py`), lógica de negocio/matemática (`calculations.py`), y la interfaz (`app.py`).
- Dockerización: EXCLUIDA de esta fase. No generar `Dockerfile` ni `docker-compose.yml`. Será solicitada posteriormente.