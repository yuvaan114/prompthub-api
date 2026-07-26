from passlib.context import CryptContext

# bcrypt is a deliberately SLOW hashing algorithm. That slowness is the point:
# it makes brute-forcing stolen password hashes impractical.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Turn a plain-text password into a one-way hash for storage.

    "One-way" means there is no un-hash function. Even you, with full database
    access, cannot recover a user's real password. That's the goal.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Check a login attempt.

    We can't decrypt the stored hash, so instead we hash the incoming password
    the same way and compare the results.
    """
    return pwd_context.verify(plain_password, hashed_password)
