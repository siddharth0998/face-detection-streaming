from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .services.database import engine, Base
from .models import roi 
from .api import websockets, rest

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing Database...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created successfully.")
    yield
    await engine.dispose()

app = FastAPI(title="Face Detection Streaming API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(websockets.router)
app.include_router(rest.router)

@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "Backend is running!"}