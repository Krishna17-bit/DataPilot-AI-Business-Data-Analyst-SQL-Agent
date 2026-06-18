FROM python:3.10-slim

# Install system dependencies needed for compiling wheels if necessary
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency manifest first for Docker layer caching
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

# Expose ports for both Streamlit and FastAPI services
EXPOSE 8501
EXPOSE 8000

# Default command launches the Streamlit frontend interface
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
