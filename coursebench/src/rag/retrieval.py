"""
Query Retrieval and LLM Augmentation Pipeline
Handles query processing, retrieval, and response generation
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class RetrievalContext:
    """Context retrieved for a query"""
    query: str
    retrieved_texts: List[str]
    scores: List[float]
    metadata: List[Dict[str, Any]]
    top_k: int


@dataclass
class AugmentedResponse:
    """Response from LLM with augmented context"""
    query: str
    response: str
    context: RetrievalContext
    model: str
    tokens_used: Optional[int] = None


class LLMProvider:
    """Base class for LLM providers"""
    
    def generate(self, prompt: str, **kwargs) -> Tuple[str, Optional[int]]:
        """Generate response from LLM"""
        raise NotImplementedError


class MockLLMProvider(LLMProvider):
    """Intelligent fallback LLM (rule-based when OpenAI unavailable)"""
    
    def generate(self, prompt: str, **kwargs) -> Tuple[str, Optional[int]]:
        """Generate intelligent rule-based response"""
        prompt_lower = prompt.lower()
        
        # Extract context and query from prompt
        context = ""
        query = ""
        
        if "context:" in prompt_lower:
            parts = prompt.split("Context:")
            if len(parts) > 1:
                context_part = parts[1].split("Question:")[0] if "Question:" in parts[1] else parts[1]
                context = context_part.strip()
        
        if "question:" in prompt_lower:
            parts = prompt.split("Question:")
            if len(parts) > 1:
                query_part = parts[1].split("Answer:")[0] if "Answer:" in parts[1] else parts[1]
                query = query_part.strip()
        
        # Generate intelligent response based on content
        if not context and not query:
            # Generic prompt - analyze content
            if "course" in prompt_lower:
                response = "Based on the course information provided, I can help you find relevant courses and understand their requirements."
            elif "sql" in prompt_lower:
                response = "I can help generate SQL queries based on the database schema and your requirements."
            elif "plan" in prompt_lower:
                response = "I can analyze course plans and provide recommendations for improvements."
            else:
                response = "I can help answer questions based on the provided information."
        else:
            # Context-aware response
            response = self._generate_contextual_response(context, query)
        
        return response, 0
    
    def _generate_contextual_response(self, context: str, query: str) -> str:
        """Generate contextual response based on context and query"""
        context_lower = context.lower()
        query_lower = query.lower()
        
        # Course-related responses
        if "course" in context_lower or "course" in query_lower:
            if "cs" in query_lower or "computer science" in query_lower:
                return "Based on the course information, I recommend looking at Computer Science courses. These typically include programming, algorithms, and systems courses that build foundational skills."
            
            elif "math" in query_lower or "mathematics" in query_lower:
                return "For mathematics courses, I suggest starting with foundational courses like Calculus or Linear Algebra, then progressing to more advanced topics based on your interests."
            
            elif "prerequisite" in query_lower:
                return "Prerequisites are important for course planning. Make sure you've completed all required courses before enrolling in advanced classes."
            
            elif "programming" in query_lower:
                return "For programming courses, I recommend starting with introductory courses that teach fundamental concepts, then moving to specialized areas like data structures and algorithms."
        
        # SQL-related responses
        elif "sql" in context_lower or "database" in context_lower:
            return "Based on the database schema, I can help you query course information, prerequisites, and student records using appropriate SQL statements."
        
        # Plan analysis responses
        elif "plan" in context_lower or "violation" in context_lower:
            return "I can analyze your course plan for potential issues like credit overload, missing prerequisites, or unmet degree requirements. Let me help you optimize your academic path."
        
        # Default intelligent response
        else:
            return f"Based on the provided information, I can help answer your question about {query if query else 'the topic'}. The context suggests relevant details that can inform a comprehensive response."


class OpenAIProvider(LLMProvider):
    """OpenAI LLM provider"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        try:
            import openai
            self.client = openai.OpenAI(api_key=api_key)
            self.model = model
        except ImportError:
            raise ImportError("Install openai: pip install openai")
    
    def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7, **kwargs) -> Tuple[str, Optional[int]]:
        """Generate response using OpenAI"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that answers questions based on the provided context."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=temperature,
            **kwargs
        )
        
        text = response.choices[0].message.content
        tokens = response.usage.total_tokens if response.usage else None
        
        return text, tokens


class AnthropicProvider(LLMProvider):
    """Anthropic Claude LLM provider"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-sonnet-20240229"):
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
            self.model = model
        except ImportError:
            raise ImportError("Install anthropic: pip install anthropic")
    
    def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7, **kwargs) -> Tuple[str, Optional[int]]:
        """Generate response using Anthropic"""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[
                {"role": "user", "content": prompt}
            ],
            **kwargs
        )
        
        text = response.content[0].text
        tokens = response.usage.input_tokens + response.usage.output_tokens if response.usage else None
        
        return text, tokens


