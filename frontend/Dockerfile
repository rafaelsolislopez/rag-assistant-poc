FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY main.py .

EXPOSE 8501

ENV API_URL=http://api:8000

CMD ["streamlit", "run", "main.py", "--server.port=8501", "--server.address=0.0.0.0"]