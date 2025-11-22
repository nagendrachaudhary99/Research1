"""
Enhanced Vector Memory Backend using RAG Pipeline
Integrates data ingestion, embeddings, vector stores, and LLM augmentation
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from rag.ingestion import DataIngestionPipeline
from rag.retrieval import QueryRetrievalPipeline
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorRAGMemory:
    """
    Enhanced Vector Memory with full RAG capabilities
    
    Features:
    - Multi-format data ingestion (PDF, HTML, CSV, SQL, DB)
    - Advanced embeddings (TF-IDF, Sentence Transformers, OpenAI)
    - Multiple vector stores (In-memory, FAISS, ChromaDB)
    - LLM-augmented retrieval
    """
    
    def __init__(
        self,
        embedder_type: str = 'tfidf',
        vector_store_type: str = 'inmemory',
        llm_provider: str = 'mock',
        embedder_kwargs: dict = None,
        vector_store_kwargs: dict = None,
        llm_kwargs: dict = None,
        top_k: int = 15
    ):
        """
        Initialize Vector RAG Memory
        
        Args:
            embedder_type: 'tfidf', 'sentence-transformer', or 'openai'
            vector_store_type: 'inmemory', 'faiss', or 'chromadb'
            llm_provider: 'mock', 'openai', 'anthropic', or 'local'
            embedder_kwargs: Arguments for embedder
            vector_store_kwargs: Arguments for vector store
            llm_kwargs: Arguments for LLM
            top_k: Number of documents to retrieve
        """
        logger.info(f"Initializing VectorRAGMemory with {embedder_type} embedder")
        
        # Initialize ingestion pipeline
        self.ingestion = DataIngestionPipeline(
            embedder_type=embedder_type,
            vector_store_type=vector_store_type,
            embedder_kwargs=embedder_kwargs or {},
            vector_store_kwargs=vector_store_kwargs or {}
        )
        
        # Initialize retrieval pipeline
        self.retrieval = QueryRetrievalPipeline(
            ingestion_pipeline=self.ingestion,
            llm_provider=llm_provider,
            llm_kwargs=llm_kwargs or {},
            top_k=top_k
        )
        
        self.top_k = top_k
        self.catalog = []
        self.by_id = {}
        self.taken = set()
    
    def load(self, catalog, profile, rules):
        """
        Load course catalog and student profile
        
        Args:
            catalog: List of Course objects
            profile: StudentProfile object
            rules: DegreeRequirements object
        """
        logger.info(f"Loading {len(catalog)} courses into Vector RAG Memory")
        
        self.catalog = catalog
        self.by_id = {c.id: c for c in catalog}
        self.taken = set(profile.taken)
        
        # Convert courses to text documents
        texts = []
        metadata = []
        
        for course in catalog:
            # Rich text representation
            text = (
                f"Course ID: {course.id}\n"
                f"Name: {course.name}\n"
                f"Department: {course.dept}\n"
                f"Course Number: {course.number}\n"
                f"Credits: {course.credits}\n"
                f"Time Slot: {course.timeslot}\n"
                f"Prerequisites: {', '.join(course.prereqs) if course.prereqs else 'None'}"
            )
            
            meta = {
                'course_id': course.id,
                'dept': course.dept,
                'number': course.number,
                'credits': course.credits,
                'timeslot': course.timeslot,
                'prereqs': ','.join(course.prereqs)
            }
            
            texts.append(text)
            metadata.append(meta)
        
        # Ingest into vector store
        self.ingestion.ingest_text_list(texts, metadata=metadata, source='course_catalog')
        
        logger.info(f"Loaded {len(catalog)} courses. Vector store count: {self.ingestion.vector_store.count()}")
    
    def load_from_files(self, file_paths: list, **kwargs):
        """
        Load additional data from files (PDF, HTML, CSV, etc.)
        
        Args:
            file_paths: List of file paths
            **kwargs: Additional arguments for parser
        """
        return self.ingestion.ingest_files(file_paths, **kwargs)
    
    def load_from_database(self, connection_string: str, table_name: str, **kwargs):
        """
        Load data from database
        
        Args:
            connection_string: Database connection string
            table_name: Table name
            **kwargs: Additional arguments
        """
        return self.ingestion.ingest_database(connection_string, table_name, **kwargs)
    
    def recall_course(self, query: str, k: int = None):
        """
        Retrieve courses using semantic search
        
        Args:
            query: Query string
            k: Number of courses to retrieve
            
        Returns:
            List of course IDs
        """
        k = k or self.top_k
        
        # Retrieve using vector search
        context = self.retrieval.retrieve(query, k=k)
        
        # Extract course IDs from metadata
        course_ids = []
        for meta in context.metadata:
            course_id = meta.get('course_id')
            if course_id and course_id in self.by_id:
                course_ids.append(course_id)
        
        # Fallback if no courses found
        if not course_ids:
            course_ids = list(self.by_id.keys())[:k]
        
        return course_ids
    
    def recall_course_with_llm(self, query: str, k: int = None, **llm_kwargs):
        """
        Retrieve courses with LLM-augmented response
        
        Args:
            query: Query string
            k: Number of courses to retrieve
            **llm_kwargs: Arguments for LLM
            
        Returns:
            AugmentedResponse object with courses and LLM explanation
        """
        k = k or self.top_k
        
        # Modify query to be course-focused
        course_query = f"Find courses related to: {query}"
        
        # Get augmented response
        response = self.retrieval.query(course_query, **llm_kwargs)
        
        return response
    
    def get_prereqs(self, course_id: str):
        """Get prerequisites for a course"""
        if course_id not in self.by_id:
            return []
        return self.by_id[course_id].prereqs
    
    def has_taken(self, course_id: str):
        """Check if student has taken a course"""
        return course_id in self.taken
    
    def query_degree_counters(self, chosen_ids: list):
        """Count courses by department"""
        cnt = {"cs": 0, "math": 0}
        for cid in chosen_ids:
            if cid in self.by_id:
                d = self.by_id[cid].dept
                if d == "CS":
                    cnt["cs"] += 1
                if d == "MATH":
                    cnt["math"] += 1
        return cnt
    
    def ask_question(self, question: str, **llm_kwargs):
        """
        Ask a general question about courses
        
        Args:
            question: Natural language question
            **llm_kwargs: Arguments for LLM
            
        Returns:
            AugmentedResponse with answer
        """
        return self.retrieval.query(question, **llm_kwargs)
    
    def get_stats(self):
        """Get memory statistics"""
        return {
            'total_courses': len(self.catalog),
            'courses_taken': len(self.taken),
            **self.ingestion.get_stats()
        }
    
    def save(self, path: str):
        """Save memory state"""
        self.ingestion.save(path)
    
    def load_state(self, path: str):
        """Load memory state"""
        self.ingestion.load(path)


# Example usage
if __name__ == "__main__":
    from data.catalog_generator import generate_catalog
    from data.student_profiles import sample_student_profile
    
    print("Testing Vector RAG Memory...")
    
    # Generate test data
    catalog = generate_catalog(size=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    
    # Initialize memory
    memory = VectorRAGMemory(
        embedder_type='tfidf',
        vector_store_type='inmemory',
        llm_provider='mock'
    )
    
    # Load data
    memory.load(catalog, profile, None)
    
    # Test retrieval
    print("\n1. Testing course retrieval:")
    courses = memory.recall_course("programming courses", k=3)
    print(f"Found courses: {courses}")
    
    # Test LLM-augmented retrieval
    print("\n2. Testing LLM-augmented retrieval:")
    response = memory.recall_course_with_llm("What math courses are available?")
    print(f"Response: {response.response[:200]}...")
    
    # Test question answering
    print("\n3. Testing question answering:")
    response = memory.ask_question("What are the prerequisites for advanced CS courses?")
    print(f"Answer: {response.response[:200]}...")
    
    # Get stats
    print(f"\n4. Memory stats: {memory.get_stats()}")
    
    print("\n✅ Vector RAG Memory test successful!")

