import logging
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import structlog
from dishka_faststream import FastStreamProvider, setup_dishka
from faststream import ContextRepo
from faststream.asgi import AsgiFastStream, AsgiResponse, get
from faststream.kafka import KafkaBroker
from faststream.kafka.prometheus import KafkaPrometheusMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, generate_latest, multiprocess

from app.auth.consumers import user as auth_user
from app.core.configs.app import app_config
from app.core.di.container import create_container
from app.core.exceptions import MetricPathError
from app.core.log.init import configure_logging
from app.core.message_brokers.base import BaseMessageBroker

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(context: ContextRepo) -> AsyncGenerator[None]:
    logger.info("Starting FastStream")
    container = context.get("container__")
    message_broker: BaseMessageBroker = await container.get(BaseMessageBroker)
    await message_broker.start()

    yield

    await message_broker.close()


def setup_router(broker: KafkaBroker) -> None:
    broker.include_router(auth_user.router)

@get
async def metrics(scope) -> AsgiResponse: # noqa: ARG001
    path = os.environ.get("PROMETHEUS_MULTIPROC_DIR")

    if path is None:
        raise MetricPathError

    registry = CollectorRegistry()
    multiprocess.MultiProcessCollector(registry, path=path)

    return AsgiResponse(
        generate_latest(registry),
        status_code=200,
        headers={"Content-Type": CONTENT_TYPE_LATEST},
    )


def init_app() -> AsgiFastStream:
    configure_logging()
    registry = CollectorRegistry()
    log = structlog.get_logger("main")
    broker = KafkaBroker(
        app_config.BROKER_URL,
        client_id=app_config.CLIENT_ID,
        middlewares=(
            KafkaPrometheusMiddleware(registry=registry, app_name="main"),
        ),
        logger=log
    )
    app = AsgiFastStream(
        broker,
        lifespan=lifespan,
        asgi_routes=[
            ("/metrics", metrics),
        ],
        logger=log
    )

    setup_router(broker)
    container = create_container(FastStreamProvider())
    app.context.set_global("container__", container)

    setup_dishka(container=container, broker=broker, auto_inject=True)

    logger.info("Init app FastStream")
    return app


app = init_app()
