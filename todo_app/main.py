import os
import sqlite3
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Iterator

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field


DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH", str(Path(__file__).parent / "data" / "todo.db"))
)


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0
            )
            """
        )


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="ToDo Service", lifespan=lifespan)


class ItemCreate(BaseModel):
    title: str = Field(min_length=1)
    description: str | None = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: str = Field(min_length=1)
    description: str | None = None
    completed: bool


def serialize_item(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }


@app.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate) -> dict:
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, item.completed),
        )
        row = connection.execute(
            "SELECT * FROM items WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return serialize_item(row)


@app.get("/items")
def list_items() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM items ORDER BY id").fetchall()
    return [serialize_item(row) for row in rows]


@app.get("/items/{item_id}")
def get_item(item_id: int) -> dict:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return serialize_item(row)


@app.put("/items/{item_id}")
def update_item(item_id: int, item: ItemUpdate) -> dict:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE items
            SET title = ?, description = ?, completed = ?
            WHERE id = ?
            """,
            (item.title, item.description, item.completed, item_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Item not found")
        row = connection.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()
    return serialize_item(row)


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int) -> Response:
    with get_connection() as connection:
        cursor = connection.execute("DELETE FROM items WHERE id = ?", (item_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
