import os
import torch
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from app.core.config import settings
from app.core.database import db_repo
from app.models.schemas import SearchResult
from typing import List

class SearchService:
    _instance = None
    _embeddings = None
    # Cache recent vector stores: {doc_id: VectorStore}
    _vector_stores_cache = {} 

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SearchService, cls).__new__(cls)
            cls._instance.initialize_embeddings()
        return cls._instance

    def initialize_embeddings(self):
        if self._embeddings is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
            print(f"Initializing embeddings on {device}...")
            self._embeddings = HuggingFaceEmbeddings(
                model_name=settings.EMBEDDING_MODEL_NAME,
                model_kwargs={'device': device}
            )

    def get_vector_store(self, doc_id: str):
        # 1. Check RAM Cache
        if doc_id in self._vector_stores_cache:
            return self._vector_stores_cache[doc_id]

        # 2. Get Metadata
        doc = db_repo.get_document(doc_id)
        if not doc:
            raise ValueError(f"Document with ID {doc_id} not found.")

        index_path = doc['index_path']
        if not os.path.exists(index_path):
             raise FileNotFoundError(f"Index files missing for {doc_id} at {index_path}")

        # 3. Load from Disk
        print(f"Loading index for {doc_id} from {index_path}...")
        vector_store = FAISS.load_local(
            index_path, 
            self._embeddings, 
            allow_dangerous_deserialization=True
        )
        
        # 4. Update Cache (Simple unbounded cache for now - could add LRU)
        self._vector_stores_cache[doc_id] = vector_store
        return vector_store

    def search(self, doc_id: str, query: str, k: int = 3) -> List[SearchResult]:
        try:
            vector_store = self.get_vector_store(doc_id)
        except (ValueError, FileNotFoundError):
             # Propagate these errors to be handled by the endpoint
             raise
        
        results = vector_store.similarity_search(query, k=k)
        
        search_results = []
        for doc in results:
            search_results.append(SearchResult(
                page=doc.metadata.get('page', 0),
                source=os.path.basename(doc.metadata.get('source', 'Unknown')),
                content=doc.page_content,
                score=None # FAISS similarity_search doesn't return scores by default, use similarity_search_with_score if needed
            ))
            
        return search_results

search_service = SearchService()
