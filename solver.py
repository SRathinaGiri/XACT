# backend/solver.py

import asyncio
import re
from typing import Dict, Any, Optional, List, Tuple, Set
from datetime import date
from asteval import Interpreter
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy.orm import selectinload

import models
# import schemas

# Global Cache for a Single Calculation Run
calculation_cache: Dict[int, float] = {}

# Placeholder for Max Recursion Depth
DEFAULT_MAX_RECURSION = 500

# --- Helper Functions ---
# (Keep all helper functions _clean_ref_name, _resolve_..., _get_..., _transform_formula_string as they were)
def _clean_ref_name(name: str) -> str:
    """Cleans sheet/label names for use as variable names."""
    cleaned = re.sub(r'[\s.\-]+', '_', name)
    cleaned = re.sub(r'[^a-zA-Z0-9_]', '', cleaned)
    if cleaned and cleaned[0].isdigit():
        cleaned = '_' + cleaned
    return f"_REF_{cleaned}" if cleaned else "_invalid_ref_"

async def _resolve_ref_string_to_id(sheet_name: str, label_name: str, db: AsyncSession) -> Optional[int]:
    """Finds the formulaid for a given SheetName.LabelName reference."""
    try:
        query = (
            select(models.FormulaMaster.formulaid)
            .join(models.Worksheet, models.FormulaMaster.sheetid == models.Worksheet.sheetid)
            .join(models.FormulaLabel, models.FormulaMaster.labelid == models.FormulaLabel.labelid)
            .where(models.Worksheet.sheetname == sheet_name)
            .where(models.FormulaLabel.name == label_name)
            .limit(1)
        )
        result = await db.execute(query)
        formula_id = result.scalar_one_or_none()
        if formula_id is None:
             print(f"Warning: Could not resolve reference [{sheet_name}.{label_name}] to a formula ID.")
        return formula_id
    except Exception as e:
        print(f"Error resolving reference [{sheet_name}.{label_name}]: {e}")
        return None

async def _resolve_sheet_name_to_id(sheet_name: str, db: AsyncSession) -> Optional[int]:
    """Finds the sheetid for a given SheetName."""
    try:
        query = select(models.Worksheet.sheetid).where(models.Worksheet.sheetname == sheet_name).limit(1)
        result = await db.execute(query)
        sheet_id = result.scalar_one_or_none()
        if sheet_id is None:
             print(f"Warning: Could not resolve sheet name '{sheet_name}' to a sheet ID.")
        return sheet_id
    except Exception as e:
        print(f"Error resolving sheet name '{sheet_name}': {e}")
        return None

async def _resolve_tag_name_to_id(tag_name: str, db: AsyncSession) -> Optional[int]:
    """Finds the tagid for a given TagName."""
    try:
        query = select(models.TagMaster.tagid).where(models.TagMaster.tag == tag_name).limit(1)
        result = await db.execute(query)
        tag_id = result.scalar_one_or_none()
        if tag_id is None:
             print(f"Warning: Could not resolve tag name '{tag_name}' to a tag ID.")
        return tag_id
    except Exception as e:
        print(f"Error resolving tag name '{tag_name}': {e}")
        return None


async def _get_sheet_formula_ids(sheet_id: int, db: AsyncSession) -> List[int]:
    """Gets all formula IDs belonging to a specific sheet."""
    query = select(models.FormulaMaster.formulaid).where(models.FormulaMaster.sheetid == sheet_id)
    result = await db.execute(query)
    return result.scalars().all()

async def _get_tag_formula_ids(tag_id: int, db: AsyncSession) -> List[int]:
    """Gets all formula IDs associated with a specific tag."""
    query = select(models.tags_association_table.c.formulaid).where(models.tags_association_table.c.tagid == tag_id)
    result = await db.execute(query)
    return result.scalars().all()


