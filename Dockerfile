FROM python:3.11-slim

# Install Tesseract OCR engine + Malayalam language pack
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-mal \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend and ML artifacts
COPY backend/ ./backend/
COPY ml/ ./ml/

# Render provides the PORT environment variable automatically
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]