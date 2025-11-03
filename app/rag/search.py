"""Search utilities for RAG."""
from typing import List, Dict, Optional
from app.rag.vector_store import VectorStore
from app.database import MetadataDB


class SearchEngine:
    """Search engine for document retrieval."""
    
    def __init__(self, vector_store: VectorStore, metadata_db: MetadataDB):
        self.vector_store = vector_store
        self.metadata_db = metadata_db
    
    async def search(
        self, 
        query: str, 
        k: int = 8, 
        use_mmr: bool = True,
        mmr_diversity: float = 0.3,
        doc_filter: Optional[str] = None
    ) -> List[Dict]:
        """Search for relevant chunks.
        
        Args:
            query: Search query
            k: Number of results
            use_mmr: Whether to use MMR for diversity
            mmr_diversity: MMR diversity parameter
            doc_filter: Optional doc_id to filter results
            
        Returns:
            List of chunk dictionaries with metadata and scores
        """
        # Perform vector search
        if use_mmr:
            results = self.vector_store.search_mmr(
                query, 
                k=k, 
                diversity=mmr_diversity
            )
        else:
            results = self.vector_store.search(query, k=k)
        
        # Enrich with metadata
        enriched_results = []
        for chunk_id, score in results:
            chunk = await self.metadata_db.get_chunk(chunk_id)
            if chunk:
                # Filter by document if specified
                if doc_filter and chunk['doc_id'] != doc_filter:
                    continue
                
                # Get document metadata
                doc = await self.metadata_db.get_document(chunk['doc_id'])
                
                enriched_results.append({
                    'chunk_id': chunk_id,
                    'doc_id': chunk['doc_id'],
                    'content': chunk['content'],
                    'score': float(score),  # Convert numpy float to Python float
                    'page_number': chunk.get('page_number'),
                    'section': chunk.get('section'),
                    'chunk_index': chunk.get('chunk_index'),
                    'document': {
                        'filename': doc['filename'] if doc else 'Unknown',
                        'file_type': doc['file_type'] if doc else 'Unknown'
                    }
                })
        
        return enriched_results[:k]
    
    async def search_by_document(self, doc_id: str, query: str = None, 
                                 k: int = None) -> List[Dict]:
        """Search within a specific document.
        
        Args:
            doc_id: Document ID
            query: Optional search query (if None, returns all chunks)
            k: Number of results (if None, returns all)
            
        Returns:
            List of chunk dictionaries
        """
        if query:
            # Search with document filter
            return await self.search(query, k=k or 100, doc_filter=doc_id)
        else:
            # Return all chunks
            chunks = await self.metadata_db.get_chunks(doc_id)
            doc = await self.metadata_db.get_document(doc_id)
            
            results = []
            for chunk in chunks:
                results.append({
                    'chunk_id': chunk['chunk_id'],
                    'doc_id': chunk['doc_id'],
                    'content': chunk['content'],
                    'page_number': chunk.get('page_number'),
                    'section': chunk.get('section'),
                    'chunk_index': chunk.get('chunk_index'),
                    'document': {
                        'filename': doc['filename'] if doc else 'Unknown',
                        'file_type': doc['file_type'] if doc else 'Unknown'
                    }
                })
            
            return results[:k] if k else results
