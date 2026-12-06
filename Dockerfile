FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir uv==0.13.6

COPY . .
RUN uv sync --locked --no-dev

EXPOSE 8000

CMD ["sh", "-c", "uv run --no-sync python manage.py migrate && uv run --no-sync python manage.py carregar_dados_iniciais && uv run --no-sync python manage.py runserver 0.0.0.0:8000"]
