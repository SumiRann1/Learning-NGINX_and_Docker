from contextlib import contextmanager

import httpx
from fastapi.testclient import TestClient

from app.dashboard_service import dash_app, get_library_client
from app.library_service import lib_app


@contextmanager
def dashboard_client(transport: httpx.AsyncBaseTransport):
    async def override_client():
        async with httpx.AsyncClient(
            base_url="http://library", transport=transport
        ) as client:
            yield client

    dash_app.dependency_overrides[get_library_client] = override_client
    try:
        with TestClient(dash_app) as client:
            yield client
    finally:
        dash_app.dependency_overrides.clear()


def test_dashboard():
    with dashboard_client(httpx.ASGITransport(app=lib_app)) as client:
        response = client.get("/dashboard/books/1")

        assert response.status_code == 200
        assert response.json()["can_borrow"] is True


def test_dashboard_missing_book():
    with dashboard_client(httpx.ASGITransport(app=lib_app)) as client:
        response = client.get("/dashboard/books/999")

        assert response.status_code == 404


def test_downstream_timeout():
    def handler(request):
        raise httpx.ReadTimeout(
            "Simulated timeout",
            request=request,
        )

    with dashboard_client(httpx.MockTransport(handler)) as client:
        response = client.get("/dashboard/books/1")

        assert response.status_code == 504


def test_invalid_downstream_response():
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"unexpected": "data"},
        )

    with dashboard_client(httpx.MockTransport(handler)) as client:
        response = client.get("/dashboard/books/1")

        assert response.status_code == 502
