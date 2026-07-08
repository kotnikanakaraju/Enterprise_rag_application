FROM python:3.11-slim
WORKDIR /app
COPY common /app/common
COPY services/ingestion-service/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY services/ingestion-service/app /app/app
ENV PYTHONPATH=/app
RUN mkdir -p /data/uploads
EXPOSE 8002
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]
