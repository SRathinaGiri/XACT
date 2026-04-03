# backend/schemas.py
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import date

# --- Worksheet Schemas ---
class WorksheetCreate(BaseModel):
    sheetname: str
    sheetdesc: str = ""
    parentsheetid: int = 0

class WorksheetBase(WorksheetCreate):
    sheetid: int
    model_config = ConfigDict(from_attributes=True)

class Worksheet(WorksheetBase):
    pass

# --- Format Schemas ---
class FormatBase(BaseModel):
    formatstring: str

class FormatCreate(FormatBase):
    pass

class Format(FormatBase):
    formatid: int
    model_config = ConfigDict(from_attributes=True)

# --- FormulaLabel Schemas ---
class FormulaLabelBase(BaseModel):
    name: str

class FormulaLabelCreate(FormulaLabelBase):
    pass

class FormulaLabel(FormulaLabelBase):
    labelid: int
    model_config = ConfigDict(from_attributes=True)

# --- TagMaster Schemas ---
class TagMasterBase(BaseModel):
    tag: str

class TagMasterCreate(TagMasterBase):
    pass

class TagMaster(TagMasterBase):
    tagid: int
    model_config = ConfigDict(from_attributes=True)


# --- FormulaValue Schemas ---
class FormulaValueBase(BaseModel):
    value: float

class FormulaValueCreate(FormulaValueBase):
    pass

class FormulaValue(FormulaValueBase):
    formulaid: int
    model_config = ConfigDict(from_attributes=True)

# --- FormulaResult Schemas ---
class FormulaResultBase(BaseModel):
    value: float

class FormulaResult(FormulaResultBase):
    formulaid: int
    model_config = ConfigDict(from_attributes=True)

# --- Scenario Schemas ---
class ScenarioBase(BaseModel):
    formulaid: int
    scenarioid: int
    value: float
    active: bool = True

class ScenarioCreate(BaseModel):
    formulaid: int
    value: float
    active: bool = True

class ScenarioUpdate(BaseModel):
    value: Optional[float] = None
    active: Optional[bool] = None

class Scenario(ScenarioBase):
    model_config = ConfigDict(from_attributes=True)

class ScenarioMasterBase(BaseModel):
    name: str
    date: date
    remarks: str = ""
    active: bool = True

class ScenarioMasterCreate(ScenarioMasterBase):
    pass

class ScenarioMasterReadBasic(ScenarioMasterBase):
    scenarioid: int
    model_config = ConfigDict(from_attributes=True)

class ScenarioMaster(ScenarioMasterBase):
    scenarioid: int
    scenario_values: List[Scenario] = []
    model_config = ConfigDict(from_attributes=True)


# --- FormulaMaster Schemas ---
class FormulaMasterBase(BaseModel):
    sheetid: int
    remarks: Optional[str] = None
    label_name: Optional[str] = None
    formatid: Optional[int] = None
    formula_string: Optional[str] = None
    value: Optional[float] = None


class FormulaMasterCreate(FormulaMasterBase):
    sheetid: int
    label_name: str
    formatid: int = 0
    is_public: bool = False
    is_output: bool = False
    tag_ids: List[int] = Field(default_factory=list)
    # roworder auto-calculated


# Schema for Update
class FormulaMasterUpdate(BaseModel):
    roworder: Optional[int] = None
    remarks: Optional[str] = None
    formatid: Optional[int] = None
    label_name: Optional[str] = None
    formula_string: Optional[str] = None
    value: Optional[float] = None
    # --- ADDED Flags for Update ---
    is_public: Optional[bool] = None
    is_output: Optional[bool] = None
    # -----------------------------
    # TODO: Add tag_ids later if needed for update

    model_config = ConfigDict(extra='forbid')


# Basic Read Schema
class FormulaMasterReadBasic(BaseModel):
    formulaid: int
    sheetid: int
    roworder: int
    labelid: int
    formatid: int
    remarks: Optional[str] = None
    formula_string: Optional[str] = None
    label_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

# Full Read Schema
class FormulaMaster(FormulaMasterReadBasic):
    label: Optional[FormulaLabel] = None
    format_style: Optional[Format] = None
    value_entry: Optional[FormulaValue] = None
    result_entry: Optional[FormulaResult] = None
    is_public: bool = False
    is_output: bool = False
    tags: List[TagMaster] = []
    # model_config inherited

# --- Worksheet schema update ---
class WorksheetWithFormulas(Worksheet):
     formulas: List[FormulaMaster] = []
     model_config = ConfigDict(from_attributes=True)