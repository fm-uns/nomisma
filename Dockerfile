# Use python:3.11-slim as base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install curl for healthcheck
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker cache
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# --- HACK PARA ELIMINAR EL TÍTULO "Streamlit" DURANTE LA CARGA ---
RUN python -c "import os, streamlit; \
    path = os.path.join(os.path.dirname(streamlit.__file__), 'static', 'index.html'); \
    with open(path, 'r', encoding='utf-8') as f: content = f.read(); \
    content = content.replace('<title>Streamlit</title>', '<title>Nomisma</title>'); \
    with open(path, 'w', encoding='utf-8') as f: f.write(content);"
# -----------------------------------------------------------------

# Create a non-root user and give permissions to /app
RUN useradd -m nomisma_user && chown -R nomisma_user:nomisma_user /app

# Switch to the non-root user
USER nomisma_user

# Expose Streamlit port
EXPOSE 8501

# Command to run the application
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