async def _transform_formula_string(
    formula_string: str,
    current_formula_id: int,
    ref_map: Dict[str, int],
    db: AsyncSession,
    aeval_instance: Interpreter,
    recursion_depth: int,
    max_depth: int,
    target_date: Optional[date] # Use specific type hint
    ) -> str:
    """
    Transforms formula string:
    1. Replaces [Sheet.Label] with _REF_... variable names.
    2. Replaces sum([Sheet]) / sum(#Tag#) with "(value1+value2+...)".
    Returns the transformed string ready for evaluation.
    """
    transformed_string = formula_string

    # 1. Replace simple references [Sheet.Label] -> _REF_...
    ref_map_simple_names = {}
    pattern_ref = r'\[(.*?)\.(.*?)\]'
    matches_ref = re.findall(pattern_ref, formula_string)
    for sheet_name, label_name in matches_ref:
        original_ref = f"[{sheet_name.strip()}.{label_name.strip()}]"
        ref_key = f"_REF_{_clean_ref_name(sheet_name.strip())}_{_clean_ref_name(label_name.strip())}"
        if ref_key in ref_map and ref_map[ref_key] is not None:
            ref_map_simple_names[original_ref] = ref_key

    for original, transformed in sorted(ref_map_simple_names.items(), key=lambda item: len(item[0]), reverse=True):
        transformed_string = transformed_string.replace(original, transformed)

    # 2. Replace sum([SheetName]) and sum(#TagName#) iteratively
    pattern_sum = r'sum\(\s*(\[.*?\]|\#.*?\#)\s*\)'
    processed_string = transformed_string
    iterations = 0
    max_iterations = 100

    while iterations < max_iterations:
        match = re.search(pattern_sum, processed_string)
        if not match:
            break
        iterations += 1

        full_match_text = match.group(0)
        argument = match.group(1).strip()

        formula_ids_to_sum = []
        if argument.startswith('[') and argument.endswith(']'):
            sheet_name = argument[1:-1].strip()
            sheet_id = await _resolve_sheet_name_to_id(sheet_name, db)
            if sheet_id is not None:
                formula_ids_to_sum = await _get_sheet_formula_ids(sheet_id, db)
        elif argument.startswith('#') and argument.endswith('#'):
            tag_name = argument[1:-1].strip()
            tag_id = await _resolve_tag_name_to_id(tag_name, db)
            if tag_id is not None:
                formula_ids_to_sum = await _get_tag_formula_ids(tag_id, db)

        sum_values = []
        print(f"  Expanding {full_match_text} for formula {current_formula_id}: Found {len(formula_ids_to_sum)} items.")
        ids_to_process = [fid for fid in formula_ids_to_sum if fid != current_formula_id]

        tasks = []
        for fid in ids_to_process:
            tasks.append(get_or_solve_formula(
                fid, aeval_instance, db, recursion_depth + 1, max_depth, target_date
            ))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        for i, res in enumerate(results):
            fid = ids_to_process[i]
            if isinstance(res, Exception):
                print(f"  Error getting value for {fid} within {full_match_text} for {current_formula_id}: {res}")
                sum_values.append("0")
            else:
                sum_values.append(str(res))

        sum_string = f"({'+'.join(sum_values)})" if sum_values else "(0)"
        print(f"  Replacing '{full_match_text}' with '{sum_string}' in formula {current_formula_id}")
        processed_string = processed_string.replace(full_match_text, sum_string, 1)

    if iterations >= max_iterations:
         print(f"ERROR: Exceeded max iterations processing sum() in formula {current_formula_id}. Check for complex nesting or regex issues.")

    transformed_string = processed_string

    if transformed_string.startswith('='):
        transformed_string = transformed_string[1:]

    return transformed_string


