from fastapi import APIRouter, UploadFile, File, HTTPException, Path
from typing import List
from app.models.schemas import DocumentInfo, DocumentListResponse, SearchRequest, SearchResponse
from app.services.ingestion import ingestion_service
from app.services.search import search_service
from app.core.database import db_repo

router = APIRouter()

@router.post("/documents", response_model=DocumentInfo, status_code=201)
def upload_document(file: UploadFile = File(...)):
    """
    Upload a PDF document, ingest it, and return its metadata.
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    
    try:
        doc_id = ingestion_service.ingest_document(file)
        doc = db_repo.get_document(doc_id)
        return DocumentInfo(
            id=doc['id'],
            filename=doc['filename'],
            created_at=doc['created_at']
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

@router.get("/documents", response_model=DocumentListResponse)
def list_documents():
    """
    List all available documents.
    """
    docs = db_repo.get_all_documents()
    doc_infos = [
        DocumentInfo(id=d['id'], filename=d['filename'], created_at=d['created_at']) 
        for d in docs
    ]
    return DocumentListResponse(documents=doc_infos, count=len(doc_infos))

@router.post("/documents/{doc_id}/search", response_model=SearchResponse)
def search_document(
    request: SearchRequest,
    doc_id: str = Path(..., description="The ID of the document to search")
):
    """
    Search within a specific document.
    """
    try:
        results = search_service.search(doc_id=doc_id, query=request.query, k=request.k)
        return SearchResponse(results=results, count=len(results))
    except ValueError:
        raise HTTPException(status_code=404, detail="Document not found.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
