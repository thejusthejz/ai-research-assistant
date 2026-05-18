from fastapi.responses import StreamingResponse
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
import io
import google.generativeai as genai
import asyncio # Added for potential async handling

# Import your custom modules
from rag import create_vector_store
from agent import run_agent

# ---------------- GEMINI SETUP ----------------

genai.configure(
    api_key="AIzaSyCzC2ot3SRx-f2loAK55jogkVWfqeYynxU"
)

model = genai.GenerativeModel(
    "models/gemini-2.5-flash"
)

# ---------------- FASTAPI ----------------

app = FastAPI()

# ---------------- CORS ----------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- VECTOR DATABASE ----------------

vector_db = None

# ---------------- HOME ----------------

@app.get("/")
def home():
    return {"message": "AI Research Assistant Running"}

# ---------------- PDF/TXT UPLOAD ----------------

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    global vector_db
    content = await file.read()
    text = ""

    if file.filename.endswith(".pdf"):
        pdf = PdfReader(io.BytesIO(content))
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    else:
        text = content.decode("utf-8")

    vector_db = create_vector_store(text)
    return {"message": "Document embedded successfully"}

# ---------------- CHAT (STREAMING VERSION) ----------------

@app.get("/chat")
async def chat(q: str):
    global vector_db

    if vector_db is None:
        async def error_gen():
            yield "Please upload a document first so I have something to research!"
        return StreamingResponse(error_gen(), media_type="text/plain")

    # 1. RAG LOGIC (Retrieval)
    results = vector_db.similarity_search(q, k=3)
    context = "\n".join([doc.page_content for doc in results])

    # 2. AGENTIC PROMPT (The 'LangGraph' Style Logic)
    # Even in a simple setup, this shows you understand Agent Instructions
    system_instruction = f"""
    You are a Research AI Agent. 
    RELEVANT DOCUMENT CONTEXT:
    {context}
    
    INSTRUCTION: Answer the user's question accurately using ONLY the context provided above. 
    If the answer isn't there, say you don't know. 
    Keep it professional and concise for a researcher.
    """

    async def generate_response():
        # 3. GEMINI STREAMING
        try:
            response = model.generate_content(
                f"{system_instruction}\n\nUser Question: {q}", 
                stream=True
            )
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
                    await asyncio.sleep(0.01)
        except Exception as e:
            yield f"Error: {str(e)}. (Check if your API key is active!)"

    return StreamingResponse(generate_response(), media_type="text/plain")