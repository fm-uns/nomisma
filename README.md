# Nomisma - Tablero Económico Argentina

Nomisma es una aplicación web interactiva desarrollada en Python para el seguimiento y análisis de los principales indicadores económicos de Argentina: la **Inflación (IPC)** y la cotización del **Dólar Blue**.

El objetivo principal es proporcionar una herramienta visual y funcional para entender el poder adquisitivo real y la evolución de los precios en el tiempo.

## 🚀 Características Principales

### 📊 Análisis de Inflación (IPC)
*   **Calculadora de Inflación:** Actualiza importes históricos entre dos periodos de tiempo basándose en el IPC oficial del INDEC.
*   **Serie Histórica:** Tabla detallada con variaciones mensuales, anuales e índice nominal.
*   **Visualización:** Gráficos interactivos de variación mensual y anual.

### 💵 Análisis del Dólar Blue
*   **Evolución Histórica:** Seguimiento de la cotización diaria del dólar informal.
*   **Dólar Mensual (Boxplots):** Visualización de la dispersión y volatilidad del precio dentro de cada mes.
*   **Dólar Ajustado por IPC:** Gráfico que muestra el valor del dólar en términos de poder adquisitivo actual ("pesos de hoy"), permitiendo comparaciones históricas reales.
*   **Métricas de Rango:** Filtro de fechas interactivo con cálculo automático de máximos, mínimos, promedios y medianas para el periodo seleccionado.

## 🛠️ Stack Tecnológico
*   **Framework:** [Streamlit](https://streamlit.io/) (Interfaz de usuario rápida y reactiva).
*   **Gráficos:** [Plotly](https://plotly.com/python/) (Visualizaciones interactivas).
*   **Datos:** [Pandas](https://pandas.pydata.org/) & [NumPy](https://numpy.org/).
*   **Fuentes de Datos:** INDEC y Bluelytics API.

## ⚙️ Instalación y Uso

### Requisitos Previos
*   Python 3.8 o superior.

### Configuración del Entorno
1. Clonar el repositorio.
2. Crear un entorno virtual:
   ```bash
   python -m venv venv
   ```
3. Activar el entorno virtual:
   *   Windows: `venv\Scripts\activate`
   *   Linux/macOS: `source venv/bin/activate`
4. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

### Ejecutar la Aplicación
```bash
streamlit run app.py
```

## 📂 Estructura del Proyecto
*   `app.py`: Punto de entrada principal y lógica de la interfaz.
*   `data_loader.py`: Gestión de la extracción de datos y sistema de caché (30 min).
*   `calculations.py`: Lógica de negocio y procesamiento matemático de las series.
*   `data_cache/`: Almacenamiento local de los datos para mayor resiliencia.
*   `img/`: Recursos visuales y favicons.

## 🛡️ Resiliencia de Datos
La aplicación implementa una estrategia de caché automática. Intenta obtener datos frescos cada 30 minutos; si las fuentes externas no están disponibles, utiliza la última versión guardada localmente en la carpeta `data_cache/`.
