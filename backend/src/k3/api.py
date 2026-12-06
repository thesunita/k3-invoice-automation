"""HTTP API. For now only a health check; pipeline endpoints arrive in later PRs."""

from fastapi import FastAPI
from pydantic import BaseModel

from k3 import __version__
from k3.config import get_settings

app = FastAPI(title="K3 Invoice Automation", version=__version__)


class Health(BaseModel):
    status: str
    version: str
    env: str


@app.get("/health")
def health() -> Health:
    return Health(status="ok", version=__version__, env=get_settings().env)
