# seed_db.py

import asyncio
from datetime import date # Import date
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

# Import your database setup and models
from database import SessionLocal, engine, Base
import models

async def seed_data():
    """Clears existing data and populates the database with sample data."""

    print("Starting database seeding...")

    async with engine.begin() as conn:
        print("Deleting existing data (in reverse order of dependency)...")
        # Delete order matters due to foreign keys
        # Start with tables referencing others
        await conn.execute(delete(models.Scenario))
        await conn.execute(delete(models.tags_association_table))
        await conn.execute(delete(models.FormulaValue))
        await conn.execute(delete(models.FormulaResult))
        # await conn.execute(delete(models.FormulaDependency)) # FormulaDependency model removed
        await conn.execute(delete(models.PublicCell))
        await conn.execute(delete(models.OutputCell))
        # Now tables referenced by the above
        await conn.execute(delete(models.FormulaMaster))
        await conn.execute(delete(models.ScenarioMaster))
        await conn.execute(delete(models.Worksheet))
        await conn.execute(delete(models.FormulaLabel))
        await conn.execute(delete(models.Format))
        await conn.execute(delete(models.TagMaster))
        # await conn.execute(delete(models.SymbolMaster)) # SymbolMaster model removed
        print("Existing data deleted.")


    async with SessionLocal() as db:
        try:
            print("Adding sample data...")

            # 1. Formats
            default_format = models.Format(formatstring="###0.00")
            db.add(default_format)
            await db.flush()
            default_format_id = default_format.formatid

            # 2. Worksheets
            sheet_inputs = models.Worksheet(sheetname="Inputs", sheetdesc="Base Input Costs")
            sheet_calcs = models.Worksheet(sheetname="Calculations", sheetdesc="Intermediate Calcs")
            sheet_summary = models.Worksheet(sheetname="Summary", sheetdesc="Final Results")
            sheet_others = models.Worksheet(sheetname="Other Costs", sheetdesc="Other Costs")
            db.add_all([sheet_inputs, sheet_calcs, sheet_summary, sheet_others])
            await db.flush()

            # 3. FormulaLabels
            label_cost_a = models.FormulaLabel(name="Cost A")
            label_cost_b = models.FormulaLabel(name="Cost B")
            label_other_cost = models.FormulaLabel(name="Other Cost 1")
            label_total_input = models.FormulaLabel(name="Total Input")
            label_final_total = models.FormulaLabel(name="Final Total")
            label_vat_rate = models.FormulaLabel(name="VAT Rate")
            label_total_with_vat = models.FormulaLabel(name="Total Inc VAT")
            label_sum_other = models.FormulaLabel(name="Sum Other Costs")
            label_sum_expenses = models.FormulaLabel(name="Sum Expenses")
            db.add_all([
                label_cost_a, label_cost_b, label_other_cost, label_total_input,
                label_final_total, label_vat_rate, label_total_with_vat,
                label_sum_other, label_sum_expenses
            ])
            await db.flush()

            # 4. TagMasters
            tag_expenses = models.TagMaster(tag="Expenses")
            tag_raw_mats = models.TagMaster(tag="Raw Materials")
            db.add_all([tag_expenses, tag_raw_mats])
            await db.flush()

            # 5. FormulaMasters & FormulaValues (Base Values)
            fm_cost_a = models.FormulaMaster(sheetid=sheet_inputs.sheetid, labelid=label_cost_a.labelid, formatid=default_format_id, roworder=1)
            fm_cost_b = models.FormulaMaster(sheetid=sheet_inputs.sheetid, labelid=label_cost_b.labelid, formatid=default_format_id, roworder=2)
            fm_other_cost = models.FormulaMaster(sheetid=sheet_others.sheetid, labelid=label_other_cost.labelid, formatid=default_format_id, roworder=1)
            fm_vat_rate = models.FormulaMaster(sheetid=sheet_inputs.sheetid, labelid=label_vat_rate.labelid, formatid=default_format_id, roworder=3)
            db.add_all([fm_cost_a, fm_cost_b, fm_other_cost, fm_vat_rate])
            await db.flush()

            fv_cost_a = models.FormulaValue(formulaid=fm_cost_a.formulaid, value=100.50)
            fv_cost_b = models.FormulaValue(formulaid=fm_cost_b.formulaid, value=75.25)
            fv_other_cost = models.FormulaValue(formulaid=fm_other_cost.formulaid, value=50.00)
            fv_vat_rate = models.FormulaValue(formulaid=fm_vat_rate.formulaid, value=0.05)
            db.add_all([fv_cost_a, fv_cost_b, fv_other_cost, fv_vat_rate])

            # 6. FormulaMasters (Calculated Formulas)
            fm_total_input = models.FormulaMaster(
                sheetid=sheet_calcs.sheetid, labelid=label_total_input.labelid, formatid=default_format_id, roworder=1,
                formula_string="=[Inputs.Cost A] + [Inputs.Cost B]"
            )
            fm_total_with_vat = models.FormulaMaster(
                sheetid=sheet_calcs.sheetid, labelid=label_total_with_vat.labelid, formatid=default_format_id, roworder=2,
                formula_string="=[Calculations.Total Input] * (1 + [Inputs.VAT Rate])"
            )
            fm_sum_other = models.FormulaMaster(
                sheetid=sheet_summary.sheetid, labelid=label_sum_other.labelid, formatid=default_format_id, roworder=1,
                formula_string="=sum([Other Costs])"
            )
            fm_sum_expenses = models.FormulaMaster(
                 sheetid=sheet_summary.sheetid, labelid=label_sum_expenses.labelid, formatid=default_format_id, roworder=2,
                 formula_string="=sum(#Expenses#)"
            )
            fm_final_total = models.FormulaMaster(
                sheetid=sheet_summary.sheetid, labelid=label_final_total.labelid, formatid=default_format_id, roworder=3,
                formula_string="=[Calculations.Total Input] + [Summary.Sum Other Costs]"
            )
            db.add_all([fm_total_input, fm_total_with_vat, fm_sum_other, fm_sum_expenses, fm_final_total])
            await db.flush()

            # 7. Tags (Associate formulas with tags)
            tags_to_insert = [
                {"formulaid": fm_cost_a.formulaid, "tagid": tag_expenses.tagid},
                {"formulaid": fm_cost_b.formulaid, "tagid": tag_expenses.tagid},
                {"formulaid": fm_cost_a.formulaid, "tagid": tag_raw_mats.tagid},
                {"formulaid": fm_other_cost.formulaid, "tagid": tag_expenses.tagid},
            ]
            if tags_to_insert:
                 await db.execute(models.tags_association_table.insert().values(tags_to_insert))

            # 8. SymbolMaster Removed

            # 9. Scenarios
            print("Adding scenario data...")
            scenario_apr_increase = models.ScenarioMaster(
                name="Price Increase Apr 2025",
                date=date(2025, 4, 15),
                remarks="General price hike",
                active=True
            )
            db.add(scenario_apr_increase)
            await db.flush()

            scenario_values_to_add = [
                models.Scenario(
                    scenarioid=scenario_apr_increase.scenarioid,
                    formulaid=fm_cost_a.formulaid,
                    value=110.0,
                    active=True
                ),
                models.Scenario(
                    scenarioid=scenario_apr_increase.scenarioid,
                    formulaid=fm_vat_rate.formulaid,
                    value=0.06,
                    active=True
                ),
                models.Scenario(
                    scenarioid=scenario_apr_increase.scenarioid,
                    formulaid=fm_cost_b.formulaid,
                    value=80.0,
                    active=False # Inactive change
                ),
            ]
            db.add_all(scenario_values_to_add)
            print(f"Added ScenarioMaster ID {scenario_apr_increase.scenarioid} and {len(scenario_values_to_add)} Scenario values.")

            # Commit all changes
            await db.commit()
            print("Sample data added successfully.")

        except Exception as e:
            await db.rollback()
            print(f"Error during seeding: {e}")
        finally:
             pass # Session closed automatically by 'async with'


if __name__ == "__main__":
    print("Running DB Seeder...")
    asyncio.run(seed_data())
    print("Seeder finished.")