"""ASGI entry point: `uvicorn multimodalrag.main:app`."""

from multimodalrag.adapters.api.app import create_app

app = create_app()