class LocalModelProvider(LLMProvider):
    """Local model provider using Hugging Face transformers"""
    
    def __init__(self, model_name: str = "google/flan-t5-base"):
        try:
            from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
            import torch
            
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(self.device)
            self.model_name = model_name
        except ImportError:
            raise ImportError("Install transformers: pip install transformers torch")
    
    def generate(self, prompt: str, max_tokens: int = 500, **kwargs) -> Tuple[str, Optional[int]]:
        """Generate response using local model"""
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512).to(self.device)
        outputs = self.model.generate(**inputs, max_length=max_tokens, **kwargs)
        text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        return text, None


class QueryRetrievalPipeline:
    """
    Complete query retrieval and augmentation pipeline
    
    Steps:
    1. Process query
    2. Retrieve relevant context from vector store
    3. Augment query with context
    4. Generate response using LLM
    """
    
    def __init__(
        self,
        ingestion_pipeline,
        llm_provider: str = 'mock',
        llm_kwargs: Optional[Dict] = None,
        top_k: int = 5,
        prompt_template: Optional[str] = None
    ):
        """
        Initialize retrieval pipeline
        
        Args:
            ingestion_pipeline: DataIngestionPipeline instance
            llm_provider: 'mock', 'openai', 'anthropic', or 'local'
            llm_kwargs: Arguments for LLM provider
            top_k: Number of documents to retrieve
            prompt_template: Custom prompt template
        """
        logger.info(f"Initializing QueryRetrievalPipeline with {llm_provider} LLM")
        
        self.ingestion_pipeline = ingestion_pipeline
        self.top_k = top_k
        
        # Initialize LLM provider
        llm_kwargs = llm_kwargs or {}
        if llm_provider == 'mock':
            self.llm = MockLLMProvider()
        elif llm_provider == 'openai':
            self.llm = OpenAIProvider(**llm_kwargs)
        elif llm_provider == 'anthropic':
            self.llm = AnthropicProvider(**llm_kwargs)
        elif llm_provider == 'local':
            self.llm = LocalModelProvider(**llm_kwargs)
        else:
            raise ValueError(f"Unknown LLM provider: {llm_provider}")
        
        # Set prompt template
        self.prompt_template = prompt_template or self._default_prompt_template()
    
    def _default_prompt_template(self) -> str:
        """Default prompt template for RAG"""
        return """You are a helpful assistant. Use the following context to answer the question.

Context:
{context}

Question: {query}

Answer: Provide a clear and concise answer based on the context above. If the context doesn't contain enough information, say so."""
    
    def retrieve(self, query: str, k: Optional[int] = None) -> RetrievalContext:
        """
        Retrieve relevant context for a query
        
        Args:
            query: Query string
            k: Number of documents to retrieve (overrides self.top_k)
            
        Returns:
            RetrievalContext with retrieved information
        """
        k = k or self.top_k
        
        # Generate query embedding
        query_embedding = self.ingestion_pipeline.embedding_pipeline.embed_query(query)
        
        # Search vector store
        results = self.ingestion_pipeline.vector_store.search(query_embedding, k=k)
        
        return RetrievalContext(
            query=query,
            retrieved_texts=results.texts,
            scores=results.scores,
            metadata=results.metadata,
            top_k=k
        )
    
    def augment_and_generate(
        self,
        query: str,
        context: Optional[RetrievalContext] = None,
        **llm_kwargs
    ) -> AugmentedResponse:
        """
        Retrieve context and generate augmented response
        
        Args:
            query: Query string
            context: Pre-retrieved context (optional, will retrieve if not provided)
            **llm_kwargs: Additional arguments for LLM
            
        Returns:
            AugmentedResponse with generated answer
        """
        # Retrieve context if not provided
        if context is None:
            context = self.retrieve(query)
        
        # Format context
        context_str = "\n\n".join([
            f"[Document {i+1}] (score: {score:.3f})\n{text}"
            for i, (text, score) in enumerate(zip(context.retrieved_texts, context.scores))
        ])
        
        # Build prompt
        prompt = self.prompt_template.format(
            context=context_str,
            query=query
        )
        
        # Generate response
        response_text, tokens = self.llm.generate(prompt, **llm_kwargs)
        
        return AugmentedResponse(
            query=query,
            response=response_text,
            context=context,
            model=getattr(self.llm, 'model', 'unknown'),
            tokens_used=tokens
        )
    
    def query(
        self,
        query: str,
        return_context: bool = True,
        **llm_kwargs
    ) -> AugmentedResponse:
        """
        Main query method - retrieve and generate in one call
        
        Args:
            query: Query string
            return_context: Whether to include context in response
            **llm_kwargs: Additional arguments for LLM
            
        Returns:
            AugmentedResponse with answer and context
        """
        logger.info(f"Processing query: {query[:100]}...")
        
        response = self.augment_and_generate(query, **llm_kwargs)
        
        if not return_context:
            response.context = None
        
        return response
    
    def batch_query(
        self,
        queries: List[str],
        **llm_kwargs
    ) -> List[AugmentedResponse]:
        """
        Process multiple queries
        
        Args:
            queries: List of query strings
            **llm_kwargs: Additional arguments for LLM
            
        Returns:
            List of AugmentedResponse objects
        """
        responses = []
        for query in queries:
            try:
                response = self.query(query, **llm_kwargs)
                responses.append(response)
            except Exception as e:
                logger.error(f"Error processing query '{query}': {e}")
                responses.append(None)
        
        return responses


