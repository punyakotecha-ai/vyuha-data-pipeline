from fastapi import APIRouter
from src.ingestion.schema import StandardDocument

router = APIRouter()

@router.post("/ingest", response_model=StandardDocument)
async def ingest_document(document: StandardDocument):
    # Logic to handle document ingestion
    return document

@router.post("/process", response_model=StandardDocument)
async def process_document(document: StandardDocument):
    # Logic to handle document processing
    return document

@router.get("/health")
async def health_check():
    return {"status": "healthy"}