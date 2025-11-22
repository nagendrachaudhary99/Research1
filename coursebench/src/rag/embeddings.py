"""
Embedding Generation for RAG Pipeline
Supports multiple embedding models and vector stores
"""

import numpy as np
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
import pickle
from pathlib import Path


@dataclass
class EmbeddingResult:
    """Result of embedding operation"""
    embeddings: np.ndarray
    texts: List[str]
    metadata: List[Dict[str, Any]]


class TFIDFEmbedder:
    """TF-IDF based embeddings (lightweight, no external models needed)"""
    
    def __init__(self, max_features: int = 5000):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.vectorizer = TfidfVectorizer(max_features=max_features)
        self.is_fitted = False
    
    def fit(self, texts: List[str]):
        """Fit the vectorizer on texts"""
        self.vectorizer.fit(texts)
        self.is_fitted = True
    
    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        """Generate embeddings for texts"""
        if not self.is_fitted:
            raise ValueError("Embedder must be fitted first. Call fit() with training texts.")
        
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = self.vectorizer.transform(texts).toarray()
        return embeddings
    
    def get_dimension(self) -> int:
        """Get embedding dimension"""
        if not self.is_fitted:
            # Return default for TF-IDF before fitting
            return self.vectorizer.max_features if self.vectorizer.max_features else 5000
        return len(self.vectorizer.get_feature_names_out())
    
    def save(self, path: str):
        """Save the embedder"""
        with open(path, 'wb') as f:
            pickle.dump(self.vectorizer, f)
    
    def load(self, path: str):
        """Load the embedder"""
        with open(path, 'rb') as f:
            self.vectorizer = pickle.load(f)
        self.is_fitted = True


class SentenceTransformerEmbedder:
    """Sentence Transformer embeddings (high quality, requires model download)"""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize with a model name.
        Popular models:
        - 'all-MiniLM-L6-v2': Fast and efficient (384 dim)
        - 'all-mpnet-base-v2': High quality (768 dim)
        - 'multi-qa-MiniLM-L6-cos-v1': Good for Q&A
        """
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(model_name)
            self.model_name = model_name
            self.is_fitted = True  # Pre-trained models are always ready
        except ImportError:
            raise ImportError("Install sentence-transformers: pip install sentence-transformers")
    
    def fit(self, texts: List[str]):
        """No fitting needed for pre-trained models"""
        pass
    
    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        """Generate embeddings for texts"""
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = self.model.encode(texts, show_progress_bar=False)
        return embeddings
    
    def get_dimension(self) -> int:
        """Get embedding dimension"""
        return self.model.get_sentence_embedding_dimension()


class OpenAIEmbedder:
    """OpenAI embeddings (requires API key)"""
    
    def __init__(self, model: str = "text-embedding-ada-002", api_key: Optional[str] = None):
        """Initialize OpenAI embedder"""
        try:
            import openai
            if api_key:
                openai.api_key = api_key
            self.client = openai.OpenAI(api_key=api_key)
            self.model = model
            self.is_fitted = True  # OpenAI embeddings are always ready
        except ImportError:
            raise ImportError("Install openai: pip install openai")
    
    def fit(self, texts: List[str]):
        """No fitting needed for API-based embeddings"""
        pass
    
    def encode(self, texts: Union[str, List[str]], batch_size: int = 100) -> np.ndarray:
        """Generate embeddings for texts"""
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = self.client.embeddings.create(
                input=batch,
                model=self.model
            )
            batch_embeddings = [item.embedding for item in response.data]
            embeddings.extend(batch_embeddings)
        
        return np.array(embeddings)
    
    def get_dimension(self) -> int:
        """Get embedding dimension"""
        return 1536  # Default for text-embedding-ada-002


class EmbeddingPipeline:
    """Complete embedding pipeline for document processing"""
    
    def __init__(self, embedder_type: str = 'tfidf', **embedder_kwargs):
        """
        Initialize embedding pipeline
        
        Args:
            embedder_type: 'tfidf', 'sentence-transformer', or 'openai'
            **embedder_kwargs: Arguments for the embedder
        """
        self.embedder_type = embedder_type
        
        if embedder_type == 'tfidf':
            self.embedder = TFIDFEmbedder(**embedder_kwargs)
        elif embedder_type == 'sentence-transformer':
            self.embedder = SentenceTransformerEmbedder(**embedder_kwargs)
        elif embedder_type == 'openai':
            self.embedder = OpenAIEmbedder(**embedder_kwargs)
        else:
            raise ValueError(f"Unknown embedder type: {embedder_type}")
    
    def process_documents(self, documents: List[Any], ingestion_pipeline=None) -> EmbeddingResult:
        """
        Process documents and generate embeddings
        
        Args:
            documents: List of Document objects from parsers
            ingestion_pipeline: Optional parent pipeline to update vector store
            
        Returns:
            EmbeddingResult with embeddings, texts, and metadata
        """
        texts = []
        metadata = []
        
        for doc in documents:
            texts.append(doc.content)
            metadata.append({
                'source': doc.source,
                'doc_type': doc.doc_type,
                **doc.metadata
            })
        
        # Fit embedder if needed (only for TF-IDF)
        if self.embedder_type == 'tfidf' and not self.embedder.is_fitted:
            self.embedder.fit(texts)
        
        # Generate embeddings
        embeddings = self.embedder.encode(texts)
        
        # Initialize vector store with actual dimension if parent pipeline provided
        if ingestion_pipeline and ingestion_pipeline.vector_store is None:
            from .vector_stores import VectorStoreFactory
            actual_dim = embeddings.shape[1]
            ingestion_pipeline.vector_store = VectorStoreFactory.create(
                ingestion_pipeline.vector_store_type,
                dimension=actual_dim,
                **ingestion_pipeline.vector_store_kwargs
            )
        
        return EmbeddingResult(
            embeddings=embeddings,
            texts=texts,
            metadata=metadata
        )
    
    def embed_query(self, query: str) -> np.ndarray:
        """Generate embedding for a single query"""
        return self.embedder.encode(query)
    
    def get_dimension(self) -> int:
        """Get embedding dimension"""
        return self.embedder.get_dimension()


# Chunking utilities for long documents
class TextChunker:
    """Split long texts into manageable chunks"""
    
    def __init__(self, chunk_size: int = 512, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.chunk_size - self.overlap):
            chunk = ' '.join(words[i:i + self.chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return chunks if chunks else [text]
    
    def chunk_documents(self, documents: List[Any]) -> List[Any]:
        """Chunk all documents"""
        from .parsers import Document
        
        chunked_docs = []
        for doc in documents:
            chunks = self.chunk(doc.content)
            for idx, chunk in enumerate(chunks):
                chunked_doc = Document(
                    content=chunk,
                    metadata={
                        **doc.metadata,
                        'chunk_index': idx,
                        'total_chunks': len(chunks)
                    },
                    source=doc.source,
                    doc_type=doc.doc_type
                )
                chunked_docs.append(chunked_doc)
        
        return chunked_docs


# Example usage
if __name__ == "__main__":
    # Example: TF-IDF embeddings
    print("Testing TF-IDF Embedder...")
    tfidf_embedder = EmbeddingPipeline(embedder_type='tfidf')
    
    # Example: Sentence Transformer embeddings (requires download)
    # print("Testing Sentence Transformer Embedder...")
    # st_embedder = EmbeddingPipeline(embedder_type='sentence-transformer', model_name='all-MiniLM-L6-v2')
    
    print("Embedding pipeline initialized successfully!")

