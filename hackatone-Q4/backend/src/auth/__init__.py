"""
Authentication module implementing OAuth 2.0 with PKCE
"""
from datetime import datetime, timedelta
from typing import Optional
import secrets
import hashlib
import base64

from fastapi import HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext

from ..config import settings
from ..models.user import User
from ..database import get_db
from sqlalchemy.orm import Session


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password
    """
    return pwd_context.hash(password)


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """
    Authenticate a user by email and password
    """
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.password_hash):
        return None
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Create a JWT access token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Get the current user from the token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # In a real implementation, you would fetch the user from the database
    # For now, we'll just return the email from the token
    return {"email": email}


# PKCE (Proof Key for Code Exchange) helpers
def generate_code_verifier(length: int = 32) -> str:
    """
    Generate a code verifier for PKCE
    """
    verifier = secrets.token_urlsafe(length)
    return verifier[:128]  # OAuth 2.0 spec limits to 128 chars


def generate_code_challenge(verifier: str) -> str:
    """
    Generate a code challenge from the verifier for PKCE
    """
    # Hash the verifier using SHA256
    hashed = hashlib.sha256(verifier.encode('utf-8')).digest()
    # Base64 encode it and remove padding
    challenge = base64.urlsafe_b64encode(hashed).decode('utf-8').replace('=', '')
    return challenge