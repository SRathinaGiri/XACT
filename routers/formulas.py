# routers/formulas.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError
from typing import List, Optional

import models
import schemas
from database import get_db
# Import helper from main or move it? Move it here for now.
from solver import calculation_cache # Import cache if needed by delete? Yes.

router = APIRouter(
    prefix="/formulas",
    tags=["Formulas"],
    responses={404: {"description": "Not found"}},
)

# --- Helper Functions (Moved/Copied from main.py) ---
async def get_or_create_label(label_name: str, db: AsyncSession) -> models.FormulaLabel:
    label_query = select(models.FormulaLabel).filter(models.FormulaLabel.name == label_name)
    label_result = await db.execute(label_query)
    db_label = label_result.scalar_one_or_none()
    if not db_label:
        print(f"Creating new label: {label_name}")
        db_label = models.FormulaLabel(name=label_name)
        db.add(db_label)
        try: await db.flush([db_label])
        except IntegrityError:
            await db.rollback(); print("Race condition during label flush - rolling back partial")
            label_result = await db.execute(select(models.FormulaLabel).filter(models.FormulaLabel.name == label_name))
            db_label = label_result.scalar_one_or_none()
            if not db_label: raise HTTPException(status_code=500, detail=f"Failed to create or retrieve label '{label_name}'.")
        except Exception as e: await db.rollback(); raise HTTPException(status_code=500, detail=f"Error creating new label '{label_name}': {e}")
    return db_label

async def _populate_formula_master_response(db_formula: models.FormulaMaster) -> schemas.FormulaMaster:
    # Need to ensure relationships are loaded *before* calling this
    # Calling endpoint should use options() for GETs
    response_data = {
        "formulaid": db_formula.formulaid, "sheetid": db_formula.sheetid,
        "roworder": db_formula.roworder, "remarks": db_formula.remarks,
        "labelid": db_formula.labelid, "formatid": db_formula.formatid,
        "formula_string": db_formula.formula_string,
        "value": db_formula.value_entry.value if db_formula.value_entry else None,
        "label": schemas.FormulaLabel.model_validate(db_formula.label) if db_formula.label else None,
        "format_style": schemas.Format.model_validate(db_formula.format_style) if db_formula.format_style else None,
        "value_entry": schemas.FormulaValue.model_validate(db_formula.value_entry) if db_formula.value_entry else None,
        "result_entry": schemas.FormulaResult.model_validate(db_formula.result_entry) if db_formula.result_entry else None,
        "tags": [schemas.TagMaster.model_validate(tag) for tag in db_formula.tags] if db_formula.tags else [],
        "is_public": db_formula.public_flag is not None,
        "is_output": db_formula.output_flag is not None,
    }
    return schemas.FormulaMaster(**response_data)
# --- End Helper Functions ---


