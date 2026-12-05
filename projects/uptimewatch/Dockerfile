FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY uptimewatch ./uptimewatch
RUN mkdir -p /app/reports
EXPOSE 8091
CMD ["python", "-m", "uptimewatch", "serve", "--host", "0.0.0.0", "--port", "8091", "--db", "uptime.db"]
