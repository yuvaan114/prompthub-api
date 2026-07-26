from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from .. import models, oauth2, schemas
from ..database import get_db

# A router groups related routes. `prefix` means every path below is
# automatically prepended with /prompts, and `tags` groups them in the docs.
router = APIRouter(prefix="/prompts", tags=["Prompts"])


@router.get("/", response_model=List[schemas.PromptOut])
def get_prompts(
    db: Session = Depends(get_db),
    limit: int = 10,
    skip: int = 0,
    search: str = "",
):
    """
    List prompts. Reading is public — no login required.

    limit/skip/search arrive as QUERY PARAMETERS, e.g.
    /prompts?limit=5&skip=10&search=python
    """
    prompts = (
        db.query(models.Prompt)
        .filter(models.Prompt.title.contains(search))
        .limit(limit)
        .offset(skip)
        .all()
    )
    return prompts


@router.get("/{id}", response_model=schemas.PromptOut)
def get_prompt(id: int, db: Session = Depends(get_db)):
    """Fetch a single prompt by id."""
    prompt = db.query(models.Prompt).filter(models.Prompt.id == id).first()

    if not prompt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Prompt with id {id} was not found",
        )

    return prompt


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.PromptOut)
def create_prompt(
    prompt: schemas.PromptCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),  # 🔒 login required
):
    """
    Create a prompt. Requires a valid JWT.

    201 CREATED is the correct status code here, not the default 200.
    """
    # .model_dump() turns the Pydantic object into a dict, then ** unpacks it
    # into the SQLAlchemy model — so we don't type every field by hand.
    new_prompt = models.Prompt(**prompt.model_dump())

    db.add(new_prompt)  # stage the insert
    db.commit()  # actually write it to Postgres
    db.refresh(new_prompt)  # pull back DB-generated fields (id, created_at)

    return new_prompt


@router.put("/{id}", response_model=schemas.PromptOut)
def update_prompt(
    id: int,
    updated_prompt: schemas.PromptUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),  # 🔒
):
    """Update an existing prompt."""
    prompt_query = db.query(models.Prompt).filter(models.Prompt.id == id)
    prompt = prompt_query.first()

    if prompt is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Prompt with id {id} was not found",
        )

    prompt_query.update(updated_prompt.model_dump(), synchronize_session=False)
    db.commit()

    return prompt_query.first()


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prompt(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),  # 🔒
):
    """Delete a prompt. 204 means success with no response body."""
    prompt_query = db.query(models.Prompt).filter(models.Prompt.id == id)

    if prompt_query.first() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Prompt with id {id} was not found",
        )

    prompt_query.delete(synchronize_session=False)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
