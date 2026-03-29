from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from uuid import uuid4

class User(BaseModel):
    # Using Field(default_factory=...) ensures a new UUID is generated for every user object creation
    id: str = Field(default_factory=lambda: str(uuid4()))
    email: EmailStr
    username: Optional[str] = None
    full_name: Optional[str] = None
    disabled: Optional[bool] = None

class UserInDB(User):
    hashed_password: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    username: Optional[str] = None
    full_name: Optional[str] = None

class LoginRequest(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
