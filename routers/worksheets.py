# routers/worksheets.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from typing import List, Optional # Make sure List is imported

# Adjust imports to fetch from the parent directory's modules
# Use absolute imports assuming 'backend' (or 'web') is the root package recognized by Python path
# Or use relative imports if structure allows
# Assuming database, models, schemas are in the parent directory:
import models
import schemas
from database import get_db

router = APIRouter(
    prefix="/worksheets", # Base path for all routes in this file
    tags=["Worksheets"],  # Tag for grouping in API docs
    responses={404: {"description": "Not found"}}, # Default response for this router
)

@router.post("/", response_model=schemas.Worksheet, status_code=status.HTTP_201_CREATED)
async def create_worksheet(worksheet: schemas.WorksheetCreate, db: AsyncSession = Depends(get_db)):
    """Creates a new worksheet."""
    existing_sheet_query = select(models.Worksheet).filter(models.Worksheet.sheetname == worksheet.sheetname)
    existing_sheet_result = await db.execute(existing_sheet_query)
    if existing_sheet_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Worksheet with name '{worksheet.sheetname}' already exists.")
    db_worksheet = models.Worksheet(**worksheet.model_dump())
    db.add(db_worksheet)
    try: await db.commit(); await db.refresh(db_worksheet); return db_worksheet
    except IntegrityError as e: await db.rollback(); raise HTTPException(status_code=400, detail=f"Error creating worksheet. Potential constraint violation.")
    except Exception as e: await db.rollback(); raise HTTPException(status_code=500, detail=f"Error creating worksheet.")

@router.get("/", response_model=List[schemas.Worksheet])
async def read_worksheets(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """Retrieves a list of worksheets with pagination."""
    result = await db.execute(select(models.Worksheet).offset(skip).limit(limit).order_by(models.Worksheet.sheetid))
    return result.scalars().all()

@router.get("/{sheet_id}", response_model=schemas.Worksheet)
async def read_worksheet(sheet_id: int, db: AsyncSession = Depends(get_db)):
    """Retrieves a specific worksheet by its ID."""
    worksheet = await db.get(models.Worksheet, sheet_id)
    if worksheet is None: raise HTTPException(status_code=404, detail="Worksheet not found")
    return worksheet

@router.put("/{sheet_id}", response_model=schemas.Worksheet)
async def update_worksheet(sheet_id: int, worksheet_update: schemas.WorksheetCreate, db: AsyncSession = Depends(get_db)):
    """Updates an existing worksheet."""
    db_worksheet = await db.get(models.Worksheet, sheet_id)
    if not db_worksheet: raise HTTPException(status_code=404, detail="Worksheet not found")
    if worksheet_update.sheetname != db_worksheet.sheetname:
        existing_sheet_query = select(models.Worksheet).filter(models.Worksheet.sheetname == worksheet_update.sheetname, models.Worksheet.sheetid != sheet_id)
        existing_sheet_result = await db.execute(existing_sheet_query)
        if existing_sheet_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Another worksheet with name '{worksheet_update.sheetname}' already exists.")
    update_data = worksheet_update.model_dump(exclude_unset=True)
    for key, value in update_data.items(): setattr(db_worksheet, key, value)
    db.add(db_worksheet)
    try: await db.commit(); await db.refresh(db_worksheet); return db_worksheet
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail=f"Worksheet with name '{worksheet_update.sheetname}' may already exist.")
    except Exception as e: await db.rollback(); print(f"Error updating worksheet {sheet_id}: {e}"); raise HTTPException(status_code=500, detail="Error updating worksheet.")

@router.delete("/{sheet_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_worksheet(sheet_id: int, db: AsyncSession = Depends(get_db)):
    """Deletes a worksheet by ID."""
    db_worksheet = await db.get(models.Worksheet, sheet_id)
    if db_worksheet is None: raise HTTPException(status_code=404, detail="Worksheet not found")
    try: await db.delete(db_worksheet); await db.commit(); return None
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail="Cannot delete worksheet, it likely still contains formulas.")
    except Exception as e: await db.rollback(); print(f"Error deleting worksheet {sheet_id}: {e}"); raise HTTPException(status_code=500, detail="Error deleting worksheet.")