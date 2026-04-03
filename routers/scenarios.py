# routers/scenarios.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError
from typing import List, Optional
from datetime import date

import models
import schemas
from database import get_db

router = APIRouter(
    prefix="/scenarios",
    tags=["Scenarios"],
    responses={404: {"description": "Not found"}},
)

# --- ScenarioMaster Endpoints ---
@router.post("/", response_model=schemas.ScenarioMasterReadBasic, status_code=status.HTTP_201_CREATED)
async def create_scenario_master(scenario_master: schemas.ScenarioMasterCreate, db: AsyncSession = Depends(get_db)):
    # (Keep implementation as before)
    existing_scenario_query = select(models.ScenarioMaster).filter(models.ScenarioMaster.name == scenario_master.name, models.ScenarioMaster.date == scenario_master.date)
    existing_scenario_result = await db.execute(existing_scenario_query)
    if existing_scenario_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Scenario with name '{scenario_master.name}' and date '{scenario_master.date}' already exists.")
    db_scenario_master = models.ScenarioMaster(**scenario_master.model_dump())
    db.add(db_scenario_master)
    try: await db.commit(); return schemas.ScenarioMasterReadBasic.model_validate(db_scenario_master)
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail=f"Scenario name/date combination likely exists.")
    except Exception as e: await db.rollback(); print(f"Error creating scenario master: {e}"); raise HTTPException(status_code=500, detail="Error creating scenario master.")

@router.get("/", response_model=List[schemas.ScenarioMasterReadBasic])
async def read_scenario_masters(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    # (Keep implementation as before)
    query = select(models.ScenarioMaster).offset(skip).limit(limit).order_by(models.ScenarioMaster.date.desc())
    result = await db.execute(query)
    masters = result.scalars().all()
    return [schemas.ScenarioMasterReadBasic.model_validate(m) for m in masters]

@router.get("/{scenario_id}", response_model=schemas.ScenarioMaster)
async def read_scenario_master(scenario_id: int, db: AsyncSession = Depends(get_db)):
    # (Keep implementation as before)
    query = select(models.ScenarioMaster).where(models.ScenarioMaster.scenarioid == scenario_id).options(selectinload(models.ScenarioMaster.scenario_values))
    result = await db.execute(query)
    db_scenario_master = result.scalar_one_or_none()
    if db_scenario_master is None: raise HTTPException(status_code=404, detail="Scenario master not found")
    return schemas.ScenarioMaster.model_validate(db_scenario_master)

@router.put("/{scenario_id}", response_model=schemas.ScenarioMasterReadBasic)
async def update_scenario_master(scenario_id: int, scenario_update: schemas.ScenarioMasterCreate, db: AsyncSession = Depends(get_db)):
    # (Keep implementation as before)
    db_scenario_master = await db.get(models.ScenarioMaster, scenario_id)
    if db_scenario_master is None: raise HTTPException(status_code=404, detail="Scenario master not found")
    if scenario_update.name != db_scenario_master.name or scenario_update.date != db_scenario_master.date:
         existing_scenario_query = select(models.ScenarioMaster).filter(models.ScenarioMaster.name == scenario_update.name, models.ScenarioMaster.date == scenario_update.date, models.ScenarioMaster.scenarioid != scenario_id)
         existing_scenario_result = await db.execute(existing_scenario_query)
         if existing_scenario_result.scalar_one_or_none(): raise HTTPException(status_code=400, detail=f"Another scenario with name '{scenario_update.name}' and date '{scenario_update.date}' already exists.")
    update_data = scenario_update.model_dump(exclude_unset=True)
    for key, value in update_data.items(): setattr(db_scenario_master, key, value)
    db.add(db_scenario_master)
    try: await db.commit(); return schemas.ScenarioMasterReadBasic.model_validate(db_scenario_master)
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail=f"Scenario name/date combination likely exists.")
    except Exception as e: await db.rollback(); print(f"Error updating scenario master {scenario_id}: {e}"); raise HTTPException(status_code=500, detail="Error updating scenario master.")

