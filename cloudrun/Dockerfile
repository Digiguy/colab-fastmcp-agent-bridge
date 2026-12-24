FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

RUN useradd --create-home --shell /usr/sbin/nologin appuser

WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY server.py /app/server.py
RUN mkdir -p /app/workspace /app/output && chown -R appuser:appuser /app

USER appuser
EXPOSE 8080

ENTRYPOINT ["python", "server.py"]
