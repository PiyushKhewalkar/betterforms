from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from uuid import uuid4
from app.model.user import User, UserCreate, UserInDB, Token, LoginRequest
from app.utils.auth_utils import (
    verify_password,
    get_password_hash,
    create_access_token,
    SECRET_KEY,
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from app.database.mongo import db

auth_router = APIRouter(prefix="/auth", tags=["auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user_dict = db.users.find_one({"email": email})
    if user_dict is None:
        raise credentials_exception
    
    # Clean up _id for Pydantic
    if "_id" in user_dict:
        del user_dict["_id"]
        
    return User(**user_dict)

@auth_router.post("/signup", response_model=User)
async def signup(user_in: UserCreate):
    # Check if email exists
    if db.users.find_one({"email": user_in.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # If no username is provided, use the part of the email before @
    if not user_in.username:
        user_in.username = user_in.email.split("@")[0]
        
    hashed_password = get_password_hash(user_in.password)
    user_dict = user_in.dict()
    del user_dict["password"]
    user_dict["hashed_password"] = hashed_password
    
    # Explicitly generate and save a unique ID during signup
    # This prevents the ID from being re-generated randomly on every login
    user_dict["id"] = str(uuid4())
    
    # Insert into MongoDB
    db.users.insert_one(user_dict)
    
    # Return User without sensitive data
    return User(**user_dict)

@auth_router.post("/login", response_model=Token)
async def login(login_req: LoginRequest):
    user_dict = db.users.find_one({"email": login_req.email})
    if not user_dict or not verify_password(login_req.password, user_dict["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_dict["email"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@auth_router.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user