@router.post("/", response_model=schemas.FormulaMasterReadBasic, status_code=201)
async def create_formula_master(formula: schemas.FormulaMasterCreate, db: AsyncSession = Depends(get_db)):
    """Creates a new formula entry. Handles find-or-create for label name. Auto-assigns roworder."""
    # (Keep implementation as before, uses local get_or_create_label)
    if not formula.label_name or not formula.label_name.strip(): raise HTTPException(status_code=400, detail="label_name must be provided.")
    if formula.formula_string is None and formula.value is None: raise HTTPException(status_code=400, detail="Either 'value' or 'formula_string' must be provided.")
    if formula.formula_string is not None and formula.value is not None: raise HTTPException(status_code=400, detail="Cannot provide both 'value' and 'formula_string'.")

    db_label = await get_or_create_label(formula.label_name.strip(), db)
    resolved_label_id = db_label.labelid

    max_order_query = select(func.max(models.FormulaMaster.roworder)).where(models.FormulaMaster.sheetid == formula.sheetid)
    max_order_result = await db.execute(max_order_query)
    max_order = max_order_result.scalar_one_or_none()
    new_row_order = (max_order + 1) if max_order is not None else 1
    print(f"DEBUG: Max roworder for sheet {formula.sheetid} is {max_order}. Calculated next row order: {new_row_order}")

    print(f"DEBUG: Checking constraints for sheetid={formula.sheetid}, labelid={resolved_label_id}, roworder={new_row_order}")
    master_check_query = select(models.FormulaMaster.formulaid).filter((models.FormulaMaster.sheetid == formula.sheetid) & ((models.FormulaMaster.labelid == resolved_label_id) | (models.FormulaMaster.roworder == new_row_order))).limit(1)
    master_check_result = await db.execute(master_check_query)
    existing_formula_id = master_check_result.scalar_one_or_none()
    if existing_formula_id is not None: raise HTTPException(status_code=400, detail="A formula with the same label or calculated row order already exists in this sheet.")

    tags_to_assign = []
    if formula.tag_ids:
        tags_result = await db.execute(select(models.TagMaster).where(models.TagMaster.tagid.in_(formula.tag_ids)))
        tags_to_assign = tags_result.scalars().all()
        if len(tags_to_assign) != len(set(formula.tag_ids)): raise HTTPException(status_code=404, detail="One or more specified tag IDs not found.")

    db_formula = models.FormulaMaster(
        sheetid=formula.sheetid, roworder=new_row_order,
        remarks=formula.remarks if formula.remarks is not None else "",
        label=db_label,
        formatid=formula.formatid if formula.formatid is not None else 0,
        formula_string=formula.formula_string
    )

    if db_formula.formula_string is None and formula.value is not None: db_formula.value_entry = models.FormulaValue(value=formula.value)
    if formula.is_public: db_formula.public_flag = models.PublicCell()
    if formula.is_output: db_formula.output_flag = models.OutputCell()
    if tags_to_assign: db_formula.tags = tags_to_assign

    db.add(db_formula)
    try:
        await db.commit()
        response_data = schemas.FormulaMasterReadBasic.model_validate(db_formula).model_dump()
        response_data["label_name"] = db_label.name
        return schemas.FormulaMasterReadBasic(**response_data)
    except IntegrityError as e: await db.rollback(); print(f"Integrity Error during formula creation commit: {e}"); raise HTTPException(status_code=400, detail=f"Error creating formula. Constraint violation.")
    except Exception as e: await db.rollback(); print(f"Error creating formula: {e}"); raise HTTPException(status_code=500, detail="Error creating formula.")