# --- Core Recursive Solver Function ---
async def get_or_solve_formula(
    formula_id: int,
    aeval: Interpreter,
    db: AsyncSession,
    recursion_depth: int = 0,
    max_depth: int = DEFAULT_MAX_RECURSION,
    target_date: Optional[date] = None
) -> float:
    if formula_id in calculation_cache:
        return calculation_cache[formula_id]

    if recursion_depth > max_depth:
        print(f"ERROR: Circular reference or excessive depth detected for formula ID {formula_id} at depth {recursion_depth}")
        raise RecursionError(f"Circular reference or excessive depth detected for formula ID {formula_id}")

    formula_master = await db.get(
        models.FormulaMaster,
        formula_id,
        options=[selectinload(models.FormulaMaster.label), selectinload(models.FormulaMaster.worksheet)]
        )

    if not formula_master:
        print(f"ERROR: Formula ID {formula_id} not found.")
        calculation_cache[formula_id] = 0.0
        raise ValueError(f"Formula ID {formula_id} not found.")

    current_value: float = 0.0
    sheet_name_log = formula_master.worksheet.sheetname if formula_master.worksheet else "UnknownSheet"
    label_name_log = formula_master.label.name if formula_master.label else "UnknownLabel"
    formula_name_log = f"[{sheet_name_log}.{label_name_log}]"


    if formula_master.formula_string is None:
        # --- Base value cell ---
        print(f"  Looking up base value for {formula_name_log} using date {target_date}...")
        scenario_value = None
        # Only look for scenarios if a valid date is provided
        # Use today's date if target_date is None for scenario lookup consistency?
        effective_date = target_date if target_date else date.today()

        scenario_query = (
             select(models.Scenario.value)
             .join(models.ScenarioMaster, models.Scenario.scenarioid == models.ScenarioMaster.scenarioid)
             .where(models.Scenario.formulaid == formula_id)
             .where(models.Scenario.active == True)
             .where(models.ScenarioMaster.active == True)
             .where(models.ScenarioMaster.date <= effective_date) # Use effective_date
             .order_by(models.ScenarioMaster.date.desc())
             .limit(1)
        )
        result = await db.execute(scenario_query)
        scenario_value = result.scalar_one_or_none()

        if scenario_value is not None:
             current_value = scenario_value
             print(f"  Using Scenario value for {formula_name_log}: {current_value}")
        else:
             value_entry = await db.get(models.FormulaValue, formula_id)
             if value_entry:
                  current_value = value_entry.value
                  print(f"  Using Default value for {formula_name_log}: {current_value}")
             else:
                  print(f"  WARNING: No Scenario or Default value found in FormulaValues for {formula_name_log}. Defaulting to 0.")
                  current_value = 0.0

    else:
        # --- Formula cell ---
        # (Logic remains the same as previous version - pre-compute, transform, eval)
        print(f"Calculating formula for {formula_name_log} (Depth: {recursion_depth})...")
        raw_formula_string = formula_master.formula_string

        ref_to_id_map = await _find_and_resolve_refs(raw_formula_string, db)
        # print(f"  Resolved refs for {formula_name_log}: {ref_to_id_map}")

        eval_symtable = {}
        # print(f"  Solving dependencies for {formula_name_log}...")
        has_unresolved_dependencies = False
        tasks = {}
        for ref_name, dep_formula_id in ref_to_id_map.items():
            if dep_formula_id is not None:
                 tasks[ref_name] = get_or_solve_formula(
                     dep_formula_id, aeval, db, recursion_depth + 1, max_depth, target_date
                 )
            else:
                 eval_symtable[ref_name] = 0.0
                 has_unresolved_dependencies = True

        dependency_results = await asyncio.gather(*tasks.values(), return_exceptions=True)

        dep_keys = list(tasks.keys())
        for i, res in enumerate(dependency_results):
             ref_name = dep_keys[i]
             dep_formula_id = ref_to_id_map[ref_name]
             if isinstance(res, Exception):
                  print(f"  Error solving dependency {ref_name} ({dep_formula_id}) for {formula_name_log}: {res}")
                  eval_symtable[ref_name] = 0.0
                  has_unresolved_dependencies = True
             else:
                  eval_symtable[ref_name] = res

        # print(f"  Transforming formula string for {formula_name_log}...")
        try:
            transformed_string = await _transform_formula_string(
                raw_formula_string, formula_id, ref_to_id_map, db, aeval, recursion_depth, max_depth, target_date
            )
            # print(f"  Transformed string for {formula_name_log}: {transformed_string}")
        except Exception as e:
             print(f"  ERROR transforming formula string for {formula_name_log}: {e}")
             transformed_string = "0"
             has_unresolved_dependencies = True

        if not transformed_string.strip():
             print(f"  WARNING: Formula string for {formula_name_log} became empty after transformation.")
             current_value = 0.0
        elif has_unresolved_dependencies:
             print(f"  WARNING: Skipping evaluation for {formula_name_log} due to unresolved dependencies or errors.")
             current_value = 0.0
        else:
             try:
                 current_value = aeval.eval(transformed_string, symtable=eval_symtable)
                 current_value = float(current_value) if current_value is not None else 0.0
                 # print(f"  Eval result for {formula_name_log}: {current_value}")
             except Exception as e:
                 print(f"  ERROR evaluating formula {formula_name_log} ('{transformed_string}'): {e}")
                 current_value = 0.0

    # Cache and return
    calculation_cache[formula_id] = current_value
    print(f"  Result for {formula_name_log} cached: {current_value}")
    return current_value


