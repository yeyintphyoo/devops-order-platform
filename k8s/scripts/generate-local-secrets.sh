#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

SECRET_DIR="${ORDER_SECRET_DIR:-$HOME/devops-workspace/secrets/order-platform}"

mkdir -p "$SECRET_DIR"
chmod 700 "$SECRET_DIR"

# Prevent accidental credential regeneration.
for file in postgres rabbitmq redis application outbox-exporter; do
    if [[ -e "$SECRET_DIR/.env.$file" ]]; then
        echo "ERROR: Credential file already exists: .env.$file"
        echo "Refusing to overwrite existing credentials."
        exit 1
    fi
done

POSTGRES_DB="orders_db"
POSTGRES_USER="orders_user"
POSTGRES_PASSWORD="$(openssl rand -hex 32)"

RABBITMQ_USER="orders_mq_user"
RABBITMQ_PASSWORD="$(openssl rand -hex 32)"

REDIS_PASSWORD="$(openssl rand -hex 32)"

DATABASE_URL="postgresql+psycopg://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/${POSTGRES_DB}"

REDIS_URL="redis://:${REDIS_PASSWORD}@redis:6379/0"

cat > "$SECRET_DIR/.env.postgres" <<ENV
POSTGRES_USER=${POSTGRES_USER}
POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
ENV

cat > "$SECRET_DIR/.env.rabbitmq" <<ENV
RABBITMQ_DEFAULT_USER=${RABBITMQ_USER}
RABBITMQ_DEFAULT_PASS=${RABBITMQ_PASSWORD}
ENV

cat > "$SECRET_DIR/.env.redis" <<ENV
REDIS_PASSWORD=${REDIS_PASSWORD}
ENV

cat > "$SECRET_DIR/.env.application" <<ENV
DATABASE_URL=${DATABASE_URL}
RABBITMQ_USER=${RABBITMQ_USER}
RABBITMQ_PASSWORD=${RABBITMQ_PASSWORD}
REDIS_URL=${REDIS_URL}
ENV

cat > "$SECRET_DIR/.env.outbox-exporter" <<ENV
DATABASE_URL=${DATABASE_URL}
ENV

chmod 600 "$SECRET_DIR"/.env.*

echo "Credential generation completed successfully."
echo "Location: $SECRET_DIR"
echo "No credential values displayed."