@router.get("/", response_model=List[schemas.FormulaMaster])
async def read_formula_masters(sheet_id: Optional[int] = None, skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """Retrieves a list of formula master entries, optionally filtered by sheet_id."""
    # (Keep implementation as before, uses local _populate helper)
    query = (select(models.FormulaMaster).options(selectinload(models.FormulaMaster.label), selectinload(models.FormulaMaster.format_style), selectinload(models.FormulaMaster.value_entry), selectinload(models.FormulaMaster.result_entry), selectinload(models.FormulaMaster.public_flag), selectinload(models.FormulaMaster.output_flag), selectinload(models.FormulaMaster.tags)))
    if sheet_id is not None: query = query.where(models.FormulaMaster.sheetid == sheet_id)
    query = query.offset(skip).limit(limit).order_by(models.FormulaMaster.sheetid, models.FormulaMaster.roworder)
    result = await db.execute(query)
    db_formulas = result.scalars().unique().all()
    response_list = [await _populate_formula_master_response(f) for f in db_formulas]
    return response_list

@router.get("/{formula_id}", response_model=schemas.FormulaMaster)
async def read_formula_master(formula_id: int, db: AsyncSession = Depends(get_db)):
    """Retrieves a specific formula master entry by ID with related data."""
    # (Keep implementation as before, uses local _populate helper)
    options = [selectinload(m) for m in [models.FormulaMaster.label, models.FormulaMaster.format_style, models.FormulaMaster.value_entry, models.FormulaMaster.result_entry, models.FormulaMaster.public_flag, models.FormulaMaster.output_flag, models.FormulaMaster.tags]]
    db_formula = await db.get(models.FormulaMaster, formula_id, options=options)
    if db_formula is None: raise HTTPException(status_code=404, detail="Formula not found")
    response_schema = await _populate_formula_master_response(db_formula)
    return response_schema

@router.put("/{formula_id}", response_model=schemas.FormulaMasterReadBasic)
async def update_formula_master(formula_id: int, formula_update: schemas.FormulaMasterUpdate, db: AsyncSession = Depends(get_db)):
    """Updates a formula master entry. Handles find-or-create for label name. Handles flag updates."""
    # (Keep implementation as before, uses local get_or_create_label)
    options = [selectinload(m) for m in [models.FormulaMaster.label, models.FormulaMaster.value_entry, models.FormulaMaster.public_flag, models.FormulaMaster.output_flag, models.FormulaMaster.format_style]] # Removed tags for now
    db_formula = await db.get(models.FormulaMaster, formula_id, options=options)
    if not db_formula: raise HTTPException(status_code=404, detail="Formula not found")

    update_data = formula_update.model_dump(exclude_unset=True)
    db_label = db_formula.label
    new_label_id = db_formula.labelid
    label_changed = False

    if 'label_name' in update_data:
        new_label_name = update_data['label_name'].strip()
        if not new_label_name: raise HTTPException(status_code=400, detail="label_name cannot be empty.")
        current_label_name = db_formula.label.name if db_formula.label else None
        if new_label_name != current_label_name:
            label_changed = True
            db_label = await get_or_create_label(new_label_name, db)
            new_label_id = db_label.labelid
            db_formula.label = db_label

    if 'roworder' in update_data and update_data['roworder'] != db_formula.roworder:
         new_row_order = update_data['roworder']
         roworder_check_query = select(models.FormulaMaster.formulaid).filter((models.FormulaMaster.sheetid == db_formula.sheetid) & (models.FormulaMaster.roworder == new_row_order) & (models.FormulaMaster.formulaid != formula_id)).limit(1)
         roworder_check_result = await db.execute(roworder_check_query)
         if roworder_check_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail="Row order already exists in this sheet.")

    if label_changed:
         label_check_query = select(models.FormulaMaster.formulaid).filter((models.FormulaMaster.sheetid == db_formula.sheetid) & (models.FormulaMaster.labelid == new_label_id) & (models.FormulaMaster.formulaid != formula_id)).limit(1)
         label_check_result = await db.execute(label_check_query)
         if label_check_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail="Formula label already exists in this sheet.")

    db_formula.labelid = new_label_id

    if 'value' in update_data and 'formula_string' in update_data:
         if update_data['value'] is not None and update_data['formula_string'] is not None: raise HTTPException(status_code=400, detail="Cannot provide both 'value' and 'formula_string' in update.")
    elif ('value' in update_data and update_data['value'] is not None) and db_formula.formula_string is not None: db_formula.formula_string = None
    elif ('formula_string' in update_data and update_data['formula_string'] is not None) and db_formula.value_entry is not None:
         if db_formula.value_entry: await db.delete(db_formula.value_entry); db_formula.value_entry = None

    allowed_fields = ["roworder", "remarks", "formatid", "formula_string"]
    for key, value in update_data.items():
        if key in allowed_fields and value is not None: setattr(db_formula, key, value)
        elif key == "formula_string" and value is None: db_formula.formula_string = None

    if 'value' in update_data:
        new_value = update_data['value']
        if new_value is not None:
             if db_formula.value_entry: db_formula.value_entry.value = new_value
             else: db_formula.value_entry = models.FormulaValue(value=new_value, formulaid=db_formula.formulaid)
             db_formula.formula_string = None
        else:
             if db_formula.value_entry: await db.delete(db_formula.value_entry); db_formula.value_entry = None

    if 'is_public' in update_data:
         if update_data['is_public'] and not db_formula.public_flag: db_formula.public_flag = models.PublicCell()
         elif not update_data['is_public'] and db_formula.public_flag: await db.delete(db_formula.public_flag); db_formula.public_flag = None
    if 'is_output' in update_data:
         if update_data['is_output'] and not db_formula.output_flag: db_formula.output_flag = models.OutputCell()
         elif not update_data['is_output'] and db_formula.output_flag: await db.delete(db_formula.output_flag); db_formula.output_flag = None

    db.add(db_formula)
    try:
        await db.commit()
        await db.refresh(db_formula, ["label"])
        response_data = schemas.FormulaMasterReadBasic.model_validate(db_formula).model_dump()
        response_data["label_name"] = db_label.name if db_label else None # Use potentially updated label obj
        return schemas.FormulaMasterReadBasic(**response_data)
    except IntegrityError as e: await db.rollback(); print(f"Integrity Error during formula update: {e}"); raise HTTPException(status_code=400, detail=f"Error updating formula. Constraint violation.")
    except Exception as e: await db.rollback(); print(f"Error updating formula {formula_id}: {e}"); raise HTTPException(status_code=500, detail="Error updating formula.")

@router.delete("/{formula_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_formula_master(formula_id: int, db: AsyncSession = Depends(get_db)):
    """Deletes a formula master entry."""
    # (Keep implementation as before)
    db_formula = await db.get(models.FormulaMaster, formula_id)
    if db_formula is None: raise HTTPException(status_code=404, detail="Formula not found")
    try:
        await db.delete(db_formula)
        await db.commit()
        if formula_id in calculation_cache: del calculation_cache[formula_id]
        return None
    except Exception as e: await db.rollback(); print(f"Error deleting formula {formula_id}: {e}"); raise HTTPException(status_code=500, detail="Error deleting formula.")