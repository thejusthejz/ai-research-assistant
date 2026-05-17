from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from agent import run_agent
from rag import create_vector_store

from pypdf import PdfReader

import io

import google.generativeai as genai

# Configure Gemini
genai.configure(
    api_key="AIzaSyCThvfOS40cy5Hkwnn5p38Id-yjlwvjGh0"
)

# Load working model
model = genai.GenerativeModel(
    "models/gemini-2.5-flash"
)

app = FastAPI()

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global vector database
vector_db = None


@app.get("/")
def home():

    return {
        "message": "Gemini RAG Backend Running"
    }


# Upload endpoint
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    global vector_db

    content = await file.read()

    text = ""

    # Handle PDF
    if file.filename.endswith(".pdf"):

        pdf = PdfReader(io.BytesIO(content))

        for page in pdf.pages:

            extracted = page.extract_text()

            if extracted:
                text += extracted + "\n"

    # Handle TXT
    else:

        text = content.decode("utf-8")

    # Create vector database
    vector_db = create_vector_store(text)

    return {
        "message": "Document embedded successfully"
    }


# Chat endpoint
@app.get("/chat")
def chat(q: str):

    global vector_db

    if vector_db is None:
        return {"response": "Please upload a document first."}

    results = vector_db.similarity_search(q, k=2)

    context = "\n".join([doc.page_content for doc in results])

    # send to agent
    response = run_agent(q + "\n\nContext:\n" + context)

    return {"response": response}

    # Prompt
    prompt = f"""
You are an AI Research Assistant.

Answer ONLY using the provided context.

Context:
{context}

Question:
{q}
"""

    try:

        response = model.generate_content(prompt)

        return {
            "response": response.text
        }

    except Exception as e:

        return {
            "response": f"Gemini API Error: {str(e)}"
        }