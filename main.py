# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession # Needed if get_db used directly here? No.

# --- CORRECTED Import from database ---
from database import engine, Base # Only import engine and Base
# --------------------------------------

# Import all the routers
from routers import worksheets, formulas, scenarios, lookups, solver_router

# --- Helper function to create tables (defined here) ---
async def create_db_and_tables():
    async with engine.begin() as conn:
        # This uses the 'Base' imported from database.py or defined in models.py
        # Ensure Base is correctly imported/accessible where models are defined
        # Assuming models are defined inheriting from database.Base
        await conn.run_sync(Base.metadata.create_all)

# --- FastAPI App Instance ---
app = FastAPI(title="XaCT Web API", version="0.1.0")

# --- Add CORS Middleware ---
origins = [
    "http://localhost:5173", # Default Vite port
    "http://localhost:3000", # Default Create React App port
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Startup Event Handler ---
@app.on_event("startup")
async def on_startup():
    print("Running startup event: Creating DB tables...")
    # Call the function defined within this file
    await create_db_and_tables()
    print("Startup event complete.")

# --- Include Routers ---
app.include_router(worksheets.router)
app.include_router(lookups.router)
app.include_router(formulas.router)
app.include_router(scenarios.router)
app.include_router(solver_router.router)
# ---------------------

# --- Root Endpoint ---
@app.get("/", tags=["General"])
async def read_root():
    """Provides a simple welcome message."""
    return {"message": "Welcome to the XaCT Backend API!"}