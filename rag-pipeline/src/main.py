from fastapi import FastAPI
from src.api.routes import router as api_router

app = FastAPI(
    title="RAG Pipeline API",
    description="Retrieval Augmented Generation Pipeline with FastAPI",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the RAG Pipeline API", "version": "1.0.0"}

@app.get("/health")
def health_check():
    """Health check endpoint for container orchestration"""
    return {
        "status": "healthy",
        "service": "rag-pipeline-api"
    }

app.include_router(api_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)