"""Ingestor Agent - handles document uploads and ingestion."""
from typing import Dict, Any
from pathlib import Path
from app.agents.base_agent import BaseAgent
from app.rag.ingest import DocumentParser, TextChunker, generate_doc_id
from app.rag.vector_store import VectorStore
from app.database import MetadataDB


class IngestorAgent(BaseAgent):
    """Agent responsible for ingesting documents into the Data Room."""
    
    def __init__(
        self,
        search_engine,
        unsiloed_client,
        vector_store: VectorStore,
        metadata_db: MetadataDB,
        chunker: TextChunker
    ):
        system_prompt = """You are an Ingestor Agent responsible for processing and 
        indexing documents. You extract content, create chunks, and store them in 
        the Data Room for retrieval."""
        
        super().__init__(
            name="IngestorAgent",
            search_engine=search_engine,
            unsiloed_client=unsiloed_client,
            system_prompt=system_prompt
        )
        
        self.vector_store = vector_store
        self.metadata_db = metadata_db
        self.chunker = chunker
        self.parser = DocumentParser()
    
    async def process(self, file_path: Path, **kwargs) -> Dict[str, Any]:
        """Ingest a document.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Ingestion results with doc_id and stats
        """
        try:
            # Generate doc ID
            with open(file_path, 'rb') as f:
                content_bytes = f.read()
            
            doc_id = generate_doc_id(file_path.name, content_bytes)
            
            # Parse document based on type
            file_ext = file_path.suffix.lower()
            
            if file_ext == '.pdf':
                full_text, pages, metadata = self.parser.parse_pdf(file_path)
            elif file_ext in ['.docx', '.doc']:
                full_text, pages, metadata = self.parser.parse_docx(file_path)
            elif file_ext in ['.xlsx', '.xls']:
                full_text, pages, metadata = self.parser.parse_excel(file_path)
            elif file_ext == '.txt':
                full_text, pages, metadata = self.parser.parse_txt(file_path)
            else:
                return {
                    'success': False,
                    'error': f'Unsupported file type: {file_ext}'
                }
            
            # Add document to metadata DB
            await self.metadata_db.add_document(
                doc_id=doc_id,
                filename=file_path.name,
                file_type=file_ext,
                total_pages=pages,
                metadata=metadata
            )
            
            # Chunk the text
            chunks = self.chunker.chunk_text(
                text=full_text,
                doc_id=doc_id,
                metadata={'filename': file_path.name, 'file_type': file_ext}
            )
            
            # Add chunks to metadata DB
            for chunk in chunks:
                await self.metadata_db.add_chunk(
                    chunk_id=chunk['chunk_id'],
                    doc_id=doc_id,
                    chunk_index=chunk['chunk_index'],
                    content=chunk['content'],
                    metadata=chunk['metadata']
                )
            
            # Add to vector store
            added_ids = self.vector_store.add_chunks(chunks)
            
            # Extract some sample content to show what was parsed
            sample_content = full_text[:500] if len(full_text) > 500 else full_text
            first_chunk_preview = chunks[0]['content'][:200] if chunks else ""
            
            return {
                'success': True,
                'doc_id': doc_id,
                'filename': file_path.name,
                'total_chunks': len(chunks),
                'indexed_chunks': len(added_ids),
                'total_pages': pages,
                'sample_text': sample_content,
                'first_chunk': first_chunk_preview,
                'random_excerpt': chunks[len(chunks)//2]['content'][:300] if len(chunks) > 1 else first_chunk_preview
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
