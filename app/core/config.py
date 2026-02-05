import os

class Settings:
    PROJECT_NAME: str = "PDF Ingestion & Search API"
    VERSION: str = "0.1.0"
    
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    UPLOAD_DIR: str = os.path.join(DATA_DIR, "uploads")
    INDEX_DIR: str = os.path.join(DATA_DIR, "indices")
    
    # Model Settings
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"
    DEVICE: str = "cuda"  # We'll detect this dynamically in services if needed, but defaulting to preference
    
    # Text Splitter Settings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    def __init__(self):
        os.makedirs(self.UPLOAD_DIR, exist_ok=True)
        os.makedirs(self.INDEX_DIR, exist_ok=True)

settings = Settings()
