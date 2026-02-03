from pydantic import BaseModel
from datetime import date


# ---------- CREATE DATA ----------


class PatientCreate(BaseModel):
    name: str


class VisitCreate(BaseModel):
    patient_id: int
    visit_date: date


class PrescriptionCreate(BaseModel):
    visit_id: int
    medication: str


class InsuranceCreate(BaseModel):
    patient_id: int
    plan_name: str


# ---------- ASK QUESTION ----------


class AskPatientQuestion(BaseModel):
    patient_id: int
    question: str


class AskPatientAnswer(BaseModel):
    answer: str


class AskDocsQuestion(BaseModel):
    question: str


class AskDocsAnswer(BaseModel):
    answer: str
