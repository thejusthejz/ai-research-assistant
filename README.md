# AI Research Assistant 🤖📚
**A simple, full-stack RAG Agent built with React, FastAPI, and Gemini.**

## 🌟 Overview
This project is a beginner-friendly AI Research Assistant designed to help users interact with their PDF documents. It uses **Retrieval-Augmented Generation (RAG)** to ensure the AI only answers based on the uploaded data, preventing hallucinations and ensuring data integrity.

## 🛠️ The Tech Stack
* **Frontend:** React.js + Vite + Tailwind CSS (Streaming UI)
* **Backend:** FastAPI (Python)
* **LLM:** Google Gemini 2.5 Flash
* **Vector Database:** ChromaDB
* **Orchestration:** LangGraph (Agentic Workflow logic)
* **Embeddings:** HuggingFace (all-MiniLM-L6-v2)



## 🚀 Key Features
* **PDF Knowledge Base:** Upload and index documents in real-time.
* **Contextual RAG:** Semantic search ensures the AI stays "grounded" in your document.
* **Streaming Responses:** A ChatGPT-like typing experience using Server-Sent Events (SSE).
* **Agentic Reasoning:** Uses LangGraph-style logic to process queries through a retrieval-reasoning loop.

## ⚙️ How to Run Locally

### 1. Backend Setup
```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --reload