# --- Top-Level Recalculation Function ---
async def recalculate_all(db: AsyncSession, target_date: Optional[date] = None): # Use specific date type hint
    """
    Performs a full recalculation of all formulas for a given target date.
    """
    calc_date = target_date if target_date else date.today()
    print(f"Starting recalculation for date: {calc_date}...")
    calculation_cache.clear()

    count_query = select(func.count(models.FormulaMaster.formulaid))
    result = await db.execute(count_query)
    total_formulas = result.scalar_one_or_none() or DEFAULT_MAX_RECURSION
    print(f"Total formulas found: {total_formulas}")

    aeval = Interpreter()
    print("Asteval interpreter created.")

    all_formula_ids_query = select(models.FormulaMaster.formulaid) # Corrected query (no options)
    result = await db.execute(all_formula_ids_query)
    all_formula_ids = result.scalars().all()
    print(f"Found {len(all_formula_ids)} formula IDs to process.")

    final_results: Dict[int, float] = {}
    print("Solving formulas...")

    # Simple sequential loop
    for fid in all_formula_ids:
        if fid not in calculation_cache:
            try:
                await get_or_solve_formula(
                    formula_id=fid, aeval=aeval, db=db,
                    recursion_depth=0, max_depth=total_formulas, target_date=calc_date # Pass date
                )
            except Exception as e:
                print(f"FATAL: Unhandled error processing formula ID {fid}: {e}")
                if fid not in calculation_cache:
                     calculation_cache[fid] = 0.0

    final_results = calculation_cache.copy()
    print(f"Calculation phase complete. {len(final_results)} values computed/cached.")

    # --- Update FormulaResults table ---
    print(f"Saving {len(final_results)} results to FormulaResults table...")
    # Perform DELETE and INSERT directly on the session 'db'
    # Rely on the 'get_db' dependency manager to handle commit/rollback
    if final_results:
        # Clear existing results first
        await db.execute(delete(models.FormulaResult))

        if final_results: # Check again after potential errors during calculation
            # Bulk insert new results
            await db.execute(
                 models.FormulaResult.__table__.insert(),
                 [{'formulaid': fid, 'value': val} for fid, val in final_results.items()]
            )
            print(f"Issued DELETE and INSERT for {len(final_results)} results.")
        else:
            print("No valid results to save after solving.")
            await db.execute(delete(models.FormulaResult))

    else:
        print("No results generated, clearing FormulaResults table.")
        await db.execute(delete(models.FormulaResult))

    # --- ADDING EXPLICIT COMMIT HERE ---
    try:
        await db.commit()
        print("Explicit commit successful after saving results.")
    except Exception as commit_error:
        print(f"ERROR during explicit commit: {commit_error}")
        # Rollback might happen automatically via get_db, but try explicitly too
        try:
            await db.rollback()
            print("Explicit rollback attempted after commit error.")
        except Exception as rollback_error:
            print(f"ERROR during explicit rollback: {rollback_error}")
    # -----------------------------------

    print("Recalculation function finished.")
    return len(final_results)