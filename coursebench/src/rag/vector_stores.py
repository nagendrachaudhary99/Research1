"""
Vector Store Implementations
Supports multiple backends: In-memory, FAISS, ChromaDB
"""

import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import pickle
import json
from pathlib import Path


@dataclass
class RetrievalResult:
    """Result from vector store retrieval"""
    texts: List[str]
    scores: List[float]
    metadata: List[Dict[str, Any]]
    indices: List[int]


class InMemoryVectorStore:
    """Simple in-memory vector store using cosine similarity"""
    
    def __init__(self, dimension: int):
        self.dimension = dimension
        self.vectors = []
        self.texts = []
        self.metadata = []
    
    def add(self, embeddings: np.ndarray, texts: List[str], metadata: List[Dict[str, Any]]):
        """Add vectors to the store"""
        if embeddings.shape[1] != self.dimension:
            raise ValueError(f"Expected dimension {self.dimension}, got {embeddings.shape[1]}")
        
        self.vectors.extend(embeddings)
        self.texts.extend(texts)
        self.metadata.extend(metadata)
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> RetrievalResult:
        """Search for similar vectors using cosine similarity"""
        if len(self.vectors) == 0:
            return RetrievalResult(texts=[], scores=[], metadata=[], indices=[])
        
        vectors_array = np.array(self.vectors)
        
        # Normalize vectors
        query_norm = query_embedding / (np.linalg.norm(query_embedding) + 1e-10)
        vectors_norm = vectors_array / (np.linalg.norm(vectors_array, axis=1, keepdims=True) + 1e-10)
        
        # Compute cosine similarity
        similarities = np.dot(vectors_norm, query_norm.T).flatten()
        
        # Get top k
        k = min(k, len(similarities))
        top_indices = np.argsort(-similarities)[:k]
        
        return RetrievalResult(
            texts=[self.texts[i] for i in top_indices],
            scores=[float(similarities[i]) for i in top_indices],
            metadata=[self.metadata[i] for i in top_indices],
            indices=top_indices.tolist()
        )
    
    def save(self, path: str):
        """Save the vector store"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        data = {
            'dimension': self.dimension,
            'vectors': np.array(self.vectors),
            'texts': self.texts,
            'metadata': self.metadata
        }
        with open(path, 'wb') as f:
            pickle.dump(data, f)
    
    def load(self, path: str):
        """Load the vector store"""
        with open(path, 'rb') as f:
            data = pickle.load(f)
        
        self.dimension = data['dimension']
        self.vectors = data['vectors'].tolist()
        self.texts = data['texts']
        self.metadata = data['metadata']
    
    def count(self) -> int:
        """Get number of vectors in store"""
        return len(self.vectors)


class FAISSVectorStore:
    """FAISS-based vector store for efficient similarity search"""
    
    def __init__(self, dimension: int, index_type: str = 'flat'):
        """
        Initialize FAISS vector store
        
        Args:
            dimension: Embedding dimension
            index_type: 'flat' (exact) or 'ivf' (approximate but faster)
        """
        try:
            import faiss
            self.faiss = faiss
        except ImportError:
            raise ImportError("Install faiss: pip install faiss-cpu")
        
        self.dimension = dimension
        self.index_type = index_type
        
        # Create index
        if index_type == 'flat':
            self.index = faiss.IndexFlatIP(dimension)  # Inner product (for normalized vectors = cosine)
        elif index_type == 'ivf':
            # IVF index for faster search on large datasets
            quantizer = faiss.IndexFlatIP(dimension)
            self.index = faiss.IndexIVFFlat(quantizer, dimension, 100)  # 100 clusters
            self.needs_training = True
        else:
            raise ValueError(f"Unknown index type: {index_type}")
        
        self.texts = []
        self.metadata = []
    
    def add(self, embeddings: np.ndarray, texts: List[str], metadata: List[Dict[str, Any]]):
        """Add vectors to the store"""
        if embeddings.shape[1] != self.dimension:
            raise ValueError(f"Expected dimension {self.dimension}, got {embeddings.shape[1]}")
        
        # Normalize embeddings for cosine similarity
        embeddings_normalized = embeddings / (np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-10)
        
        # Train index if needed
        if hasattr(self, 'needs_training') and self.needs_training:
            self.index.train(embeddings_normalized.astype('float32'))
            self.needs_training = False
        
        # Add to index
        self.index.add(embeddings_normalized.astype('float32'))
        self.texts.extend(texts)
        self.metadata.extend(metadata)
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> RetrievalResult:
        """Search for similar vectors"""
        if self.index.ntotal == 0:
            return RetrievalResult(texts=[], scores=[], metadata=[], indices=[])
        
        # Normalize query
        query_normalized = query_embedding / (np.linalg.norm(query_embedding) + 1e-10)
        query_normalized = query_normalized.reshape(1, -1).astype('float32')
        
        # Search
        k = min(k, self.index.ntotal)
        scores, indices = self.index.search(query_normalized, k)
        
        scores = scores[0].tolist()
        indices = indices[0].tolist()
        
        return RetrievalResult(
            texts=[self.texts[i] for i in indices],
            scores=scores,
            metadata=[self.metadata[i] for i in indices],
            indices=indices
        )
    
    def save(self, path: str):
        """Save the vector store"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        self.faiss.write_index(self.index, f"{path}.faiss")
        
        # Save metadata
        metadata_dict = {
            'dimension': self.dimension,
            'index_type': self.index_type,
            'texts': self.texts,
            'metadata': self.metadata
        }
        with open(f"{path}.meta", 'wb') as f:
            pickle.dump(metadata_dict, f)
    
    def load(self, path: str):
        """Load the vector store"""
        # Load FAISS index
        self.index = self.faiss.read_index(f"{path}.faiss")
        
        # Load metadata
        with open(f"{path}.meta", 'rb') as f:
            metadata_dict = pickle.load(f)
        
        self.dimension = metadata_dict['dimension']
        self.index_type = metadata_dict['index_type']
        self.texts = metadata_dict['texts']
        self.metadata = metadata_dict['metadata']
    
    def count(self) -> int:
        """Get number of vectors in store"""
        return self.index.ntotal


