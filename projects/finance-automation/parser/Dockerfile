FROM python:3.16.0a3-slim@sha256:381e4ea1a9c4be61c5b5d502a588d7392b889619c9c816ad41f8f2b28c94adbe

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY email_parser.py .
COPY fast_api.py .

RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

CMD ["uvicorn", "fast_api:app", "--host", "0.0.0.0", "--port", "8000"]