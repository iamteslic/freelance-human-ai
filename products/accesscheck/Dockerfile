FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    libreoffice-writer fonts-lato fonts-dejavu poppler-utils && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY auditlift ./auditlift
COPY accesscheck ./accesscheck
RUN mkdir -p /app/reports
CMD ["python", "-m", "accesscheck", "check", "https://example.com"]
