# ==============================================================================
# Multi-stage Dockerfile for Cross-Modal Attention Analytics Platform
# Stage 1: Build React Production Frontend
# Stage 2: Python FastAPI Backend & Model Serving
# ==============================================================================

# Stage 1: Node.js build for Vite React SPA
FROM node:18-alpine AS frontend-builder
WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm install

COPY frontend/ ./
RUN npm run build

# Stage 2: Python runtime environment
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application backend code and dataset
COPY src/ ./src/
COPY dataset/ ./dataset/
COPY server.py .
COPY create_graphical_analyzer.py .
COPY generate_test_datasets.py .

# Copy built frontend from Stage 1 into frontend/dist
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

# Create uploads directory
RUN mkdir -p uploads

EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:8000/api/health || exit 1

# Start production server
CMD ["python", "server.py"]
