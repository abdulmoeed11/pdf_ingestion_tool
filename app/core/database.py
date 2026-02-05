import sqlite3
import os
from app.core.config import settings
from typing import List, Dict, Optional
from datetime import datetime

DB_PATH = os.path.join(settings.DATA_DIR, "documents.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            upload_path TEXT NOT NULL,
            index_path TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Initialize DB on import (or call explicitly in main)
init_db()

class DocumentRepository:
    def add_document(self, doc_id: str, filename: str, upload_path: str, index_path: str):
        conn = get_db_connection()
        c = conn.cursor()
        c.execute(
            "INSERT INTO documents (id, filename, upload_path, index_path, created_at) VALUES (?, ?, ?, ?, ?)",
            (doc_id, filename, upload_path, index_path, datetime.now())
        )
        conn.commit()
        conn.close()
        return doc_id

    def get_all_documents(self) -> List[Dict]:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT id, filename, created_at FROM documents ORDER BY created_at DESC")
        rows = c.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_document(self, doc_id: str) -> Optional[Dict]:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
        row = c.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

db_repo = DocumentRepository()
