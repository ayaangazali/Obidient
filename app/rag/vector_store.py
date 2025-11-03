"""Vector store for embeddings using FAISS."""
import numpy as np
import pickle
from pathlib import Path
from typing import List, Dict, Tuple
import faiss
from sentence_transformers import SentenceTransformer


class VectorStore:
    """FAISS-based vector store for document chunks."""
    
    def __init__(self, index_path: Path, embedding_model: str):
        self.index_path = index_path
        self.embedding_model_name = embedding_model
        self.model = SentenceTransformer(embedding_model)
        self.dimension = self.model.get_sentence_embedding_dimension()
        
        self.index_file = index_path / "faiss.index"
        self.mapping_file = index_path / "id_mapping.pkl"
        
        # Initialize or load index
        self.index = None
        self.id_to_chunk = {}  # Maps internal FAISS ID to chunk_id
        self.chunk_to_id = {}  # Maps chunk_id to internal FAISS ID
        self.next_id = 0
        
        self._load_or_create_index()
    
    def _load_or_create_index(self):
        """Load existing index or create new one."""
        if self.index_file.exists() and self.mapping_file.exists():
            try:
                self.index = faiss.read_index(str(self.index_file))
                with open(self.mapping_file, 'rb') as f:
                    data = pickle.load(f)
                    self.id_to_chunk = data['id_to_chunk']
                    self.chunk_to_id = data['chunk_to_id']
                    self.next_id = data['next_id']
                print(f"Loaded existing index with {self.index.ntotal} vectors")
            except Exception as e:
                print(f"Error loading index: {e}. Creating new index.")
                self._create_new_index()
        else:
            self._create_new_index()
    
    def _create_new_index(self):
        """Create new FAISS index."""
        # Using IndexFlatL2 for exact search (can be changed to IndexIVFFlat for larger datasets)
        self.index = faiss.IndexFlatL2(self.dimension)
        self.id_to_chunk = {}
        self.chunk_to_id = {}
        self.next_id = 0
        print(f"Created new FAISS index with dimension {self.dimension}")
    
    def add_chunks(self, chunks: List[Dict]) -> List[str]:
        """Add chunks to the vector store.
        
        Args:
            chunks: List of chunk dictionaries with 'chunk_id' and 'content'
            
        Returns:
            List of chunk IDs that were added
        """
        if not chunks:
            return []
        
        # Generate embeddings
        texts = [chunk['content'] for chunk in chunks]
        embeddings = self.model.encode(texts, show_progress_bar=True)
        embeddings = np.array(embeddings).astype('float32')
        
        # Add to index
        added_ids = []
        for chunk, embedding in zip(chunks, embeddings):
            chunk_id = chunk['chunk_id']
            
            # Skip if already exists
            if chunk_id in self.chunk_to_id:
                continue
            
            # Add to FAISS
            self.index.add(embedding.reshape(1, -1))
            
            # Update mappings
            self.id_to_chunk[self.next_id] = chunk_id
            self.chunk_to_id[chunk_id] = self.next_id
            self.next_id += 1
            added_ids.append(chunk_id)
        
        # Save index
        self._save_index()
        
        return added_ids
    
    def search(self, query: str, k: int = 8) -> List[Tuple[str, float]]:
        """Search for similar chunks.
        
        Args:
            query: Search query text
            k: Number of results to return
            
        Returns:
            List of (chunk_id, distance) tuples
        """
        if self.index.ntotal == 0:
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode([query])[0]
        query_embedding = np.array(query_embedding).astype('float32').reshape(1, -1)
        
        # Search
        k = min(k, self.index.ntotal)
        distances, indices = self.index.search(query_embedding, k)
        
        # Map back to chunk IDs
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx in self.id_to_chunk:
                chunk_id = self.id_to_chunk[idx]
                # Convert L2 distance to similarity score (inverse)
                similarity = 1.0 / (1.0 + float(dist))
                results.append((chunk_id, similarity))
        
        return results
    
    def search_mmr(self, query: str, k: int = 8, diversity: float = 0.3, 
                   fetch_k: int = 20) -> List[Tuple[str, float]]:
        """Search with Maximal Marginal Relevance for diversity.
        
        Args:
            query: Search query text
            k: Number of final results
            diversity: Lambda parameter (0 = max relevance, 1 = max diversity)
            fetch_k: Number of candidates to fetch initially
            
        Returns:
            List of (chunk_id, similarity_score) tuples
        """
        if self.index.ntotal == 0:
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode([query])[0]
        query_embedding = np.array(query_embedding).astype('float32').reshape(1, -1)
        
        # Fetch initial candidates
        fetch_k = min(fetch_k, self.index.ntotal)
        distances, indices = self.index.search(query_embedding, fetch_k)
        
        # Get embeddings for candidates
        candidate_embeddings = []
        candidate_ids = []
        for idx in indices[0]:
            if idx in self.id_to_chunk:
                # Reconstruct vector from index
                vec = self.index.reconstruct(int(idx))
                candidate_embeddings.append(vec)
                candidate_ids.append(self.id_to_chunk[idx])
        
        if not candidate_embeddings:
            return []
        
        candidate_embeddings = np.array(candidate_embeddings)
        
        # MMR selection
        selected = []
        selected_embeddings = []
        remaining_indices = list(range(len(candidate_ids)))
        
        # Select first document (most relevant)
        first_idx = 0
        selected.append(candidate_ids[first_idx])
        selected_embeddings.append(candidate_embeddings[first_idx])
        remaining_indices.remove(first_idx)
        
        # Select remaining documents
        while len(selected) < k and remaining_indices:
            best_score = float('-inf')
            best_idx = None
            
            for idx in remaining_indices:
                candidate = candidate_embeddings[idx]
                
                # Relevance to query (negative L2 distance)
                relevance = -np.linalg.norm(query_embedding[0] - candidate)
                
                # Diversity (max distance to already selected)
                if selected_embeddings:
                    max_sim = max([
                        -np.linalg.norm(candidate - sel) 
                        for sel in selected_embeddings
                    ])
                else:
                    max_sim = 0
                
                # MMR score
                mmr_score = diversity * relevance - (1 - diversity) * max_sim
                
                if mmr_score > best_score:
                    best_score = mmr_score
                    best_idx = idx
            
            if best_idx is not None:
                selected.append(candidate_ids[best_idx])
                selected_embeddings.append(candidate_embeddings[best_idx])
                remaining_indices.remove(best_idx)
        
        # Calculate similarities for selected chunks
        results = []
        for chunk_id in selected:
            idx = self.chunk_to_id[chunk_id]
            vec = self.index.reconstruct(int(idx))
            dist = np.linalg.norm(query_embedding[0] - vec)
            similarity = 1.0 / (1.0 + dist)
            results.append((chunk_id, similarity))
        
        return results
    
    def delete_chunks(self, chunk_ids: List[str]):
        """Delete chunks from index (requires rebuilding)."""
        # FAISS doesn't support deletion, so we need to rebuild
        # For now, we'll just remove from mapping and rebuild index
        for chunk_id in chunk_ids:
            if chunk_id in self.chunk_to_id:
                faiss_id = self.chunk_to_id[chunk_id]
                del self.id_to_chunk[faiss_id]
                del self.chunk_to_id[chunk_id]
        
        # Note: Actual FAISS index still contains vectors
        # Full rebuild would be needed to free memory
        self._save_index()
    
    def _save_index(self):
        """Save index and mappings to disk."""
        self.index_path.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, str(self.index_file))
        
        # Save mappings
        with open(self.mapping_file, 'wb') as f:
            pickle.dump({
                'id_to_chunk': self.id_to_chunk,
                'chunk_to_id': self.chunk_to_id,
                'next_id': self.next_id
            }, f)
    
    def get_stats(self) -> Dict:
        """Get statistics about the vector store."""
        return {
            'total_vectors': self.index.ntotal,
            'dimension': self.dimension,
            'model': self.embedding_model_name,
            'index_type': type(self.index).__name__
        }
