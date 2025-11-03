"""FastAPI main application."""
from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pathlib import Path
import shutil
from typing import Optional
from pydantic import BaseModel

from app.config import settings
from app.database import MetadataDB
from app.unsiloed_client import UnsiloedClient
from app.rag.vector_store import VectorStore
from app.rag.search import SearchEngine
from app.rag.ingest import TextChunker
from app.agents import (
    IngestorAgent,
    ComplianceAuditorAgent,
    FinStatementAnalystAgent,
    OrchestratorAgent
)


# Pydantic models for requests
class AskRequest(BaseModel):
    """Request model for /ask endpoint."""
    query: str
    app: Optional[str] = None  # "compliance" or "financials"
    framework: Optional[str] = None  # For compliance: "gdpr", "hipaa", etc.
    analysis_type: Optional[str] = "general"  # For financials: "ratios", "yoy", etc.
    k: Optional[int] = 8  # Number of chunks to retrieve


class IngestRequest(BaseModel):
    """Request model for /ingest endpoint."""
    filename: str


# Initialize FastAPI app
app = FastAPI(
    title="Unsiloed Multi-Agent Doc Platform",
    description="Multi-agent system for compliance and financial document analysis",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global instances (initialized on startup)
metadata_db: MetadataDB = None
vector_store: VectorStore = None
search_engine: SearchEngine = None
unsiloed_client: UnsiloedClient = None
ingestor_agent: IngestorAgent = None
compliance_agent: ComplianceAuditorAgent = None
financial_agent: FinStatementAnalystAgent = None
orchestrator_agent: OrchestratorAgent = None


@app.on_event("startup")
async def startup_event():
    """Initialize all components on startup."""
    global metadata_db, vector_store, search_engine, unsiloed_client
    global ingestor_agent, compliance_agent, financial_agent, orchestrator_agent
    
    print("Initializing Unsiloed Multi-Agent Platform...")
    
    # Initialize database
    metadata_db = MetadataDB(settings.DB_PATH)
    await metadata_db.init_db()
    print("✓ Database initialized")
    
    # Initialize vector store
    vector_store = VectorStore(
        index_path=settings.INDEX_DIR,
        embedding_model=settings.EMBEDDING_MODEL
    )
    print(f"✓ Vector store initialized: {vector_store.get_stats()}")
    
    # Initialize search engine
    search_engine = SearchEngine(vector_store, metadata_db)
    print("✓ Search engine initialized")
    
    # Initialize Unsiloed client
    unsiloed_client = UnsiloedClient(api_key=settings.UNSILOED_API_KEY)
    print("✓ Unsiloed client initialized")
    
    # Initialize chunker
    chunker = TextChunker(
        chunk_size=settings.CHUNK_SIZE,
        overlap=settings.CHUNK_OVERLAP
    )
    
    # Initialize agents
    ingestor_agent = IngestorAgent(
        search_engine=search_engine,
        unsiloed_client=unsiloed_client,
        vector_store=vector_store,
        metadata_db=metadata_db,
        chunker=chunker
    )
    print("✓ Ingestor agent initialized")
    
    compliance_agent = ComplianceAuditorAgent(
        search_engine=search_engine,
        unsiloed_client=unsiloed_client,
        rules_dir=settings.RULES_DIR
    )
    print("✓ Compliance agent initialized")
    
    financial_agent = FinStatementAnalystAgent(
        search_engine=search_engine,
        unsiloed_client=unsiloed_client
    )
    print("✓ Financial agent initialized")
    
    orchestrator_agent = OrchestratorAgent(
        search_engine=search_engine,
        unsiloed_client=unsiloed_client,
        compliance_agent=compliance_agent,
        financial_agent=financial_agent
    )
    print("✓ Orchestrator agent initialized")
    
    print("\n🚀 Platform ready!")


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown."""
    if unsiloed_client:
        await unsiloed_client.close()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Unsiloed Multi-Agent Doc Platform",
        "version": "1.0.0",
        "endpoints": {
            "upload": "POST /upload - Upload a document",
            "ingest": "POST /ingest - Ingest an uploaded document",
            "ask": "POST /ask - Ask a question",
            "search": "GET /search - Search documents",
            "documents": "GET /documents - List all documents",
            "stats": "GET /stats - Get platform statistics"
        }
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload a document to the Data Room.
    
    Args:
        file: The file to upload
        
    Returns:
        Upload confirmation with file info
    """
    try:
        # Save file to data directory
        file_path = settings.DATA_DIR / file.filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        return {
            "success": True,
            "filename": file.filename,
            "path": str(file_path),
            "message": "File uploaded successfully. Use /ingest to process it."
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest")
async def ingest_document(request: IngestRequest):
    """Ingest an uploaded document into the Data Room.
    
    Args:
        request: IngestRequest with filename
        
    Returns:
        Ingestion results
    """
    try:
        file_path = settings.DATA_DIR / request.filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        # Process with ingestor agent
        result = await ingestor_agent.process(file_path)
        
        if not result['success']:
            raise HTTPException(status_code=500, detail=result.get('error'))
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask")
async def ask_question(request: AskRequest):
    """Ask a question to the multi-agent system.
    
    Args:
        request: Question and parameters
        
    Returns:
        Answer with citations
    """
    try:
        # Route to orchestrator
        result = await orchestrator_agent.process(
            query=request.query,
            app_type=request.app,
            framework=request.framework,
            analysis_type=request.analysis_type,
            k=request.k
        )
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/search")
async def search_documents(
    query: str = Query(..., description="Search query"),
    doc_id: Optional[str] = Query(None, description="Filter by document ID"),
    k: int = Query(8, description="Number of results")
):
    """Search for documents or chunks.
    
    Args:
        query: Search query
        doc_id: Optional document ID filter
        k: Number of results
        
    Returns:
        Search results with metadata
    """
    try:
        if doc_id:
            results = await search_engine.search_by_document(
                doc_id=doc_id,
                query=query,
                k=k
            )
        else:
            results = await search_engine.search(
                query=query,
                k=k,
                use_mmr=True
            )
        
        return {
            "query": query,
            "results": results,
            "count": len(results)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents")
async def list_documents():
    """List all documents in the Data Room.
    
    Returns:
        List of documents with metadata
    """
    try:
        documents = await metadata_db.list_documents()
        return {
            "documents": documents,
            "count": len(documents)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents/{doc_id}")
async def get_document(doc_id: str):
    """Get document details and chunks.
    
    Args:
        doc_id: Document ID
        
    Returns:
        Document metadata and chunks
    """
    try:
        doc = await metadata_db.get_document(doc_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        chunks = await metadata_db.get_chunks(doc_id)
        
        return {
            "document": doc,
            "chunks": chunks,
            "chunk_count": len(chunks)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Delete a document and its chunks.
    
    Args:
        doc_id: Document ID
        
    Returns:
        Deletion confirmation
    """
    try:
        # Get chunks to delete from vector store
        chunks = await metadata_db.get_chunks(doc_id)
        chunk_ids = [c['chunk_id'] for c in chunks]
        
        # Delete from vector store
        vector_store.delete_chunks(chunk_ids)
        
        # Delete from database
        await metadata_db.delete_document(doc_id)
        
        return {
            "success": True,
            "doc_id": doc_id,
            "chunks_deleted": len(chunk_ids)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats")
async def get_stats():
    """Get platform statistics.
    
    Returns:
        Platform statistics
    """
    try:
        documents = await metadata_db.list_documents()
        vector_stats = vector_store.get_stats()
        
        return {
            "total_documents": len(documents),
            "total_chunks": vector_stats['total_vectors'],
            "vector_store": vector_stats,
            "embedding_model": settings.EMBEDDING_MODEL,
            "chunk_size": settings.CHUNK_SIZE,
            "chunk_overlap": settings.CHUNK_OVERLAP
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
