FROM apache/spark-py:v3.5.5

USER 0
WORKDIR /opt/adpulse
COPY spark ./spark
COPY data-generator ./data-generator
COPY data-lake ./data-lake

ENV PYTHONUNBUFFERED=1
USER 185
