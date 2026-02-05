import os
import shutil
import uuid
from fastapi import UploadFile
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import torch
from app.core.config import settings
from app.core.database import db_repo

class IngestionService:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL_NAME,
            model_kwargs={'device': self.device}
        )

    def ingest_document(self, file: UploadFile) -> str:
        # Generate ID
        doc_id = str(uuid.uuid4())
        
        # Paths
        file_ext = os.path.splitext(file.filename)[1]
        safe_filename = file.filename
        upload_path = os.path.join(settings.UPLOAD_DIR, f"{doc_id}_{safe_filename}")
        index_path = os.path.join(settings.INDEX_DIR, doc_id) # Each doc gets its own folder
        
        # Save File
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Process & Index
        loader = PyPDFLoader(upload_path)
        documents = loader.load()
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            add_start_index=True,
        )
        chunks = text_splitter.split_documents(documents)
        
        if not chunks:
            raise ValueError("No text could be extracted from this PDF.")
            
        vector_store = FAISS.from_documents(chunks, self.embeddings)
        vector_store.save_local(index_path)
        
        # Check if saved
        if not os.path.exists(index_path):
             raise RuntimeError("Failed to save FAISS index.")

        # Save Metadata to DB
        db_repo.add_document(
            doc_id=doc_id,
            filename=file.filename,
            upload_path=upload_path,
            index_path=index_path
        )
        
        return doc_id

ingestion_service = IngestionService()
