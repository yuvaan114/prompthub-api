from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from . import models, schemas
from .config import settings
from .database import get_db

# Tells FastAPI that protected routes expect an "Authorization: Bearer <token>"
# header, and that tokens are obtained from the /login endpoint.
# This is also what powers the "Authorize" button in the Swagger docs.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def create_access_token(data: dict) -> str:
    """
    Build a signed JWT.

    A JWT is NOT encrypted — anyone can read its contents. What it is, is
    *signed* with our SECRET_KEY. That signature means nobody can forge or
    tamper with a token without knowing the secret. So we never put anything
    sensitive inside; just the user's id.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    to_encode.update({"exp": expire})  # tokens must expire
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def verify_access_token(token: str, credentials_exception) -> schemas.TokenData:
    """Decode a token and confirm the signature + expiry are valid."""
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        user_id = payload.get("user_id")
        if user_id is None:
            raise credentials_exception
        return schemas.TokenData(id=user_id)
    except JWTError:
        # Covers a bad signature, a malformed token, AND an expired one.
        raise credentials_exception


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> models.User:
    """
    The dependency that protects routes.

    Add `current_user: models.User = Depends(oauth2.get_current_user)` to any
    route and it instantly requires a valid login — FastAPI runs this first,
    and the route body never executes if the token is bad.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token_data = verify_access_token(token, credentials_exception)

    # Look the user up so routes get a real User object, not just an id.
    user = db.query(models.User).filter(models.User.id == token_data.id).first()
    if user is None:
        raise credentials_exception

    return user
