# PDF Ingestion & Search API

A production-grade, RESTful FastAPI application designed for ingesting PDF documents and performing scoped semantic search.

This application uses **FAISS** for vector storage, **HuggingFace** for embeddings, and **SQLite** for metadata management.

## 🚀 Features

*   **RESTful Architecture**: Clean resource-oriented API (`/documents`).
*   **Scoped Indexing**: Each uploaded PDF is indexed separately, allowing for precise, document-specific searches.
*   **Metadata Management**: Integrated SQLite database to track uploaded files, timestamps, and IDs.
*   **High Performance**:
    *   Embeddings model loaded once as a singleton.
    *   Vector stores cached in memory for active documents.
    *   Synchronous execution for CPU-bound tasks (FAISS/Embeddings) to prevent blocking the event loop.

## 🛠️ Setup & Installation

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the Server**:
    ```bash
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ```
    The API will be available at `http://localhost:8000`.

## 📖 API Documentation

The request and response schemas are fully documented via Swagger UI:
👉 **[http://localhost:8000/docs](http://localhost:8000/docs)**

### Endpoints

#### 1. 📤 Upload Document
Uploads a PDF file. The file is saved, split into chunks, embedded, and indexed into a dedicated FAISS index.

*   **URL**: `/documents`
*   **Method**: `POST`
*   **Content-Type**: `multipart/form-data`

**Example (curl):**
```bash
curl.exe -X POST -F "file=@your_document.pdf" http://localhost:8000/documents
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "your_document.pdf",
  "created_at": "2024-05-21T14:30:00"
}
```

#### 2. 📋 List Documents
Retrieves a list of all uploaded documents with their IDs.

*   **URL**: `/documents`
*   **Method**: `GET`

**Example (curl):**
```bash
curl.exe http://localhost:8000/documents
```

**Response:**
```json
{
  "documents": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "filename": "your_document.pdf",
      "created_at": "..."
    }
  ],
  "count": 1
}
```

#### 3. 🔍 Search Document
Performs a semantic search within a specific document.

*   **URL**: `/documents/{doc_id}/search`
*   **Method**: `POST`
*   **Content-Type**: `application/json`

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `query` | `string` | **Required** | The text to search for. |
| `k` | `integer` | `3` | Number of results to return. |

**Example (curl):**
```bash
curl.exe -X POST -H "Content-Type: application/json" -d "{\"query\": \"machine learning\", \"k\": 5}" http://localhost:8000/documents/550e8400-e29b-41d4-a716-446655440000/search
```

**Response:**
```json
{
  "results": [
    {
      "page": 1,
      "source": "your_document.pdf",
      "content": "Extracted text snippet...",
      "score": null
    }
  ],
  "count": 1
}
```

## 📂 Project Structure

```
app/
├── api/             # API Route handlers
├── core/            # Config and Database
├── models/          # Pydantic Schemas
├── services/        # Business Logic (Ingestion, Search)
└── main.py          # App Entrypoint
data/
├── documents.db     # SQLite Metadata
├── indices/         # FAISS Indices (one folder per doc)
└── uploads/         # Raw PDF storage
```
