from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, field_validator
from datetime import datetime, timedelta
from jose import jwt
import re

from ..storage import users


JWT_SECRET = "change_me"  # replace with env in real deployment
JWT_ALG = "HS256"
JWT_EXP_MIN = 60 * 24


class Credentials(BaseModel):
    user_id: str
    password: str

    @field_validator("user_id")
    @classmethod
    def validate_user_id(cls, v: str) -> str:
        if not re.fullmatch(r"\d{5}", v):
            raise ValueError("User ID must be exactly 5 digits")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must include an uppercase letter")
        if not re.search(r"[a-zA-Z0-9]", v):
            raise ValueError("Password must be alphanumeric")
        if not re.search(r"\d", v):
            raise ValueError("Password must include a digit")
        if not re.search(r"[^A-Za-z0-9]", v):
            raise ValueError("Password must include a special character")
        return v


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


router = APIRouter()


def create_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "iat": int(datetime.utcnow().timestamp()),
        "exp": int((datetime.utcnow() + timedelta(minutes=JWT_EXP_MIN)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


@router.post("/register", response_model=TokenResponse)
async def register(creds: Credentials):
    if users.get_user(creds.user_id):
        raise HTTPException(status_code=400, detail="User already exists")
    users.create_user(creds.user_id, creds.password)
    token = create_token(creds.user_id)
    return TokenResponse(access_token=token)


@router.post("/login", response_model=TokenResponse)
async def login(creds: Credentials):
    user = users.get_user(creds.user_id)
    if not user or not users.verify_password(creds.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token(creds.user_id)
    return TokenResponse(access_token=token)

