# backend/models.py

from sqlalchemy import (Column, Integer, String, Float, ForeignKey,
                        UniqueConstraint, Boolean, Text, Table, PrimaryKeyConstraint,
                        Date)
from sqlalchemy.orm import relationship
# --- Corrected Import ---
from database import Base # Use absolute import (NO leading dot)
# ------------------------

# --- Association Table for Many-to-Many between FormulaMaster and TagMaster ---
tags_association_table = Table(
    "tags",
    Base.metadata,
    Column("formulaid", Integer, ForeignKey("formulamaster.formulaid"), primary_key=True),
    Column("tagid", Integer, ForeignKey("tagmaster.tagid"), primary_key=True),
)

# --- Models ---

class Worksheet(Base):
    __tablename__ = "worksheet"
    sheetid = Column(Integer, primary_key=True, index=True)
    sheetname = Column(String, unique=True, nullable=False, index=True)
    sheetdesc = Column(String, nullable=False, default='')
    parentsheetid = Column(Integer, nullable=False, default=0, index=True)

    formulas = relationship("FormulaMaster", back_populates="worksheet")


class Format(Base):
    __tablename__ = "format"
    formatid = Column(Integer, primary_key=True)
    formatstring = Column(String, unique=True, nullable=False)

    formulas = relationship("FormulaMaster", back_populates="format_style")


class FormulaLabel(Base):
    __tablename__ = "formulalabels"
    labelid = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)

    formulas = relationship("FormulaMaster", back_populates="label")


class TagMaster(Base):
    __tablename__ = "tagmaster"
    tagid = Column(Integer, primary_key=True)
    tag = Column(String, unique=True, nullable=False)

    formulas = relationship(
        "FormulaMaster",
        secondary=tags_association_table,
        back_populates="tags"
    )


class FormulaMaster(Base):
    __tablename__ = "formulamaster"
    formulaid = Column(Integer, primary_key=True)
    sheetid = Column(Integer, ForeignKey("worksheet.sheetid"), nullable=False)
    roworder = Column(Integer, nullable=False)
    remarks = Column(String, nullable=False, default='')
    labelid = Column(Integer, ForeignKey("formulalabels.labelid"), nullable=False)
    formatid = Column(Integer, ForeignKey("format.formatid"), nullable=False, default=0)
    formula_string = Column(Text, nullable=True)

    # Relationships
    worksheet = relationship("Worksheet", back_populates="formulas")
    label = relationship("FormulaLabel", back_populates="formulas")
    format_style = relationship("Format", back_populates="formulas")
    value_entry = relationship("FormulaValue", back_populates="master", uselist=False, cascade="all, delete-orphan")
    result_entry = relationship("FormulaResult", back_populates="master", uselist=False, cascade="all, delete-orphan")
    public_flag = relationship("PublicCell", back_populates="master", uselist=False, cascade="all, delete-orphan")
    output_flag = relationship("OutputCell", back_populates="master", uselist=False, cascade="all, delete-orphan")
    tags = relationship(
        "TagMaster",
        secondary=tags_association_table,
        back_populates="formulas"
    )
    scenario_entries = relationship("Scenario", back_populates="formula_master", cascade="all, delete-orphan")

    # Constraints based on xact.sql indexes
    __table_args__ = (
        UniqueConstraint('sheetid', 'labelid', name='sheetformula'),
        UniqueConstraint('sheetid', 'roworder', name='sheetrows'),
    )


class FormulaValue(Base):
    __tablename__ = "formulavalues"
    formulaid = Column(Integer, ForeignKey("formulamaster.formulaid"), primary_key=True)
    value = Column(Float, nullable=False, default=0.0)

    master = relationship("FormulaMaster", back_populates="value_entry")


class FormulaResult(Base):
    __tablename__ = "formularesults"
    formulaid = Column(Integer, ForeignKey("formulamaster.formulaid"), primary_key=True)
    value = Column(Float, nullable=False, default=0.0)

    master = relationship("FormulaMaster", back_populates="result_entry")


# --- FormulaDependency removed ---


class PublicCell(Base):
    __tablename__ = "publiccells"
    formulaid = Column(Integer, ForeignKey("formulamaster.formulaid"), primary_key=True)
    master = relationship("FormulaMaster", back_populates="public_flag")


class OutputCell(Base):
    __tablename__ = "outputcells"
    formulaid = Column(Integer, ForeignKey("formulamaster.formulaid"), primary_key=True)
    master = relationship("FormulaMaster", back_populates="output_flag")


# --- SymbolMaster removed ---


class ScenarioMaster(Base):
    __tablename__ = "scenariomaster"
    scenarioid = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    date = Column(Date, nullable=False)
    remarks = Column(String, nullable=False, default='')
    active = Column(Boolean, nullable=False, default=True)

    scenario_values = relationship("Scenario", back_populates="scenario_master", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint('name', 'date', name='scenarioname'),
    )


class Scenario(Base):
    __tablename__ = "scenario"
    formulaid = Column(Integer, ForeignKey("formulamaster.formulaid"), primary_key=True)
    scenarioid = Column(Integer, ForeignKey("scenariomaster.scenarioid"), primary_key=True)
    value = Column(Float, nullable=False, default=0.0)
    active = Column(Boolean, nullable=False, default=True)

    scenario_master = relationship("ScenarioMaster", back_populates="scenario_values")
    formula_master = relationship("FormulaMaster", back_populates="scenario_entries")