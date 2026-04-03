# routers/solver_router.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import date

# Import the calculation engine function and dependency getter
from database import get_db
from solver import recalculate_all # Import from the original solver.py

router = APIRouter(
    prefix="/solver", # Changed prefix
    tags=["Solver"],
    responses={500: {"description": "Internal Server Error"}},
)

@router.post("/recalculate", status_code=status.HTTP_200_OK) # Path relative to prefix
async def trigger_recalculation(
    target_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Triggers a full recalculation of all formulas based on values
    effective up to the target_date.
    If target_date is not provided, today's date is used.
    """
    # (Keep implementation as before)
    calc_date = target_date if target_date else date.today()
    print(f"Recalculation requested via router for date: {calc_date}")
    try:
        num_calculated = await recalculate_all(db=db, target_date=calc_date)
        return {"message": "Recalculation triggered successfully.", "formulas_calculated": num_calculated, "target_date": calc_date.isoformat()}
    except RecursionError as e: print(f"Calculation Error: {e}"); raise HTTPException(status_code=400, detail=f"Calculation failed due to potential circular reference: {e}")
    except Exception as e: print(f"Calculation Error: {e}"); raise HTTPException(status_code=500, detail=f"An error occurred during recalculation: {e}")