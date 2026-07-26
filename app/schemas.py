from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr

# ---------------------------------------------------------------------------
# Pydantic schemas define the SHAPE of data going in and out of the API.
#
# Key idea: SQLAlchemy models (models.py) describe the DATABASE.
# Pydantic schemas (this file) describe the API CONTRACT.
# Keeping them separate means you control exactly what a client can send
# and what they're allowed to see (e.g. we never return a password hash).
# ---------------------------------------------------------------------------


# ------------------------------ Prompts ------------------------------------


class PromptBase(BaseModel):
    """Fields shared by both creating and updating a prompt."""

    title: str
    content: str
    category: str = "general"
    published: bool = True


class PromptCreate(PromptBase):
    """What a client must send to CREATE a prompt."""


class PromptUpdate(PromptBase):
    """What a client must send to UPDATE a prompt."""


class PromptOut(PromptBase):
    """What the API SENDS BACK for a prompt."""

    id: int
    created_at: datetime

    # from_attributes lets Pydantic read a SQLAlchemy object (obj.title)
    # instead of requiring a dict (obj["title"]).
    model_config = ConfigDict(from_attributes=True)


# ------------------------------- Users -------------------------------------


class UserCreate(BaseModel):
    """Registration payload. EmailStr validates the format automatically."""

    email: EmailStr
    password: str


class UserOut(BaseModel):
    """
    Public view of a user. Notice there is NO password field —
    this is how we guarantee a hash can never leak out of the API.
    """

    id: int
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ------------------------------- Auth --------------------------------------


class Token(BaseModel):
    """What /login returns."""

    access_token: str
    token_type: str


class TokenData(BaseModel):
    """The data we embed inside the JWT."""

    id: Optional[int] = None
