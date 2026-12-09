"""Initialize RabbitMQ topology for the DevOps Order Platform."""

import base64
import json
import os
import urllib.request
from urllib.parse import quote

import pika

from app.messaging import (
    ORDER_EVENTS_EXCHANGE,
    ORDER_EVENTS_QUEUE,
    ORDER_EVENTS_ROUTING_KEY,
    ORDER_EVENTS_RETRY_EXCHANGE,
    ORDER_EVENTS_RETRY_QUEUE,
    ORDER_EVENTS_RETRY_ROUTING_KEY,
    RETRY_DELAY_SECONDS,
    _connection_parameters,
)

DLX_EXCHANGE = "order.events.dlx"
DLQ_QUEUE = "order.events.dlq"
DLQ_ROUTING_KEY = "order.events.dead"

RABBITMQ_HOST = os.environ["RABBITMQ_HOST"]
RABBITMQ_USER = os.environ["RABBITMQ_USER"]
RABBITMQ_PASSWORD = os.environ["RABBITMQ_PASSWORD"]
RABBITMQ_VHOST = os.environ.get("RABBITMQ_VHOST", "/")
MANAGEMENT_PORT = int(os.getenv("RABBITMQ_MANAGEMENT_PORT", "15672"))


def configure_policy(name, pattern, definition):
    """Create or update a RabbitMQ policy."""

    credentials = base64.b64encode(
        f"{RABBITMQ_USER}:{RABBITMQ_PASSWORD}".encode()
    ).decode()

    vhost = quote(RABBITMQ_VHOST, safe="")
    policy_name = quote(name, safe="")

    url = (
        f"http://{RABBITMQ_HOST}:{MANAGEMENT_PORT}"
        f"/api/policies/{vhost}/{policy_name}"
    )

    payload = {
        "pattern": pattern,
        "definition": definition,
        "priority": 10,
        "apply-to": "queues",
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Basic {credentials}",
            "Content-Type": "application/json",
        },
        method="PUT",
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        print(
            f"Policy configured: {name} "
            f"(HTTP {response.status})"
        )


def initialize_topology():
    """Declare durable exchanges, queues and bindings."""

    connection = pika.BlockingConnection(
        _connection_parameters()
    )

    try:
        channel = connection.channel()

        exchanges = (
            (ORDER_EVENTS_EXCHANGE, "topic"),
            (ORDER_EVENTS_RETRY_EXCHANGE, "direct"),
            (DLX_EXCHANGE, "direct"),
        )

        for exchange, exchange_type in exchanges:
            channel.exchange_declare(
                exchange=exchange,
                exchange_type=exchange_type,
                durable=True,
            )
            print(f"Exchange declared: {exchange}")

        queues = (
            ORDER_EVENTS_QUEUE,
            ORDER_EVENTS_RETRY_QUEUE,
            DLQ_QUEUE,
        )

        for queue in queues:
            channel.queue_declare(
                queue=queue,
                durable=True,
                auto_delete=False,
                arguments={"x-queue-type": "classic"},
            )
            print(f"Queue declared: {queue}")

        bindings = (
            (
                ORDER_EVENTS_EXCHANGE,
                ORDER_EVENTS_QUEUE,
                ORDER_EVENTS_ROUTING_KEY,
            ),
            (
                ORDER_EVENTS_RETRY_EXCHANGE,
                ORDER_EVENTS_RETRY_QUEUE,
                ORDER_EVENTS_RETRY_ROUTING_KEY,
            ),
            (
                DLX_EXCHANGE,
                DLQ_QUEUE,
                DLQ_ROUTING_KEY,
            ),
        )

        for exchange, queue, routing_key in bindings:
            channel.queue_bind(
                exchange=exchange,
                queue=queue,
                routing_key=routing_key,
            )
            print(
                f"Binding configured: {exchange} "
                f"-> {queue} [{routing_key}]"
            )

    finally:
        if connection.is_open:
            connection.close()


def main():
    print("Starting RabbitMQ topology initialization")

    configure_policy(
        name="order-events-retry",
        pattern=r"^order\.events\.retry\.queue$",
        definition={
            "dead-letter-exchange": ORDER_EVENTS_EXCHANGE,
            "dead-letter-routing-key": ORDER_EVENTS_ROUTING_KEY,
            "message-ttl": RETRY_DELAY_SECONDS * 1000,
        },
    )

    configure_policy(
        name="order-events-dlx",
        pattern=r"^order\.events\.queue$",
        definition={
            "dead-letter-exchange": DLX_EXCHANGE,
            "dead-letter-routing-key": DLQ_ROUTING_KEY,
        },
    )

    initialize_topology()

    print("RabbitMQ topology initialization completed successfully")


if __name__ == "__main__":
    main()
