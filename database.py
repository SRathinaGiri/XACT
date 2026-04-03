# backend/database.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Define the database URL for SQLite.
# "sqlite+aiosqlite:///./xact.db" means use async sqlite driver
# and the database file is named xact.db in the current directory (backend folder)
DATABASE_URL = "sqlite+aiosqlite:///./xact.db"

# Create the async engine
# echo=True is useful for debugging, it logs SQL queries
engine = create_async_engine(DATABASE_URL, echo=True)

# Create a session factory
# expire_on_commit=False prevents attributes from expiring after commit
SessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)

# Create a Base class for declarative models
Base = declarative_base()

# Dependency to get DB session in path operations
async def get_db():
    async with SessionLocal() as session:
        yield session