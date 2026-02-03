from fastapi import FastAPI
from db.db import engine
from models.clinical import Base
from routes.clinical_routes import router as clinical_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Healthcare Clinical Assistant (Non-Diagnostic)")

app.include_router(clinical_router)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Healthcare Clinical Assistant API"}
