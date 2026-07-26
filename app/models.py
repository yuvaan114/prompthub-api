from sqlalchemy import Boolean, Column, Integer, String, text
from sqlalchemy.sql.sqltypes import TIMESTAMP

from .database import Base


class Prompt(Base):
    """
    An AI prompt shared by a user. This is our main resource.

    Each attribute below becomes a COLUMN in the `prompts` table.
    """

    __tablename__ = "prompts"

    id = Column(Integer, primary_key=True, nullable=False)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)  # the actual prompt text
    category = Column(String, nullable=False, server_default="general")
    published = Column(Boolean, nullable=False, server_default="TRUE")
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=text("now()")
    )


class User(Base):
    """A registered user of PromptHub."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, nullable=False)
    email = Column(String, nullable=False, unique=True)  # unique => no duplicate accounts
    password = Column(String, nullable=False)  # stores the HASH, never the real password
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=text("now()")
    )
