from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List
from app.db.database import get_db
from app.models.user import User
from app.models.role import Role
from app.schemas.user import UserCreate, UserLogin, Token, User as UserSchema
from app.core.security import get_password_hash, verify_password, create_access_token, get_current_user
from app.utils.logger import logger

router = APIRouter()


def get_or_create_roles(db: Session, organization_id: int, role_names: List[str]) -> List[Role]:
    """Get or create roles for an organization."""
    roles = []
    for role_name in role_names:
        role = db.query(Role).filter(
            Role.name == role_name,
            Role.organization_id == organization_id
        ).first()
        if not role:
            role = Role(name=role_name, organization_id=organization_id)
            db.add(role)
            db.flush()
        roles.append(role)
    return roles


@router.post("/register", response_model=UserSchema)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user with specified roles (default: REPORTER)."""
    logger.info(f"Attempt to register {user.email}")
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        full_name=user.full_name,
        organization_id=user.organization_id,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.flush()
    
    roles = get_or_create_roles(db, user.organization_id, user.role_names)
    db_user.roles.extend(roles)
    
    db.commit()
    db.refresh(db_user)
    
    logger.info(f"Registered user: id={db_user.id}, email={db_user.email}, organization_id={db_user.organization_id}, roles={[r.name for r in roles]}")
    return db_user


@router.post("/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):
    """Login with email and password, returns JWT token."""
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": db_user.email},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/", response_model=List[UserSchema])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all users."""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.get("/me", response_model=UserSchema)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current authenticated user information."""
    return current_user


@router.get("/{user_id}", response_model=UserSchema)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get a specific user by ID."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
