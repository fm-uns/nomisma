# Product Requirements Document (PRD) - Proyecto Nomisma (Tablero Económico)

## Objetivo
Crear una aplicación web interactiva en Python que muestre indicadores económicos (Inflación y Dólar Blue) de Argentina. Debe tener un diseño "Mobile First" pero renderizarse correctamente en escritorio.

## Estructura de la Interfaz de Usuario (UI)
La aplicación se divide en dos bloques principales y un pie de página.

### Bloque 1: INFLACIÓN
1. **Calculadora de inflación:** - Inputs: Importe inicial, Mes/Año de origen, Mes/Año de destino.
   - Outputs: Importe actualizado y porcentaje de inflación del período.
2. **Tabla de Serie de inflación:**
   - Orden: Fecha decreciente (más reciente a más antiguo).
   - Columnas: Período (Mes - Año), Valor IPC, Var. Mensual, Var. Anual, Var. Acumulada.
   - Funcionalidad: Permitir ampliar/colapsar el período visible.
3. **Gráficos:**
   - Gráfico de Variación Mensual (interactivo).
   - Gráfico de Variación Anual (interactivo).

### Bloque 2: DÓLAR (BLUE)
1. **Tabla de Serie:**
   - Columnas: Fecha (DD/MM/YYYY), Valor de compra, Valor de venta.
   - Funcionalidad: Permitir ampliar/colapsar el período visible.
2. **Gráficos:**
   - Gráfico de línea con la evolución histórica.
   - Gráfico "Dólar blue mensual" (Agrupador de boxplots).
   - Gráfico "Dólar blue mensual ajustado por IPC" (Boxplots ajustados).
3. **Caja explicativa:**
   - Un contenedor independiente (ej. `st.info` o `st.expander`) que explique cómo leer un boxplot y la metodología matemática utilizada.

### Pie de Página
- Un bloque sutil (texto en gris, tamaño pequeño) que indique la fecha y hora exacta de la última lectura exitosa de las series de datos.

## Fuentes de Referencia
El comportamiento de los cálculos y las fuentes de origen deben ser extraídas mediante ingeniería inversa del archivo `IPC.ipynb` adjunto en el proyecto.