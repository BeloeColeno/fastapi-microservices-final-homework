import os
import secrets
import sqlite3
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Iterator

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl


DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH", str(Path(__file__).parent / "data" / "shorturls.db"))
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
            CREATE TABLE IF NOT EXISTS links (
                short_id TEXT PRIMARY KEY,
                full_url TEXT NOT NULL
            )
            """
        )


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="Short URL Service", lifespan=lifespan)


class ShortenRequest(BaseModel):
    url: HttpUrl


@app.post("/shorten")
def shorten_url(payload: ShortenRequest, request: Request) -> dict[str, str]:
    full_url = str(payload.url)
    with get_connection() as connection:
        while True:
            short_id = secrets.token_urlsafe(6)
            try:
                connection.execute(
                    "INSERT INTO links (short_id, full_url) VALUES (?, ?)",
                    (short_id, full_url),
                )
                break
            except sqlite3.IntegrityError:
                continue
    return {
        "short_id": short_id,
        "short_url": str(request.base_url).rstrip("/") + "/" + short_id,
        "full_url": full_url,
    }


@app.get("/stats/{short_id}")
def get_stats(short_id: str) -> dict[str, str]:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT short_id, full_url FROM links WHERE short_id = ?", (short_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return {"short_id": row["short_id"], "full_url": row["full_url"]}


@app.get("/{short_id}")
def redirect_to_url(short_id: str) -> RedirectResponse:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT full_url FROM links WHERE short_id = ?", (short_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return RedirectResponse(url=row["full_url"], status_code=307)
