"""The gateway role: injects model and Git credentials and meters usage. Not built yet."""

from fastapi import FastAPI

from abhiyanta_server import __version__
from abhiyanta_server.api import health


def create_gateway_app() -> FastAPI:
    app = FastAPI(title="Abhiyanta gateway", version=__version__)
    app.add_api_route("/healthz", health.live, include_in_schema=False)
    return app
