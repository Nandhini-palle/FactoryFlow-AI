from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from rag_engine import TASK_PROMPTS, ask_rag, get_vector_store

app = FastAPI(
    title="FactoryFlow AI RAG API",
    description="OpenAPI-compliant REST API powered by OpenAI + FAISS RAG to answer Veltris Case Study Tasks A through H.",
    version="1.0.0",
)


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, description="Question about Task A-H or the FactoryFlow AI project.")
    model: Optional[str] = Field(default=None, description="Optional OpenAI model override (e.g., gpt-4o-mini, gpt-4o).")
    top_k: int = Field(default=6, ge=1, le=12, description="Number of document chunks to retrieve.")


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[str]


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "FactoryFlow AI RAG API"}


@app.get("/tasks")
def list_tasks():
    """Returns pre-built Task A through Task H prompt templates."""
    return {k: v for k, v in TASK_PROMPTS.items() if k != "Custom Question"}


@app.post("/ask", response_model=AskResponse)
def ask_question(payload: AskRequest):
    try:
        result = ask_rag(question=payload.question, model_name=payload.model, k=payload.top_k)
        return AskResponse(
            question=result["question"],
            answer=result["answer"],
            sources=result["sources"],
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/rebuild-index")
def rebuild_index():
    """Re-indexes all PDFs, Markdown docs, and CSV files into the FAISS vector store."""
    try:
        get_vector_store(force_rebuild=True)
        return {"status": "rebuilt", "message": "FAISS vector index rebuilt successfully."}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
