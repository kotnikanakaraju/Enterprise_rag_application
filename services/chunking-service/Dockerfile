FROM python:3.11-slim
WORKDIR /app
COPY common /app/common
COPY services/chunking-service/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY services/chunking-service/app /app/app
ENV PYTHONPATH=/app
EXPOSE 8003
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"]
