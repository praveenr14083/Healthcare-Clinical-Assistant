import streamlit as st
import requests

API_BASE = "http://localhost:8000/clinical"

st.set_page_config(page_title="Clinical App", layout="centered")

st.title("🩺 Clinical Management")

# -------------------------
# Tabs
# -------------------------
tab1, tab2, tab3 = st.tabs(
    ["❓ Ask Patient Question", "📝 Data Entry", "📄 Ask Document Question"]
)

# =========================
# TAB 1: ASK PATIENT QUESTION
# =========================
with tab1:
    st.header("Ask Patient Question")

    patient_id = st.number_input("Patient ID", step=1, key="ask_patient_id")
    question = st.text_area("Question", key="patient_question")

    if st.button("Ask Patient Question"):
        with st.spinner("Thinking..."):
            res = requests.post(
                f"{API_BASE}/ask",
                json={"patient_id": patient_id, "question": question},
            )

            if res.status_code == 200:
                st.subheader("Answer")
                st.write(res.json()["answer"])
            else:
                st.error("Failed to get answer")

# =========================
# TAB 2: DATA ENTRY
# =========================
with tab2:
    st.header("Data Entry")

    with st.expander("➕ Add Patient"):
        name = st.text_input("Patient Name")

        if st.button("Create Patient"):
            res = requests.post(f"{API_BASE}/patient", json={"name": name})
            st.success(res.json())

    with st.expander("➕ Add Visit"):
        patient_id = st.number_input("Patient ID", step=1, key="visit_patient_id")
        visit_date = st.date_input("Visit Date")

        if st.button("Create Visit"):
            res = requests.post(
                f"{API_BASE}/visit",
                json={"patient_id": patient_id, "visit_date": str(visit_date)},
            )
            st.success(res.json())

    with st.expander("➕ Add Prescription"):
        visit_id = st.number_input("Visit ID", step=1)
        medication = st.text_input("Medication")

        if st.button("Create Prescription"):
            res = requests.post(
                f"{API_BASE}/prescription",
                json={"visit_id": visit_id, "medication": medication},
            )
            st.success(res.json())

    with st.expander("➕ Add Insurance"):
        patient_id = st.number_input("Insurance Patient ID", step=1)
        plan_name = st.text_input("Plan Name")

        if st.button("Create Insurance"):
            res = requests.post(
                f"{API_BASE}/insurance",
                json={"patient_id": patient_id, "plan_name": plan_name},
            )
            st.success(res.json())

# =========================
# TAB 3: ASK DOCUMENT QUESTION
# =========================
with tab3:
    st.header("Ask Document Question")

    st.caption(
        "Questions answered strictly from hospital policies, insurance rules, "
        "and treatment guideline documents."
    )

    doc_question = st.text_area("Document Question", key="doc_question")

    if st.button("Ask Document Question"):
        with st.spinner("Searching documents..."):
            res = requests.post(
                f"{API_BASE}/docs/ask",
                json={"question": doc_question},
            )

            if res.status_code == 200:
                st.subheader("Answer")
                st.write(res.json()["answer"])
            else:
                st.error("Failed to get answer")
