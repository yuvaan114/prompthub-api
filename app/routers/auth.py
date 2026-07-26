from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models, oauth2, schemas, utils
from ..database import get_db

router = APIRouter(tags=["Authentication"])


@router.post("/login", response_model=schemas.Token)
def login(
    credentials: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    Exchange email + password for a JWT.

    OAuth2PasswordRequestForm is a FastAPI helper that reads FORM data (not
    JSON) with fields named `username` and `password`. It's the OAuth2 standard,
    and it's what makes the "Authorize" button work in the Swagger docs.
    We just treat `username` as the email.
    """
    user = (
        db.query(models.User)
        .filter(models.User.email == credentials.username)
        .first()
    )

    # Deliberately vague error message. Saying "email not found" vs "wrong
    # password" would let an attacker discover which emails are registered.
    if not user or not utils.verify_password(credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Invalid credentials"
        )

    access_token = oauth2.create_access_token(data={"user_id": user.id})

    return {"access_token": access_token, "token_type": "bearer"}
