from typing import TypedDict, List
from langgraph.graph import StateGraph, END


# ---------- STATE ----------
class State(TypedDict):
    question: str
    context: str
    answer: str


# ---------- NODE 1: THINK ----------
def retrieve(state: State):

    question = state["question"]

    # fake retrieval (we will connect your vector DB next step)
    context = f"Relevant info for: {question}"

    return {"context": context}


# ---------- NODE 2: GENERATE ----------
def generate(state: State):

    question = state["question"]
    context = state["context"]

    answer = f"""
AI Agent Response:

Question: {question}

Context Used:
{context}

Final Answer:
This is a LangGraph agent response (next we connect Gemini + RAG).
"""

    return {"answer": answer}


# ---------- BUILD GRAPH ----------
graph = StateGraph(State)

graph.add_node("retrieve", retrieve)
graph.add_node("generate", generate)

graph.set_entry_point("retrieve")

graph.add_edge("retrieve", "generate")
graph.add_edge("generate", END)

app = graph.compile()


# ---------- RUN FUNCTION ----------
def run_agent(question: str):

    result = app.invoke({"question": question})

    return result["answer"]