import os
import re
import faiss
import numpy as np
from groq import Groq
from sentence_transformers import SentenceTransformer

from core.config import GROQ_API_KEY

# -----------------------------------------
# Config
# -----------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_PATH = os.path.join(BASE_DIR, "..", "docs")
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"

client = Groq(api_key=GROQ_API_KEY)
embed_model = SentenceTransformer(EMBED_MODEL_NAME)


# -----------------------------------------
# Helpers
# -----------------------------------------
def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def chunk_text(text: str, chunk_size=300, overlap=50):
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i : i + chunk_size])
        chunks.append(chunk)

    return chunks


# -----------------------------------------
# Load & Index Docs
# -----------------------------------------
def load_documents():
    documents = []

    for file in os.listdir(DOCS_PATH):
        if file.endswith(".txt"):
            with open(os.path.join(DOCS_PATH, file), "r", encoding="utf-8") as f:
                content = clean_text(f.read())
                chunks = chunk_text(content)

                for chunk in chunks:
                    documents.append({"text": chunk, "source": file})

    return documents


def build_faiss_index(docs):
    embeddings = embed_model.encode([d["text"] for d in docs], convert_to_numpy=True)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    return index, docs


# -----------------------------------------
# Initialize (run once)
# -----------------------------------------
DOCS = load_documents()
FAISS_INDEX, DOC_STORE = build_faiss_index(DOCS)


# -----------------------------------------
# Query Docs RAG
# -----------------------------------------
def ask_docs_rag(question: str) -> str:
    query_embedding = embed_model.encode([question], convert_to_numpy=True)

    distances, indices = FAISS_INDEX.search(query_embedding, k=3)

    if len(indices[0]) == 0:
        return "Information not available"

    context_chunks = []
    for idx in indices[0]:
        context_chunks.append(DOC_STORE[idx]["text"])

    context = "\n".join(context_chunks)

    SYSTEM_PROMPT = """
You are a NON-DIAGNOSTIC healthcare document assistant.

Rules:
- Answer ONLY from the provided documents
- Do NOT add medical advice
- Do NOT infer beyond text
- If answer not clearly present, say exactly:
  "Information not available"
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"""
DOCUMENT CONTEXT:
{context}

QUESTION:
{question}
""",
            },
        ],
        temperature=0,
    )

    answer = response.choices[0].message.content.strip()

    if not answer or len(answer) < 5:
        return "Information not available"

    return answer