@router.delete("/{scenario_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scenario_master(scenario_id: int, db: AsyncSession = Depends(get_db)):
    # (Keep implementation as before)
    db_scenario_master = await db.get(models.ScenarioMaster, scenario_id)
    if db_scenario_master is None: raise HTTPException(status_code=404, detail="Scenario master not found")
    try: await db.delete(db_scenario_master); await db.commit(); return None
    except Exception as e: await db.rollback(); print(f"Error deleting scenario master {scenario_id}: {e}"); raise HTTPException(status_code=500, detail="Error deleting scenario master.")


# --- Scenario Value Endpoints ---
# Note: Path relative to router prefix ("/scenarios")
@router.post("/{scenario_id}/values", response_model=schemas.Scenario, status_code=status.HTTP_201_CREATED)
async def create_scenario_value(scenario_id: int, scenario_value: schemas.ScenarioCreate, db: AsyncSession = Depends(get_db)):
    # (Keep implementation as before)
    master = await db.get(models.ScenarioMaster, scenario_id);
    if not master: raise HTTPException(status_code=404, detail="Scenario master not found")
    formula = await db.get(models.FormulaMaster, scenario_value.formulaid)
    if not formula: raise HTTPException(status_code=404, detail="Formula master not found")
    if formula.formula_string is not None: raise HTTPException(status_code=400, detail=f"Scenarios can only be applied to base value cells (Formula ID: {scenario_value.formulaid}), not cells with formulas.")
    existing_entry = await db.get(models.Scenario, (scenario_value.formulaid, scenario_id))
    if existing_entry: raise HTTPException(status_code=400, detail="Scenario value for this formula already exists in this scenario. Use PUT to update.")
    db_scenario_value = models.Scenario(scenarioid=scenario_id, **scenario_value.model_dump())
    db.add(db_scenario_value)
    try: await db.commit(); await db.refresh(db_scenario_value); return db_scenario_value
    except IntegrityError: await db.rollback(); raise HTTPException(status_code=400, detail="Failed to add scenario value. Potential conflict.")
    except Exception as e: await db.rollback(); print(f"Error creating scenario value: {e}"); raise HTTPException(status_code=500, detail="Error creating scenario value.")

@router.put("/{scenario_id}/values/{formula_id}", response_model=schemas.Scenario)
async def update_scenario_value(scenario_id: int, formula_id: int, scenario_update: schemas.ScenarioUpdate, db: AsyncSession = Depends(get_db)):
    # (Keep implementation as before)
    db_scenario_value = await db.get(models.Scenario, (formula_id, scenario_id))
    if not db_scenario_value: raise HTTPException(status_code=404, detail="Scenario value entry not found")
    update_data = scenario_update.model_dump(exclude_unset=True)
    if not update_data: raise HTTPException(status_code=400, detail="No update data provided.")
    for key, value in update_data.items(): setattr(db_scenario_value, key, value)
    db.add(db_scenario_value)
    try: await db.commit(); await db.refresh(db_scenario_value); return db_scenario_value
    except Exception as e: await db.rollback(); print(f"Error updating scenario value ({scenario_id}, {formula_id}): {e}"); raise HTTPException(status_code=500, detail="Error updating scenario value.")

@router.delete("/{scenario_id}/values/{formula_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scenario_value(scenario_id: int, formula_id: int, db: AsyncSession = Depends(get_db)):
    # (Keep implementation as before)
    db_scenario_value = await db.get(models.Scenario, (formula_id, scenario_id))
    if not db_scenario_value: raise HTTPException(status_code=404, detail="Scenario value entry not found")
    try: await db.delete(db_scenario_value); await db.commit(); return None
    except Exception as e: await db.rollback(); print(f"Error deleting scenario value ({scenario_id}, {formula_id}): {e}"); raise HTTPException(status_code=500, detail="Error deleting scenario value.")