FROM python:3.11-slim

# System deps for OpenCV headless
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and model
COPY app/ ./app/
COPY brain_tumor_detector.h5 .

# Render injects PORT at runtime; default 8000 for local docker-compose
ENV PORT=8000

CMD uvicorn app.main:app --host 0.0.0.0 --port $PORT
