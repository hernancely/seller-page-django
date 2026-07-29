# syntax=docker/dockerfile:1

# ---- Stage 1: compile Tailwind CSS ----
FROM node:26-alpine AS assets
WORKDIR /app
RUN npm install -g pnpm
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile --ignore-scripts
COPY static/src ./static/src
COPY templates ./templates
RUN pnpm run build

# ---- Stage 2: Python runtime ----
FROM python:3.14-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_DEBUG=False

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
COPY --from=assets /app/static/css/style.css ./static/css/style.css

# Placeholder values only for the build-time collectstatic pass — the real
# values come from the environment at container run time.
RUN DJANGO_SECRET_KEY=build-time-only \
    DJANGO_ALLOWED_HOSTS=localhost \
    python manage.py collectstatic --noinput

COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 8000
ENTRYPOINT ["/entrypoint.sh"]
CMD ["gunicorn", "norcargueros.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