class ChromaDBVectorStore:
    """ChromaDB-based vector store"""
    
    def __init__(self, collection_name: str = "documents", persist_directory: Optional[str] = None):
        """
        Initialize ChromaDB vector store
        
        Args:
            collection_name: Name of the collection
            persist_directory: Directory to persist the database
        """
        try:
            import chromadb
            from chromadb.config import Settings
            
            if persist_directory:
                self.client = chromadb.Client(Settings(
                    persist_directory=persist_directory,
                    anonymized_telemetry=False
                ))
            else:
                self.client = chromadb.Client()
            
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            self.collection_name = collection_name
            
        except ImportError:
            raise ImportError("Install chromadb: pip install chromadb")
    
    def add(self, embeddings: np.ndarray, texts: List[str], metadata: List[Dict[str, Any]]):
        """Add vectors to ChromaDB"""
        # ChromaDB expects string IDs
        ids = [f"doc_{i}" for i in range(self.collection.count(), self.collection.count() + len(texts))]
        
        # Convert metadata to strings (ChromaDB requirement)
        metadata_str = []
        for meta in metadata:
            meta_str = {k: str(v) for k, v in meta.items()}
            metadata_str.append(meta_str)
        
        self.collection.add(
            embeddings=embeddings.tolist(),
            documents=texts,
            metadatas=metadata_str,
            ids=ids
        )
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> RetrievalResult:
        """Search for similar vectors"""
        if self.collection.count() == 0:
            return RetrievalResult(texts=[], scores=[], metadata=[], indices=[])
        
        k = min(k, self.collection.count())
        
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=k
        )
        
        texts = results['documents'][0] if results['documents'] else []
        distances = results['distances'][0] if results['distances'] else []
        metadatas = results['metadatas'][0] if results['metadatas'] else []
        
        # Convert distances to similarity scores (ChromaDB returns distances)
        scores = [1.0 - d for d in distances]
        
        return RetrievalResult(
            texts=texts,
            scores=scores,
            metadata=metadatas,
            indices=list(range(len(texts)))
        )
    
    def count(self) -> int:
        """Get number of vectors in store"""
        return self.collection.count()


class VectorStoreFactory:
    """Factory for creating vector stores"""
    
    @staticmethod
    def create(store_type: str, dimension: int, **kwargs) -> Any:
        """
        Create a vector store
        
        Args:
            store_type: 'inmemory', 'faiss', or 'chromadb'
            dimension: Embedding dimension
            **kwargs: Additional arguments for the store
        """
        if store_type == 'inmemory':
            return InMemoryVectorStore(dimension)
        elif store_type == 'faiss':
            return FAISSVectorStore(dimension, **kwargs)
        elif store_type == 'chromadb':
            return ChromaDBVectorStore(**kwargs)
        else:
            raise ValueError(f"Unknown store type: {store_type}")


# Example usage
if __name__ == "__main__":
    # Test in-memory store
    print("Testing In-Memory Vector Store...")
    store = InMemoryVectorStore(dimension=128)
    
    # Add some random vectors
    vectors = np.random.rand(10, 128)
    texts = [f"Document {i}" for i in range(10)]
    metadata = [{'id': i, 'source': 'test'} for i in range(10)]
    
    store.add(vectors, texts, metadata)
    
    # Search
    query = np.random.rand(128)
    results = store.search(query, k=3)
    
    print(f"Found {len(results.texts)} results")
    for text, score in zip(results.texts, results.scores):
        print(f"  - {text}: {score:.4f}")
    
    print("\nVector store test successful!")