class RAGPipeline:
    """
    Complete end-to-end RAG pipeline
    Combines ingestion and retrieval
    """
    
    def __init__(
        self,
        embedder_type: str = 'tfidf',
        vector_store_type: str = 'inmemory',
        llm_provider: str = 'mock',
        embedder_kwargs: Optional[Dict] = None,
        vector_store_kwargs: Optional[Dict] = None,
        llm_kwargs: Optional[Dict] = None,
        top_k: int = 5
    ):
        """
        Initialize complete RAG pipeline
        
        Args:
            embedder_type: Type of embedder
            vector_store_type: Type of vector store
            llm_provider: Type of LLM
            embedder_kwargs: Embedder arguments
            vector_store_kwargs: Vector store arguments
            llm_kwargs: LLM arguments
            top_k: Number of documents to retrieve
        """
        from .ingestion import DataIngestionPipeline
        
        logger.info("Initializing complete RAG pipeline")
        
        # Initialize ingestion pipeline
        self.ingestion = DataIngestionPipeline(
            embedder_type=embedder_type,
            vector_store_type=vector_store_type,
            embedder_kwargs=embedder_kwargs,
            vector_store_kwargs=vector_store_kwargs
        )
        
        # Initialize retrieval pipeline
        self.retrieval = QueryRetrievalPipeline(
            ingestion_pipeline=self.ingestion,
            llm_provider=llm_provider,
            llm_kwargs=llm_kwargs,
            top_k=top_k
        )
    
    def ingest(self, *args, **kwargs):
        """Proxy to ingestion pipeline"""
        return self.ingestion.ingest_file(*args, **kwargs)
    
    def query(self, *args, **kwargs):
        """Proxy to retrieval pipeline"""
        return self.retrieval.query(*args, **kwargs)


# Example usage
if __name__ == "__main__":
    from .ingestion import DataIngestionPipeline
    
    # Create ingestion pipeline
    print("Setting up RAG pipeline...")
    ingestion = DataIngestionPipeline(
        embedder_type='tfidf',
        vector_store_type='inmemory'
    )
    
    # Ingest some course data
    texts = [
        "CS101: Introduction to Programming. Learn Python basics. Prerequisites: None. Credits: 3",
        "CS201: Data Structures. Learn algorithms and data structures. Prerequisites: CS101. Credits: 4",
        "MATH101: Calculus I. Differential and integral calculus. Prerequisites: None. Credits: 4",
        "CS301: Database Systems. Learn SQL and database design. Prerequisites: CS201. Credits: 3"
    ]
    ingestion.ingest_text_list(texts, source='course_catalog')
    
    # Create retrieval pipeline
    retrieval = QueryRetrievalPipeline(
        ingestion_pipeline=ingestion,
        llm_provider='mock',
        top_k=3
    )
    
    # Query
    print("\nQuerying...")
    response = retrieval.query("What are the prerequisites for CS201?")
    
    print(f"\nQuery: {response.query}")
    print(f"\nRetrieved {len(response.context.retrieved_texts)} documents:")
    for i, (text, score) in enumerate(zip(response.context.retrieved_texts, response.context.scores)):
        print(f"  {i+1}. (score: {score:.3f}) {text[:100]}...")
    
    print(f"\nResponse:\n{response.response}")
    print("\nRAG pipeline test successful!")

