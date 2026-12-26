# ui/client.py – HOW THE INTERFACE TALKS TO THE API.
# Two modes, same interface (status_code + json()):
#   http     – a separate API server (python -m fastapi dev api.py), as in the course project;
#   embedded – the API runs inside the Streamlit process (FastAPI TestClient). Used for the online
#              demo, where only one process is allowed. Data and model are prepared on first start.
# API_MODE=auto (default) tries the server first and falls back to embedded.
import logging
import os

import requests
import streamlit as st

from prepare import LOG_FILE, LOG_FORMAT

API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000")
API_MODE = os.environ.get("API_MODE", "auto")          # auto | http | embedded
TIMEOUT = 5                                            # seconds

log = logging.getLogger("ui")
if not log.handlers:                                   # Streamlit reruns the script: add the handler once
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    log.addHandler(handler)
    log.setLevel(logging.INFO)


class ApiDown(Exception):
    """The API server is not running or does not answer."""


class HttpClient:
    mode = "http"

    def request(self, method, path, **kwargs):
        try:
            return requests.request(method, API_URL + path, timeout=TIMEOUT, **kwargs)
        except requests.exceptions.RequestException as exc:
            log.error("API unavailable: %s %s – %s", method, path, exc)
            raise ApiDown() from exc


class EmbeddedClient:
    mode = "embedded"

    def __init__(self):
        import api                                     # imported only in this mode
        import prepare
        import train_model
        from fastapi.testclient import TestClient

        if not prepare.DB_FILE.exists():
            prepare.main()
        if not train_model.MODEL_FILE.exists():
            train_model.main()
        self._client = TestClient(api.api)

    def request(self, method, path, **kwargs):
        return self._client.request(method, path, **kwargs)


def _server_is_up():
    try:
        return requests.get(API_URL + "/api/health", timeout=1).status_code == 200
    except requests.exceptions.RequestException:
        return False


@st.cache_resource(show_spinner=False)
def get_client():
    """One client per server process: decided once, reused on every rerun."""
    if API_MODE == "http" or (API_MODE == "auto" and _server_is_up()):
        return HttpClient()
    return EmbeddedClient()


def call(method, path, **kwargs):
    return get_client().request(method, path, **kwargs)


@st.cache_data(ttl=300, show_spinner=False)
def get_json(path, **params):
    """GET with a short cache: analytics do not change between clicks. Errors are not cached."""
    resp = call("GET", path, params=params)
    if resp.status_code != 200:
        raise RuntimeError(f"{resp.status_code}|{resp.json().get('detail')}")
    return resp.json()


def refresh():
    """After a change (new or deleted order) every cached answer is stale."""
    get_json.clear()
