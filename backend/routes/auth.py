from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from database.models import User
from services.auth_service import create_token, decode_token, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=6, max_length=100)


class LoginRequest(BaseModel):
    email: str
    password: str


def _auth_response(user: User) -> dict:
    return {
        "token": create_token(user.id),
        "user": {"id": user.id, "name": user.name, "email": user.email},
    }


def get_current_user(
    creds: Optional[HTTPAuthorizationCredentials] = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    """Use this as a dependency on any route that needs a logged-in user."""
    if creds is None:
        raise HTTPException(status_code=401, detail={"error_code": "NOT_LOGGED_IN", "message": "Please log in."})
    user_id = decode_token(creds.credentials)
    user = db.get(User, user_id) if user_id else None
    if user is None:
        raise HTTPException(status_code=401, detail={"error_code": "INVALID_TOKEN", "message": "Session expired. Please log in again."})
    return user


@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    email = req.email.strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=400, detail={"error_code": "INVALID_EMAIL", "message": "Enter a valid email."})
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail={"error_code": "EMAIL_EXISTS", "message": "This email is already registered."})
    user = User(name=req.name.strip(), email=email, password_hash=hash_password(req.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return _auth_response(user)


@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email.strip().lower()).first()
    if user is None or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail={"error_code": "BAD_CREDENTIALS", "message": "Incorrect email or password."})
    return _auth_response(user)


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "name": user.name, "email": user.email}
