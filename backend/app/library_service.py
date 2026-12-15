import asyncio

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

lib_app = FastAPI(title="Library")


class Book(BaseModel):
    id: int
    title: str
    author: str
    available: bool


BOOKS = {
    1: Book(
        id=1,
        title="Database System Concepts",
        author="Abraham Silberschatz et al.",
        available=True,
    ),
    2: Book(
        id=2,
        title="Computer Networks",
        author="Andrew S. Tanenbaum et al.",
        available=False,
    ),
    3: Book(
        id=3,
        title="Operating System Concepts",
        author="Abraham Silberschatz et al.",
        available=True,
    ),
}


@lib_app.get("/health")
async def health():
    return {"status": "healthy"}


@lib_app.get("/books", response_model=list[Book])
async def list_books(available: bool | None = None):
    books = list(BOOKS.values())

    if available is not None:
        return [book for book in books if book.available == available]

    return books


@lib_app.get("/books/{book_id}", response_model=Book)
async def get_book(book_id: int):
    book = BOOKS.get(book_id)

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@lib_app.get("/slow")
async def slow_operation():
    await asyncio.sleep(1)
    return {"status": "completed within 1s"}
