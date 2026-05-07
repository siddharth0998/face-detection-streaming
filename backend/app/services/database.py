import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

# Fetch the URL from the Docker environment, fallback to a local default if not found
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://admin:password123@db:5432/facedb")

# echo=True will print the SQL queries to the terminal so we can see the tables being created
engine = create_async_engine(DATABASE_URL, echo=True)

# Create a session factory for our dependency injection
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

Base = declarative_base()

# FastAPI Dependency to yield a database session
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session