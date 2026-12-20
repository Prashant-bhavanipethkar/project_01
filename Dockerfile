# ---------- Aadiyogi web app (FastAPI + static frontend) ----------
FROM python:3.14-slim

# Don't write .pyc files; flush logs immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install dependencies first so this layer is cached when only code changes
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy the application code
COPY backend/ backend/
COPY frontend/ frontend/

# Run as a non-root user
RUN useradd --create-home --uid 1000 appuser
USER appuser

# Most hosts (Render, Railway, etc.) set $PORT; default to 8000 locally
ENV PORT=8000
EXPOSE 8000

# Container reports unhealthy if the API or database stops responding
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://localhost:{os.environ[\"PORT\"]}/api/health', timeout=4)"

# DATABASE_URL must be provided at runtime, e.g.:
#   docker run -e DATABASE_URL=postgresql+psycopg://user:pass@host:5432/aadiyogi_db -p 8000:8000 aadiyogi
CMD ["sh", "-c", "exec uvicorn backend.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
