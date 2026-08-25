from fastapi import FastAPI


app = FastAPI(
    title="Enterprise Agentic RAG System",
    description="Production-grade Retrieval Augmented Generation System",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "project": "Enterprise Agentic RAG",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }