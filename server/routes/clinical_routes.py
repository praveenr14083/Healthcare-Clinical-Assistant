from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.depends import get_db

from schemas.clinical import (
    PatientCreate,
    VisitCreate,
    PrescriptionCreate,
    InsuranceCreate,
    AskPatientQuestion,
    AskPatientAnswer,
    AskDocsQuestion,
    AskDocsAnswer,
)

from services.clinical_service import (
    create_patient,
    create_visit,
    create_prescription,
    create_insurance,
    ask_patient_question,
    ask_document_question,
)

router = APIRouter(prefix="/clinical", tags=["Clinical"])


# ---------- CREATE DATA ----------


@router.post("/patient")
def add_patient(payload: PatientCreate, db: Session = Depends(get_db)):
    return create_patient(db, payload.name)


@router.post("/visit")
def add_visit(payload: VisitCreate, db: Session = Depends(get_db)):
    return create_visit(db, payload.patient_id, payload.visit_date)


@router.post("/prescription")
def add_prescription(payload: PrescriptionCreate, db: Session = Depends(get_db)):
    return create_prescription(db, payload.visit_id, payload.medication)


@router.post("/insurance")
def add_insurance(payload: InsuranceCreate, db: Session = Depends(get_db)):
    return create_insurance(db, payload.patient_id, payload.plan_name)


# ---------- ASK QUESTIONS ----------


@router.post("/ask", response_model=AskPatientAnswer)
def ask_patient(payload: AskPatientQuestion, db: Session = Depends(get_db)):
    answer = ask_patient_question(
        db=db,
        patient_id=payload.patient_id,
        question=payload.question,
    )
    return {"answer": answer}


@router.post("/docs/ask", response_model=AskDocsAnswer)
def ask_docs(payload: AskDocsQuestion):
    answer = ask_document_question(payload.question)
    return {"answer": answer}
