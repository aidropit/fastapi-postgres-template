import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, EmailStr, Field, ValidationError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import database_url, make_engine
from app.limits import BodyLimit
from app.pages import form, page

log = logging.getLogger("uvicorn.error")


class Lead(BaseModel):
    model_config = {"str_strip_whitespace": True}

    name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=254)
    message: str = Field(min_length=1, max_length=2000)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    url = database_url()
    app.state.engine = make_engine(url) if url else None
    if url is None:
        log.warning("DATABASE_URL is not set: the form will answer 503 until it is")
    yield
    if app.state.engine is not None:
        app.state.engine.dispose()


app = FastAPI(title="Lead form", lifespan=lifespan)
app.add_middleware(BodyLimit, max_bytes=20_000)


@app.get("/health")
def health() -> dict[str, str]:
    # Only says that the process answers. A database outage must not make the
    # platform restart a healthy application.
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return form()


@app.post("/leads", response_class=HTMLResponse)
def create_lead(
    request: Request,
    name: Annotated[str, Form()] = "",
    email: Annotated[str, Form()] = "",
    message: Annotated[str, Form()] = "",
) -> HTMLResponse:
    values = {"name": name, "email": email, "message": message}
    try:
        # PostgreSQL text cannot hold a NUL character.
        if any("\x00" in value for value in values.values()):
            raise ValueError("NUL character")
        lead = Lead(**values)
    except (ValidationError, ValueError):
        return HTMLResponse(form(values, "Check the name, the email address and the message."), 422)

    unavailable = HTMLResponse(form(values, "Your message was not saved. Please try again later."), 503)
    engine = request.app.state.engine
    if engine is None:
        return unavailable
    try:
        # begin() commits on the way out, so the page below is only shown for a
        # row that is already stored.
        with engine.begin() as connection:
            connection.execute(
                text("INSERT INTO leads (name, email, message) VALUES (:name, :email, :message)"),
                lead.model_dump(),
            )
    except SQLAlchemyError as error:
        log.error("saving a lead failed: %s", type(error).__name__)
        return unavailable
    return HTMLResponse(page("Thank you", "<h1>Thank you</h1><p>Your message was saved.</p>"), 201)
