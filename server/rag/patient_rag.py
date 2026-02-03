from groq import Groq
from sqlalchemy.orm import Session
from sqlalchemy import text
import re
from core.config import GROQ_API_KEY

# -------------------------------------------------
# LLM Client
# -------------------------------------------------
client = Groq(api_key=GROQ_API_KEY)

# -------------------------------------------------
# System Prompt (Healthcare Safe)
# -------------------------------------------------
SYSTEM_PROMPT = """
You are a NON-DIAGNOSTIC healthcare assistant.

Rules:
- Answer ONLY from database results
- Do NOT diagnose diseases
- Do NOT suggest treatment
- If data is missing, say exactly: "Information not available"
- Be clear and concise
"""


# -------------------------------------------------
# STEP 1: Clean SQL from LLM Output
# -------------------------------------------------
def clean_sql(sql: str) -> str:
    sql = re.sub(r"```sql", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"```", "", sql)
    return sql.strip()


# -------------------------------------------------
# STEP 2: Convert Question → SQL (LLM)
# -------------------------------------------------
def question_to_sql(question: str, patient_id: int) -> str:
    prompt = f"""
You are a SQLite expert working with healthcare data.

Tables:
patients(id, name)
visits(id, patient_id, visit_date)
prescriptions(id, visit_id, medication)
insurance(id, patient_id, plan_name)

Rules:
- Use ONLY the tables listed
- Filter results using patient_id = {patient_id}
- Do NOT hallucinate columns
- Do NOT diagnose or infer medical conditions
- Output ONLY SQL

Question:
{question}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
    )

    return clean_sql(response.choices[0].message.content)


# -------------------------------------------------
# STEP 3: Execute SQL on Database
# -------------------------------------------------
def run_sql(db: Session, sql: str):
    result = db.execute(text(sql))
    return result.fetchall()


# -------------------------------------------------
# STEP 4: Explain Database Result (LLM)
# -------------------------------------------------
def explain_result(question: str, result) -> str:
    prompt = f"""
Question:
{question}

Result:
{result}

Explain the result in simple words.

Rules:
- Do NOT mention SQL or databases
- Do NOT add medical advice
- If result is empty, say "Information not available"
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )

    return response.choices[0].message.content.strip()


# -------------------------------------------------
# STEP 5: Unified RAG Pipeline
# -------------------------------------------------
def patient_rag_answer(db: Session, patient_id: int, question: str) -> str:
    sql_query = question_to_sql(question, patient_id)
    db_result = run_sql(db, sql_query)
    explanation = explain_result(question, db_result)
    return explanation
