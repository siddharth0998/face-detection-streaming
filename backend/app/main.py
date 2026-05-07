from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .services.database import engine, Base

# Import the models so SQLAlchemy knows they exist before creating tables
from .models import roi 

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup Logic ---
    print("Initializing Database...")
    async with engine.begin() as conn:
        # run_sync is used to execute synchronous SQLAlchemy metadata commands in an async context
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created successfully.")
    
    yield # App is running
    
    # --- Shutdown Logic ---
    await engine.dispose()

app = FastAPI(title="Face Detection Streaming API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "Backend is running!"}