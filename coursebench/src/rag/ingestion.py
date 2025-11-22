"""
Complete Data Ingestion Pipeline
Orchestrates parsing, embedding, and storage
"""

from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import logging

from .parsers import UniversalParser, Document
from .embeddings import EmbeddingPipeline, TextChunker
from .vector_stores import VectorStoreFactory, RetrievalResult

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataIngestionPipeline:
    """
    Complete data ingestion pipeline for RAG
    
    Steps:
    1. Parse documents from various formats
    2. Chunk long documents
    3. Generate embeddings
    4. Store in vector store
    """
    
    def __init__(
        self,
        embedder_type: str = 'tfidf',
        vector_store_type: str = 'inmemory',
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        embedder_kwargs: Optional[Dict] = None,
        vector_store_kwargs: Optional[Dict] = None
    ):
        """
        Initialize ingestion pipeline
        
        Args:
            embedder_type: 'tfidf', 'sentence-transformer', or 'openai'
            vector_store_type: 'inmemory', 'faiss', or 'chromadb'
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
            embedder_kwargs: Arguments for embedder
            vector_store_kwargs: Arguments for vector store
        """
        logger.info(f"Initializing DataIngestionPipeline with {embedder_type} embedder and {vector_store_type} store")
        
        self.parser = UniversalParser()
        self.chunker = TextChunker(chunk_size=chunk_size, overlap=chunk_overlap)
        
        # Initialize embedder
        embedder_kwargs = embedder_kwargs or {}
        self.embedding_pipeline = EmbeddingPipeline(
            embedder_type=embedder_type,
            **embedder_kwargs
        )
        
        # Initialize vector store (will update dimension after first embedding)
        vector_store_kwargs = vector_store_kwargs or {}
        self.vector_store_type = vector_store_type
        self.vector_store_kwargs = vector_store_kwargs
        self.vector_store = None  # Will be created after first embedding
        
        self.documents = []
        self.is_fitted = False
    
    def ingest_file(self, file_path: str, chunk: bool = True, **parse_kwargs) -> int:
        """
        Ingest a single file
        
        Args:
            file_path: Path to file
            chunk: Whether to chunk the documents
            **parse_kwargs: Additional arguments for parser
            
        Returns:
            Number of documents/chunks ingested
        """
        logger.info(f"Ingesting file: {file_path}")
        
        # Parse document
        docs = self.parser.parse(file_path, **parse_kwargs)
        
        # Chunk if requested
        if chunk:
            docs = self.chunker.chunk_documents(docs)
        
        # Store documents
        self.documents.extend(docs)
        
        # Generate embeddings
        embedding_result = self.embedding_pipeline.process_documents(docs, ingestion_pipeline=self)
        
        # Add to vector store
        self.vector_store.add(
            embedding_result.embeddings,
            embedding_result.texts,
            embedding_result.metadata
        )
        
        logger.info(f"Ingested {len(docs)} document(s) from {file_path}")
        return len(docs)
    
    def ingest_files(self, file_paths: List[str], chunk: bool = True, **parse_kwargs) -> int:
        """
        Ingest multiple files
        
        Args:
            file_paths: List of file paths
            chunk: Whether to chunk the documents
            **parse_kwargs: Additional arguments for parser
            
        Returns:
            Total number of documents/chunks ingested
        """
        total = 0
        for file_path in file_paths:
            try:
                count = self.ingest_file(file_path, chunk=chunk, **parse_kwargs)
                total += count
            except Exception as e:
                logger.error(f"Error ingesting {file_path}: {e}")
        
        return total
    
    def ingest_directory(
        self,
        directory: str,
        extensions: Optional[List[str]] = None,
        recursive: bool = True,
        chunk: bool = True,
        **parse_kwargs
    ) -> int:
        """
        Ingest all files in a directory
        
        Args:
            directory: Directory path
            extensions: List of file extensions to include (e.g., ['.pdf', '.html'])
            recursive: Whether to search subdirectories
            chunk: Whether to chunk the documents
            **parse_kwargs: Additional arguments for parser
            
        Returns:
            Total number of documents/chunks ingested
        """
        directory_path = Path(directory)
        
        if not directory_path.exists():
            raise ValueError(f"Directory does not exist: {directory}")
        
        # Find files
        if recursive:
            files = list(directory_path.rglob('*'))
        else:
            files = list(directory_path.glob('*'))
        
        # Filter by extension
        if extensions:
            files = [f for f in files if f.suffix.lower() in extensions]
        else:
            # Default supported extensions
            files = [f for f in files if f.suffix.lower() in ['.pdf', '.html', '.htm', '.csv', '.json', '.sql']]
        
        # Filter out directories
        files = [f for f in files if f.is_file()]
        
        logger.info(f"Found {len(files)} files in {directory}")
        
        # Ingest files
        file_paths = [str(f) for f in files]
        return self.ingest_files(file_paths, chunk=chunk, **parse_kwargs)
    
    def ingest_database(
        self,
        connection_string: str,
        table_name: str,
        text_columns: Optional[List[str]] = None,
        chunk: bool = False
    ) -> int:
        """
        Ingest data from a database table
        
        Args:
            connection_string: Database connection string
            table_name: Name of the table
            text_columns: Columns to use for text content
            chunk: Whether to chunk the documents
            
        Returns:
            Number of rows ingested
        """
        logger.info(f"Ingesting from database: {table_name}")
        
        # Parse database
        docs = self.parser.parse_database(connection_string, table_name, text_columns=text_columns)
        
        # Chunk if requested
        if chunk:
            docs = self.chunker.chunk_documents(docs)
        
        # Store documents
        self.documents.extend(docs)
        
        # Generate embeddings
        embedding_result = self.embedding_pipeline.process_documents(docs, ingestion_pipeline=self)
        
        # Add to vector store
        self.vector_store.add(
            embedding_result.embeddings,
            embedding_result.texts,
            embedding_result.metadata
        )
        
        logger.info(f"Ingested {len(docs)} row(s) from {table_name}")
        return len(docs)
    
    def ingest_text_list(
        self,
        texts: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
        source: str = "direct_input"
    ) -> int:
        """
        Ingest a list of text strings directly
        
        Args:
            texts: List of text strings
            metadata: Optional metadata for each text
            source: Source identifier
            
        Returns:
            Number of texts ingested
        """
        logger.info(f"Ingesting {len(texts)} texts from {source}")
        
        from .parsers import Document
        
        # Create documents
        if metadata is None:
            metadata = [{'index': i} for i in range(len(texts))]
        
        docs = [
            Document(
                content=text,
                metadata=meta,
                source=source,
                doc_type='text'
            )
            for text, meta in zip(texts, metadata)
        ]
        
        # Store documents
        self.documents.extend(docs)
        
        # Generate embeddings
        embedding_result = self.embedding_pipeline.process_documents(docs, ingestion_pipeline=self)
        
        # Add to vector store
        self.vector_store.add(
            embedding_result.embeddings,
            embedding_result.texts,
            embedding_result.metadata
        )
        
        logger.info(f"Ingested {len(texts)} texts")
        return len(texts)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about ingested data"""
        return {
            'total_documents': len(self.documents),
            'vector_store_count': self.vector_store.count() if self.vector_store else 0,
            'embedding_dimension': self.embedding_pipeline.get_dimension() if self.embedding_pipeline.embedder.is_fitted else 0
        }
    
    def save(self, path: str):
        """Save the pipeline state"""
        logger.info(f"Saving pipeline to {path}")
        
        # Save metadata
        import json
        metadata = {
            'embedding_dimension': self.embedding_pipeline.get_dimension(),
            'embedder_type': self.embedding_pipeline.embedder_type,
            'vector_store_type': self.vector_store_type
        }
        metadata_path = f"{path}_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Save vector store
        if self.vector_store:
            self.vector_store.save(f"{path}_vectorstore")
        
        # Save embedder if applicable
        if hasattr(self.embedding_pipeline.embedder, 'save'):
            self.embedding_pipeline.embedder.save(f"{path}_embedder.pkl")
        
        logger.info("Pipeline saved successfully")
    
    def load(self, path: str):
        """Load the pipeline state"""
        logger.info(f"Loading pipeline from {path}")
        
        # Initialize vector store if it doesn't exist yet
        if self.vector_store is None:
            from .vector_stores import VectorStoreFactory
            # Load metadata to get actual dimension
            metadata_path = f"{path}_metadata.json"
            if Path(metadata_path).exists():
                import json
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
                    actual_dim = metadata.get('embedding_dimension', 768)
            else:
                # Fallback to default
                actual_dim = 768
            
            self.vector_store = VectorStoreFactory.create(
                self.vector_store_type,
                dimension=actual_dim,
                **self.vector_store_kwargs
            )
        
        # Load vector store
        self.vector_store.load(f"{path}_vectorstore")
        
        # Load embedder if applicable
        if hasattr(self.embedding_pipeline.embedder, 'load'):
            embedder_path = f"{path}_embedder.pkl"
            if Path(embedder_path).exists():
                self.embedding_pipeline.embedder.load(embedder_path)
        
        logger.info("Pipeline loaded successfully")


# Example usage
if __name__ == "__main__":
    # Example 1: Ingest PDF files
    print("Example 1: Basic ingestion pipeline")
    pipeline = DataIngestionPipeline(
        embedder_type='tfidf',
        vector_store_type='inmemory'
    )
    
    # Ingest some text directly
    texts = [
        "CS101: Introduction to Programming. Prerequisites: None. Credits: 3",
        "CS201: Data Structures. Prerequisites: CS101. Credits: 4",
        "MATH101: Calculus I. Prerequisites: None. Credits: 4"
    ]
    pipeline.ingest_text_list(texts, source='course_catalog')
    
    print(f"Stats: {pipeline.get_stats()}")
    print("\nIngestion pipeline test successful!")

