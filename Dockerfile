FROM python:3.14-slim as builder

WORKDIR /usr/src/app

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir pip-tools

ENV PATH="/home/django-user/.local/bin:${PATH}"

COPY requirements.txt .

RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.14-slim
WORKDIR /app

RUN apt-get update && apt-get install -y libpq-dev && rm -rf /var/lib/apt/lists/*

COPY --from=builder /usr/src/app/requirements.txt ./requirements.txt
COPY --from=builder /install /usr/local
COPY . .

RUN useradd -m django-user && chown -R django-user /app
USER django-user

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "myproject.wsgi:application"]