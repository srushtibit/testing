"""Vector store implementation for semantic search in knowledge base."""

import json
import pickle
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from sentence_transformers import SentenceTransformer
import faiss
from src.utils.logging_config import logger
from src.config import settings


class VectorStore:
    """Vector store for semantic search using FAISS and sentence transformers."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.encoder = SentenceTransformer(model_name)
        self.index = None
        self.documents = []
        self.knowledge_base_path = Path(settings.knowledge_base_path)
        self.index_path = self.knowledge_base_path / "faiss_index.bin"
        self.documents_path = self.knowledge_base_path / "documents.pkl"
    
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """Create embeddings for a list of texts."""
        logger.info(f"Creating embeddings for {len(texts)} texts")
        embeddings = self.encoder.encode(texts, show_progress_bar=True)
        return embeddings
    
    def build_index(self, documents: List[Dict[str, Any]]):
        """Build FAISS index from documents."""
        logger.info("Building vector index...")
        
        # Prepare texts for embedding
        texts = []
        processed_docs = []
        
        for doc in documents:
            if doc.get("type") == "manual":
                # For manual sections, combine title and content
                text = f"{doc.get('title', '')}\n{doc.get('content', '')}"
            else:
                # For tickets, combine subject and body
                text = f"{doc.get('subject', '')}\n{doc.get('body', '')}"
            
            texts.append(text.strip())
            processed_docs.append(doc)
        
        # Create embeddings
        embeddings = self.create_embeddings(texts)
        
        # Build FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings.astype('float32'))
        
        self.documents = processed_docs
        
        # Save index and documents
        self.save_index()
        
        logger.info(f"Built index with {len(processed_docs)} documents")
    
    def save_index(self):
        """Save FAISS index and documents to disk."""
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_path))
            
        with open(self.documents_path, 'wb') as f:
            pickle.dump(self.documents, f)
        
        logger.info(f"Saved index to {self.index_path}")
    
    def load_index(self) -> bool:
        """Load FAISS index and documents from disk."""
        try:
            if self.index_path.exists() and self.documents_path.exists():
                self.index = faiss.read_index(str(self.index_path))
                
                with open(self.documents_path, 'rb') as f:
                    self.documents = pickle.load(f)
                
                logger.info(f"Loaded index with {len(self.documents)} documents")
                return True
        except Exception as e:
            logger.error(f"Error loading index: {e}")
        
        return False
    
    def search(self, query: str, k: int = 5) -> List[Tuple[Dict[str, Any], float]]:
        """Search for similar documents."""
        if self.index is None:
            logger.error("Index not loaded or built")
            return []
        
        # Create query embedding
        query_embedding = self.encoder.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.index.search(query_embedding.astype('float32'), k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.documents):
                results.append((self.documents[idx], float(score)))
        
        return results
    
    def get_relevant_context(self, query: str, max_results: int = 3) -> str:
        """Get relevant context for a query as formatted text."""
        results = self.search(query, k=max_results)
        
        context_parts = []
        for doc, score in results:
            if doc.get("type") == "manual":
                context = f"Manual Section: {doc.get('title', 'Unknown')}\n{doc.get('content', '')}"
            else:
                context = f"Similar Ticket: {doc.get('subject', 'Unknown')}\nIssue: {doc.get('body', '')}\nResolution: {doc.get('answer', '')}"
            
            context_parts.append(f"[Relevance: {score:.3f}]\n{context}")
        
        return "\n\n---\n\n".join(context_parts)
