FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    dnsutils whois libreoffice-writer fonts-lato fonts-dejavu poppler-utils curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY mailhealth ./mailhealth
COPY samples ./samples
RUN mkdir -p /app/reports
EXPOSE 8090
HEALTHCHECK --interval=30s --timeout=5s CMD curl -fsS http://127.0.0.1:8090/health || exit 1
CMD ["python", "-m", "mailhealth", "serve", "--host", "0.0.0.0", "--port", "8090", "--out", "reports"]
