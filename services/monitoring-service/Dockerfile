FROM python:3.11-slim
WORKDIR /app
COPY common /app/common
COPY services/monitoring-service/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY services/monitoring-service/app /app/app
ENV PYTHONPATH=/app
EXPOSE 8008
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8008"]
