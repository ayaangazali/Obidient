"""Database utilities for document metadata."""
import aiosqlite
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
import json


class MetadataDB:
    """SQLite database for document and chunk metadata."""
    
    def __init__(self, db_path: Path):
        self.db_path = db_path
    
    async def init_db(self):
        """Initialize database schema."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    doc_id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    upload_date TEXT NOT NULL,
                    file_type TEXT,
                    total_pages INTEGER,
                    total_chunks INTEGER,
                    metadata TEXT
                )
            """)
            
            await db.execute("""
                CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY,
                    doc_id TEXT NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    page_number INTEGER,
                    section TEXT,
                    content TEXT NOT NULL,
                    embedding_vector TEXT,
                    metadata TEXT,
                    FOREIGN KEY (doc_id) REFERENCES documents (doc_id)
                )
            """)
            
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_doc_id ON chunks(doc_id)
            """)
            
            await db.commit()
    
    async def add_document(self, doc_id: str, filename: str, file_type: str, 
                          total_pages: int = 0, metadata: Dict = None):
        """Add document metadata."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO documents 
                (doc_id, filename, upload_date, file_type, total_pages, total_chunks, metadata)
                VALUES (?, ?, ?, ?, ?, 0, ?)
            """, (
                doc_id, 
                filename, 
                datetime.now().isoformat(), 
                file_type, 
                total_pages,
                json.dumps(metadata or {})
            ))
            await db.commit()
    
    async def add_chunk(self, chunk_id: str, doc_id: str, chunk_index: int, 
                       content: str, page_number: int = None, section: str = None,
                       metadata: Dict = None):
        """Add chunk metadata."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO chunks 
                (chunk_id, doc_id, chunk_index, page_number, section, content, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                chunk_id, 
                doc_id, 
                chunk_index, 
                page_number, 
                section, 
                content,
                json.dumps(metadata or {})
            ))
            
            # Update chunk count
            await db.execute("""
                UPDATE documents 
                SET total_chunks = (SELECT COUNT(*) FROM chunks WHERE doc_id = ?)
                WHERE doc_id = ?
            """, (doc_id, doc_id))
            
            await db.commit()
    
    async def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get document metadata."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM documents WHERE doc_id = ?", (doc_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return dict(row)
        return None
    
    async def get_chunks(self, doc_id: str) -> List[Dict]:
        """Get all chunks for a document."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM chunks WHERE doc_id = ? ORDER BY chunk_index", 
                (doc_id,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    
    async def get_chunk(self, chunk_id: str) -> Optional[Dict]:
        """Get chunk by ID."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM chunks WHERE chunk_id = ?", (chunk_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return dict(row)
        return None
    
    async def list_documents(self) -> List[Dict]:
        """List all documents."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM documents ORDER BY upload_date DESC") as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    
    async def delete_document(self, doc_id: str):
        """Delete document and associated chunks."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
            await db.execute("DELETE FROM documents WHERE doc_id = ?", (doc_id,))
            await db.commit()
