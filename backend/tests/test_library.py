from fastapi.testclient import TestClient

from app.library_service import lib_app

client = TestClient(lib_app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_get_book():
    response = client.get("/books/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_missing_book():
    response = client.get("/books/999")

    assert response.status_code == 404


def test_invalid_book_id():
    response = client.get("/books/abc")

    assert response.status_code == 422


def test_available_books():
    response = client.get("/books", params={"available": True})

    assert response.status_code == 200

    assert all(book["available"] for book in response.json())


def test_unavailable_books():
    response = client.get("/books", params={"available": False})

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == 2
