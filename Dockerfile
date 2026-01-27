FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    POETRY_VIRTUALENVS_CREATE=false

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential \
       gcc \
       python3-dev \
       libpq-dev \
       libssl-dev \
       libffi-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . /app

RUN python manage.py collectstatic --noinput

EXPOSE 8000

ENV PORT=8000

CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn portfolio.wsgi:application --bind 0.0.0.0:${PORT} --workers 3 --threads 2 --log-level info"]
