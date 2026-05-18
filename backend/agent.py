from typing import TypedDict
from langgraph.graph import StateGraph, END


# STATE
class State(TypedDict):
    question: str
    context: str
    answer: str


# STEP 1
def retrieve(state: State):

    question = state["question"]

    context = f"Retrieved information for: {question}"

    return {
        "context": context
    }


# STEP 2
def generate(state: State):

    question = state["question"]
    context = state["context"]

    answer = f"""

AI AGENT RESPONSE

Question:
{question}

Context:
{context}

This answer came from LangGraph agent workflow.
"""

    return {
        "answer": answer
    }


# GRAPH
graph = StateGraph(State)

graph.add_node("retrieve", retrieve)
graph.add_node("generate", generate)

graph.set_entry_point("retrieve")

graph.add_edge("retrieve", "generate")
graph.add_edge("generate", END)

app = graph.compile()


# RUN AGENT
def run_agent(question: str):

    result = app.invoke({
        "question": question
    })

    return result["answer"]