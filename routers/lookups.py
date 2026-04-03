# routers/lookups.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy.exc import IntegrityError
from typing import List, Optional

import models
import schemas
from database import get_db

router = APIRouter(
    tags=["Lookups"] # Group all these under one tag
)

# --- FormulaLabel Endpoints ---
@router.post("/formula-labels/", response_model=schemas.FormulaLabel, status_code=201)
async def create_formula_label(label: schemas.FormulaLabelCreate, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    existing_label_query = select(models.FormulaLabel).filter(models.FormulaLabel.name == label.name)
    existing_label_result = await db.execute(existing_label_query)
    if existing_label_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Formula label with name '{label.name}' already exists.")
    db_label = models.FormulaLabel(**label.model_dump())
    db.add(db_label)
    try: await db.commit(); await db.refresh(db_label); return db_label
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail=f"Formula label with name '{label.name}' may already exist (concurrent creation?).")
    except Exception as e: await db.rollback(); print(f"Error creating formula label: {e}"); raise HTTPException(status_code=500, detail="Error creating formula label.")

@router.get("/formula-labels/", response_model=List[schemas.FormulaLabel])
async def read_formula_labels(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    result = await db.execute(select(models.FormulaLabel).offset(skip).limit(limit))
    return result.scalars().all()

@router.get("/formula-labels/{label_id}", response_model=schemas.FormulaLabel)
async def read_formula_label(label_id: int, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    db_label = await db.get(models.FormulaLabel, label_id)
    if db_label is None: raise HTTPException(status_code=404, detail="Formula label not found")
    return db_label

@router.put("/formula-labels/{label_id}", response_model=schemas.FormulaLabel)
async def update_formula_label(label_id: int, label_update: schemas.FormulaLabelCreate, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    db_label = await db.get(models.FormulaLabel, label_id)
    if db_label is None: raise HTTPException(status_code=404, detail="Formula label not found")
    if label_update.name != db_label.name:
        existing_label_query = select(models.FormulaLabel).filter(models.FormulaLabel.name == label_update.name, models.FormulaLabel.labelid != label_id)
        existing_label_result = await db.execute(existing_label_query)
        if existing_label_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Another formula label with name '{label_update.name}' already exists.")
    db_label.name = label_update.name
    db.add(db_label)
    try: await db.commit(); await db.refresh(db_label); return db_label
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail=f"Formula label with name '{label_update.name}' may already exist.")
    except Exception as e: await db.rollback(); print(f"Error updating formula label {label_id}: {e}"); raise HTTPException(status_code=500, detail="Error updating formula label.")

@router.delete("/formula-labels/{label_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_formula_label(label_id: int, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    db_label = await db.get(models.FormulaLabel, label_id)
    if db_label is None: raise HTTPException(status_code=404, detail="Formula label not found")
    try: await db.delete(db_label); await db.commit(); return None
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail="Cannot delete label, it is likely still in use by formulas.")
    except Exception as e: await db.rollback(); print(f"Error deleting formula label {label_id}: {e}"); raise HTTPException(status_code=500, detail="Error deleting formula label.")

# --- TagMaster Endpoints ---
@router.post("/tags/", response_model=schemas.TagMaster, status_code=201)
async def create_tag(tag: schemas.TagMasterCreate, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    existing_tag_query = select(models.TagMaster).filter(models.TagMaster.tag == tag.tag)
    existing_tag_result = await db.execute(existing_tag_query)
    if existing_tag_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Tag with name '{tag.tag}' already exists.")
    db_tag = models.TagMaster(**tag.model_dump())
    db.add(db_tag)
    try: await db.commit(); await db.refresh(db_tag); return db_tag
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail=f"Tag with name '{tag.tag}' may already exist.")
    except Exception as e: await db.rollback(); print(f"Error creating tag: {e}"); raise HTTPException(status_code=500, detail="Error creating tag.")

@router.get("/tags/", response_model=List[schemas.TagMaster])
async def read_tags(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    result = await db.execute(select(models.TagMaster).offset(skip).limit(limit))
    return result.scalars().all()

@router.get("/tags/{tag_id}", response_model=schemas.TagMaster)
async def read_tag(tag_id: int, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    db_tag = await db.get(models.TagMaster, tag_id)
    if db_tag is None: raise HTTPException(status_code=404, detail="Tag not found")
    return db_tag

@router.put("/tags/{tag_id}", response_model=schemas.TagMaster)
async def update_tag(tag_id: int, tag_update: schemas.TagMasterCreate, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    db_tag = await db.get(models.TagMaster, tag_id)
    if db_tag is None: raise HTTPException(status_code=404, detail="Tag not found")
    if tag_update.tag != db_tag.tag:
        existing_tag_query = select(models.TagMaster).filter(models.TagMaster.tag == tag_update.tag, models.TagMaster.tagid != tag_id)
        existing_tag_result = await db.execute(existing_tag_query)
        if existing_tag_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Another tag with name '{tag_update.tag}' already exists.")
    db_tag.tag = tag_update.tag
    db.add(db_tag)
    try: await db.commit(); await db.refresh(db_tag); return db_tag
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail=f"Tag with name '{tag_update.tag}' may already exist.")
    except Exception as e: await db.rollback(); print(f"Error updating tag {tag_id}: {e}"); raise HTTPException(status_code=500, detail="Error updating tag.")

@router.delete("/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(tag_id: int, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    db_tag = await db.get(models.TagMaster, tag_id)
    if db_tag is None: raise HTTPException(status_code=404, detail="Tag not found")
    try: await db.delete(db_tag); await db.commit(); return None
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail="Cannot delete tag, it is likely still associated with formulas.")
    except Exception as e: await db.rollback(); print(f"Error deleting tag {tag_id}: {e}"); raise HTTPException(status_code=500, detail="Error deleting tag.")

# --- Format Endpoints ---
@router.post("/formats/", response_model=schemas.Format, status_code=201)
async def create_format(format_in: schemas.FormatCreate, db: AsyncSession = Depends(get_db)):
    # ... (Keep implementation as before) ...
    existing_format_query = select(models.Format).filter(models.Format.formatstring == format_in.formatstring)
    existing_format_result = await db.execute(existing_format_query)
    if existing_format_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Format string '{format_in.formatstring}' already exists.")
    
@router.post("/formats/", response_model=schemas.Format, status_code=status.HTTP_201_CREATED)
async def create_format(format_in: schemas.FormatCreate, db: AsyncSession = Depends(get_db)):
    """Creates a new number format string."""
    existing_format_query = select(models.Format).filter(models.Format.formatstring == format_in.formatstring)
    existing_format_result = await db.execute(existing_format_query)
    if existing_format_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Format string '{format_in.formatstring}' already exists.")
    db_format = models.Format(**format_in.model_dump())
    db.add(db_format)
    try: await db.commit(); await db.refresh(db_format); return db_format
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail=f"Format string '{format_in.formatstring}' may already exist.")
    except Exception as e: await db.rollback(); print(f"Error creating format: {e}"); raise HTTPException(status_code=500, detail="Error creating format.")

@router.get("/formats/", response_model=List[schemas.Format])
async def read_formats(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """Retrieves a list of number format strings."""
    result = await db.execute(select(models.Format).offset(skip).limit(limit))
    return result.scalars().all()

@router.get("/formats/{format_id}", response_model=schemas.Format)
async def read_format(format_id: int, db: AsyncSession = Depends(get_db)):
    """Retrieves a specific number format by ID."""
    db_format = await db.get(models.Format, format_id)
    if db_format is None: raise HTTPException(status_code=404, detail="Format not found")
    return db_format

@router.put("/formats/{format_id}", response_model=schemas.Format)
async def update_format(format_id: int, format_update: schemas.FormatCreate, db: AsyncSession = Depends(get_db)):
    """Updates an existing number format string."""
    db_format = await db.get(models.Format, format_id)
    if db_format is None: raise HTTPException(status_code=404, detail="Format not found")
    if format_update.formatstring != db_format.formatstring:
        existing_format_query = select(models.Format).filter(models.Format.formatstring == format_update.formatstring, models.Format.formatid != format_id)
        existing_format_result = await db.execute(existing_format_query)
        if existing_format_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Another format with string '{format_update.formatstring}' already exists.")
    db_format.formatstring = format_update.formatstring
    db.add(db_format)
    try: await db.commit(); await db.refresh(db_format); return db_format
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail=f"Format string '{format_update.formatstring}' may already exist.")
    except Exception as e: await db.rollback(); print(f"Error updating format {format_id}: {e}"); raise HTTPException(status_code=500, detail="Error updating format.")

@router.delete("/formats/{format_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_format(format_id: int, db: AsyncSession = Depends(get_db)):
    """Deletes a number format string."""
    db_format = await db.get(models.Format, format_id)
    if db_format is None: raise HTTPException(status_code=404, detail="Format not found")
    try: await db.delete(db_format); await db.commit(); return None
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail="Cannot delete format, it is likely still in use by formulas.")
    except Exception as e: await db.rollback(); print(f"Error deleting format {format_id}: {e}"); raise HTTPException(status_code=500, detail="Error deleting format.")    