# PromptHub API

A community backend where users share, tag, and upvote AI prompts — built with **FastAPI**, **PostgreSQL**, and **SQLAlchemy**.

This project is a complete, production-style REST API covering authentication (JWT), a relational data model, migrations, tests, containerization, and CI/CD — the exact backend stack used behind modern Gen-AI and agentic apps.

> 🚧 Built step by step. Currently: **Day 1 — project setup.**

## Tech stack

- **FastAPI** — async Python web framework
- **PostgreSQL** — relational database
- **SQLAlchemy** — ORM
- **Alembic** — database migrations
- **JWT / OAuth2** — authentication
- **pytest** — testing
- **Docker** — containerization
- **GitHub Actions** — CI/CD

## Running locally

```bash
# 1. create + activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. install dependencies
pip install -r requirements.txt

# 3. set up your environment file
cp .env.example .env            # then edit .env with your local DB credentials

# 4. run the dev server
uvicorn app.main:app --reload
```

Then open the interactive API docs at **http://127.0.0.1:8000/docs**.
