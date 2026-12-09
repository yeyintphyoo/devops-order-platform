#!/usr/bin/env bash

set -Eeuo pipefail

SECRET_DIR="${ORDER_SECRET_DIR:-$HOME/devops-workspace/secrets/order-platform}"

NAMESPACE="order-platform"
EXPECTED_CONTEXT="kubernetes-admin@devops-order-platform"

CURRENT_CONTEXT="$(kubectl config current-context)"

if [[ "$CURRENT_CONTEXT" != "$EXPECTED_CONTEXT" ]]; then
    echo "ERROR: Unexpected Kubernetes context: $CURRENT_CONTEXT"
    exit 1
fi

kubectl get namespace "$NAMESPACE" > /dev/null

for file in postgres rabbitmq redis application outbox-exporter; do
    if [[ ! -s "$SECRET_DIR/.env.$file" ]]; then
        echo "ERROR: Missing credential file: .env.$file"
        exit 1
    fi
done

apply_secret() {
    local name="$1"
    local file="$2"

    kubectl create secret generic "$name" \
        --namespace="$NAMESPACE" \
        --from-env-file="$SECRET_DIR/$file" \
        --dry-run=client \
        -o yaml |
        kubectl apply --server-side \
            --field-manager=order-platform-secrets \
            -f -
}

apply_secret postgres-secret .env.postgres
apply_secret rabbitmq-secret .env.rabbitmq
apply_secret redis-secret .env.redis
apply_secret application-secret .env.application
apply_secret outbox-exporter-secret .env.outbox-exporter

echo "Kubernetes Secrets deployed successfully."
