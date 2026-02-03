import bcrypt
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.database import get_db

settings = get_settings()
security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash using bcrypt. Truncates to 72 bytes if necessary."""
    # Bcrypt has a 72-byte limit
    password_bytes = plain_password.encode("utf-8")
    if len(password_bytes) > 72:
        # Truncate bytes and decode safely
        password_bytes = password_bytes[:72]
        # Handle incomplete multibyte sequences at the end
        while password_bytes:
            try:
                plain_password = password_bytes.decode("utf-8")
                break
            except UnicodeDecodeError:
                password_bytes = password_bytes[:-1]
    
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


def get_password_hash(password: str) -> str:
    """Hash password using bcrypt. Truncates to 72 bytes if necessary."""
    # Bcrypt has a 72-byte limit
    password_bytes = password.encode("utf-8")
    if len(password_bytes) > 72:
        # Truncate bytes and decode safely
        password_bytes = password_bytes[:72]
        # Handle incomplete multibyte sequences at the end
        while password_bytes:
            try:
                password = password_bytes.decode("utf-8")
                break
            except UnicodeDecodeError:
                password_bytes = password_bytes[:-1]
    
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict:
    """Verify JWT token and return payload."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get current authenticated user from JWT token."""
    from app.models.user import User
    
    token = credentials.credentials
    payload = verify_token(token)
    email: str = payload.get("sub")
    
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user
