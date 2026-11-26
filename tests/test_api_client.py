"""Pruebas del cliente de la API sin red: se simula `requests.request`."""
import sys
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import api_client  # noqa: E402  (módulo sin dependencias de Flask)


class FakeResponse:
    def __init__(self, status, body):
        self.status_code = status
        self._body = body

    def json(self):
        if self._body is None:
            raise ValueError("sin cuerpo")
        return self._body


def client():
    return api_client.ApiClient("http://api-service:8000/", "clave")


def test_get_token_sends_service_key(monkeypatch):
    seen = {}

    def fake(method, url, headers, timeout, **kw):
        seen.update(method=method, url=url, headers=headers, json=kw["json"])
        return FakeResponse(200, {"access_token": "tok"})

    monkeypatch.setattr(requests, "request", fake)
    assert client().get_token(7, "ana", "operador") == "tok"
    assert seen["url"] == "http://api-service:8000/auth/token"
    assert seen["headers"]["X-Service-Key"] == "clave"
    assert seen["json"] == {"user_id": 7, "username": "ana", "level": "operador"}


def test_bearer_token_is_sent(monkeypatch):
    def fake(method, url, headers, timeout, **kw):
        assert headers["Authorization"] == "Bearer abc"
        return FakeResponse(200, [])

    monkeypatch.setattr(requests, "request", fake)
    assert client().employees("abc") == []


@pytest.mark.parametrize("status", [401, 403, 404, 409])
def test_error_status_and_detail(monkeypatch, status):
    monkeypatch.setattr(requests, "request", lambda *a, **k: FakeResponse(status, {"detail": "motivo"}))
    with pytest.raises(api_client.ApiError) as err:
        client().employee("t", 1)
    assert err.value.status == status and err.value.detail == "motivo"


def test_422_detail_is_readable(monkeypatch):
    body = {"detail": [{"loc": ["body", "base_salary"], "msg": "Input should be greater than 0"}]}
    monkeypatch.setattr(requests, "request", lambda *a, **k: FakeResponse(422, body))
    with pytest.raises(api_client.ApiError) as err:
        client().create_employee("t", {})
    assert err.value.detail == "base_salary: Input should be greater than 0"


def test_connection_failure_is_unavailable(monkeypatch):
    def boom(*a, **k):
        raise requests.ConnectionError()

    monkeypatch.setattr(requests, "request", boom)
    with pytest.raises(api_client.ApiUnavailable) as err:
        client().employees("t")
    assert err.value.status == 503
