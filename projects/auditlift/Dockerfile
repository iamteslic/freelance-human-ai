FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLCONFIGDIR=/tmp/mpl \
    HOME=/tmp

RUN apt-get update && apt-get install -y --no-install-recommends \
    libreoffice-writer \
    fonts-lato \
    fonts-dejavu \
    poppler-utils \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY auditlift ./auditlift
COPY landing ./landing
COPY samples ./samples
COPY brand.json ./brand.json

RUN mkdir -p /app/reports /app/leads /app/samples \
    && useradd -m -u 10001 audit \
    && chown -R audit:audit /app
USER audit

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD curl -fsS http://127.0.0.1:8080/health || exit 1

CMD ["python", "-m", "auditlift", "serve", "--host", "0.0.0.0", "--port", "8080", "--out", "reports"]
