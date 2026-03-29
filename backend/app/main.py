from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.mongo import check_mongo_connection
from app.routes.forms import form_router
from app.routes.auth import auth_router

app = FastAPI()

# Configure CORS
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "running"}

@app.on_event("startup")
def startup_event():
    check_mongo_connection()

app.include_router(auth_router)
app.include_router(form_router)