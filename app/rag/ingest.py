"""Document ingestion and processing utilities."""
import hashlib
import re
from pathlib import Path
from typing import List, Dict, Tuple
from PyPDF2 import PdfReader
from docx import Document as DocxDocument
import pandas as pd


class DocumentParser:
    """Parse various document formats."""
    
    @staticmethod
    def parse_pdf(file_path: Path) -> Tuple[str, int, Dict]:
        """Parse PDF and extract text with metadata.
        
        Returns:
            (full_text, num_pages, metadata_dict)
        """
        reader = PdfReader(file_path)
        num_pages = len(reader.pages)
        
        pages_text = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            pages_text.append({
                'page': i + 1,
                'text': text
            })
        
        full_text = "\n\n".join([p['text'] for p in pages_text])
        
        metadata = {
            'num_pages': num_pages,
            'pages': pages_text,
            'info': reader.metadata
        }
        
        return full_text, num_pages, metadata
    
    @staticmethod
    def parse_docx(file_path: Path) -> Tuple[str, int, Dict]:
        """Parse DOCX and extract text.
        
        Returns:
            (full_text, num_paragraphs, metadata_dict)
        """
        doc = DocxDocument(file_path)
        
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        full_text = "\n\n".join(paragraphs)
        
        metadata = {
            'num_paragraphs': len(paragraphs),
            'num_sections': len(doc.sections)
        }
        
        return full_text, len(paragraphs), metadata
    
    @staticmethod
    def parse_excel(file_path: Path) -> Tuple[str, int, Dict]:
        """Parse Excel file and convert to text.
        
        Returns:
            (full_text, num_sheets, metadata_dict)
        """
        xls = pd.ExcelFile(file_path)
        sheets_data = []
        
        for sheet_name in xls.sheet_names:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            sheet_text = f"Sheet: {sheet_name}\n{df.to_string()}"
            sheets_data.append(sheet_text)
        
        full_text = "\n\n".join(sheets_data)
        
        metadata = {
            'num_sheets': len(xls.sheet_names),
            'sheet_names': xls.sheet_names
        }
        
        return full_text, len(xls.sheet_names), metadata
    
    @staticmethod
    def parse_txt(file_path: Path) -> Tuple[str, int, Dict]:
        """Parse plain text file.
        
        Returns:
            (full_text, num_lines, metadata_dict)
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            full_text = f.read()
        
        lines = full_text.split('\n')
        
        metadata = {
            'num_lines': len(lines)
        }
        
        return full_text, len(lines), metadata


class TextChunker:
    """Chunk text into overlapping segments."""
    
    def __init__(self, chunk_size: int = 512, overlap: int = 64):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str, doc_id: str, metadata: Dict = None) -> List[Dict]:
        """Chunk text with overlap.
        
        Args:
            text: Full document text
            doc_id: Document identifier
            metadata: Additional metadata to attach to chunks
            
        Returns:
            List of chunk dictionaries with content and metadata
        """
        # Split into sentences for better chunking
        sentences = self._split_sentences(text)
        
        chunks = []
        current_chunk = []
        current_length = 0
        chunk_index = 0
        
        for sentence in sentences:
            sentence_length = len(sentence.split())
            
            if current_length + sentence_length > self.chunk_size and current_chunk:
                # Create chunk
                chunk_text = " ".join(current_chunk)
                chunk_id = self._generate_chunk_id(doc_id, chunk_index)
                
                chunks.append({
                    'chunk_id': chunk_id,
                    'doc_id': doc_id,
                    'chunk_index': chunk_index,
                    'content': chunk_text,
                    'metadata': metadata or {}
                })
                
                chunk_index += 1
                
                # Keep overlap
                overlap_sentences = self._get_overlap_sentences(current_chunk, self.overlap)
                current_chunk = overlap_sentences + [sentence]
                current_length = sum(len(s.split()) for s in current_chunk)
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        # Add final chunk
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            chunk_id = self._generate_chunk_id(doc_id, chunk_index)
            
            chunks.append({
                'chunk_id': chunk_id,
                'doc_id': doc_id,
                'chunk_index': chunk_index,
                'content': chunk_text,
                'metadata': metadata or {}
            })
        
        return chunks
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitter
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _get_overlap_sentences(self, sentences: List[str], overlap_words: int) -> List[str]:
        """Get sentences for overlap based on word count."""
        overlap_sents = []
        word_count = 0
        
        for sentence in reversed(sentences):
            words = len(sentence.split())
            if word_count + words <= overlap_words:
                overlap_sents.insert(0, sentence)
                word_count += words
            else:
                break
        
        return overlap_sents
    
    def _generate_chunk_id(self, doc_id: str, chunk_index: int) -> str:
        """Generate unique chunk ID."""
        return f"{doc_id}_chunk_{chunk_index}"


def generate_doc_id(filename: str, content: bytes = None) -> str:
    """Generate unique document ID from filename and optionally content hash."""
    if content:
        content_hash = hashlib.md5(content).hexdigest()[:8]
        return f"{Path(filename).stem}_{content_hash}"
    else:
        return f"{Path(filename).stem}_{hashlib.md5(filename.encode()).hexdigest()[:8]}"
