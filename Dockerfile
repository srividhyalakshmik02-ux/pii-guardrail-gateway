FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY eval/fake_backend.py ./eval/fake_backend.py
ENV PYTHONPATH=/app/src AUDIT_LOG=/app/logs/audit.log
RUN useradd -m app && mkdir -p /app/logs && chown -R app /app
USER app
EXPOSE 8000
CMD ["uvicorn", "pii_gateway.main:app", "--host", "0.0.0.0", "--port", "8000"]
