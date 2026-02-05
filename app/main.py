from fastapi import FastAPI
from app.api.endpoints import router as api_router
from app.core.config import settings
import uvicorn

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION
)

app.include_router(api_router)

@app.get("/")
def root():
    return {"message": "Welcome to PDF Ingestion & Search API"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
