from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class DocumentInfo(BaseModel):
    id: str
    filename: str
    created_at: datetime

class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]
    count: int

class SearchRequest(BaseModel):
    query: str
    k: int = 3

class SearchResult(BaseModel):
    page: int
    source: str
    content: str
    score: Optional[float] = None

class SearchResponse(BaseModel):
    results: List[SearchResult]
    count: int
