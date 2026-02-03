from sqlalchemy.orm import Session
from models.clinical import Patient, Visit, Prescription, Insurance

from rag.patient_rag import patient_rag_answer
from rag.docs_rag import ask_docs_rag


# ---------- CREATE DATA ----------


def create_patient(db: Session, name: str):
    patient = Patient(name=name)
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def create_visit(db: Session, patient_id: int, visit_date):
    visit = Visit(patient_id=patient_id, visit_date=visit_date)
    db.add(visit)
    db.commit()
    db.refresh(visit)
    return visit


def create_prescription(db: Session, visit_id: int, medication: str):
    prescription = Prescription(visit_id=visit_id, medication=medication)
    db.add(prescription)
    db.commit()
    db.refresh(prescription)
    return prescription


def create_insurance(db: Session, patient_id: int, plan_name: str):
    insurance = Insurance(patient_id=patient_id, plan_name=plan_name)
    db.add(insurance)
    db.commit()
    db.refresh(insurance)
    return insurance


# ---------- ASK QUESTIONS ----------


def ask_patient_question(db: Session, patient_id: int, question: str) -> str:
    """
    Answers questions strictly from patient database records
    """
    return patient_rag_answer(db, patient_id, question)


def ask_document_question(question: str) -> str:
    """
    Answers questions strictly from hospital / insurance / treatment documents
    """
    if not question or not question.strip():
        return "Information not available"

    return ask_docs_rag(question)
