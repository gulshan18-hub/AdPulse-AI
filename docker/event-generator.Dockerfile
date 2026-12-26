FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY data-generator ./data-generator
COPY kafka ./kafka

CMD ["python", "kafka/producer.py", "--bootstrap-servers", "kafka:9092"]
