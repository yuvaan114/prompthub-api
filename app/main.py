from fastapi import FastAPI

from . import models
from .database import engine
from .routers import auth, prompts, users

# Creates any missing tables based on models.py.
# On Day 4 we replace this with Alembic migrations, which can also handle
# CHANGES to existing tables (this line only ever creates new ones).
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="PromptHub API",
    description="A community API for sharing, categorising and upvoting AI prompts.",
    version="0.2.0",
)

# Register each router. Order doesn't matter here because the prefixes
# (/users, /prompts) don't overlap.
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(prompts.router)


@app.get("/", tags=["Health"])
def root():
    """Health-check route."""
    return {"message": "PromptHub API is alive 🚀"}
