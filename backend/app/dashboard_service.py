import os
from contextlib import asynccontextmanager
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, ValidationError

LIBRARY_URL = os.getenv("LIBRARY_URL", "http://127.0.0.1:8000")


class LibraryBook(BaseModel):
    id: int
    title: str
    author: str
    available: bool


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient(base_url=LIBRARY_URL, timeout=5.0) as client:
        app.state.library_client = client
        yield


dash_app = FastAPI(title="Dashboard Service", lifespan=lifespan)


def get_library_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.library_client


@dash_app.get("/dashboard/books/{book_id}")
async def book_dashboard(
    book_id: int,
    client: Annotated[httpx.AsyncClient, Depends(get_library_client)],
):
    try:
        response = await client.get(f"/books/{book_id}")

        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Book not found")

        response.raise_for_status()
        book = LibraryBook.model_validate(response.json())

    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=504, detail="Library service timed out"
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503, detail="Library service unavailable"
        ) from exc
    except (httpx.HTTPStatusError, ValueError, ValidationError) as exc:
        raise HTTPException(status_code=502, detail="Invalid library response") from exc

    return {
        "book": book,
        "can_borrow": book.available,
        "source": "library-service",
    }
