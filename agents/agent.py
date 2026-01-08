from langchain.agents import initialize_agent, Tool
from langchain.llms import HuggingFacePipeline
from transformers import pipeline
from rag.rag_system import RAGSystem
from models.ml_model import MLModel
from agents.retrieval_agent import InformationRetrievalAgent
from agents.policy_agent import PolicyInterpretationAgent
from agents.verification_agent import VerificationAgent
from agents.orchestrator import AgentOrchestrator
from utils.metrics_logger import MetricsLogger
from utils.safety_checker import SafetyChecker

class AssistanceAgent:
    """
    Main Assistance Agent - Coordinator of all AI subsystems.
    
    Purpose: Single entry point for the entire AI system. Initializes, integrates,
    and coordinates all 6 agents, safety checking, and metrics logging.
    
    Architecture:
    1. Safety Checker - Validates query safety (legal, medical, privacy, financial, political)
    2. ML Model - Intent classification (admissions, exams, scholarships, policies, general)
    3. RAG System - Document embedding, storage, and retrieval
    4. Information Retrieval Agent - Semantic search in document database
    5. Policy Interpretation Agent - Simplifies policies with LLM
    6. Verification Agent - Verifies answers against source documents
    7. Metrics Logger - Tracks performance and usage statistics
    8. Agent Orchestrator - Coordinates full 7-step pipeline
    
    Usage:
        agent = AssistanceAgent(data_dir="data/")
        result = agent.process_orchestrated(query="What are scholarship requirements?")
    """
    
    def __init__(self, data_dir):
        """
        Initialize all subsystems and agents.
        
        Args:
            data_dir (str): Directory containing education policy documents (TXT/PDF)
            
        Initialization Order:
        1. Safety Checker & Metrics Logger - Used throughout pipeline
        2. RAG System - Loads and indexes all documents
        3. ML Model - Trains intent classifier
        4. Specialized Agents - Initialize with dependencies
        5. LLM - Single instance for efficiency
        6. Orchestrator - Coordinates all agents
        """
        
        # Safety and monitoring infrastructure
        # These are initialized first as they're used throughout
        self.safety_checker = SafetyChecker()
        self.metrics_logger = MetricsLogger("data/metrics_log.jsonl")
        
        # RAG system initialization
        # Loads documents from data_dir, generates embeddings, builds FAISS index
        # Expensive operation (minutes for large corpus), done once on startup
        self.rag = RAGSystem(data_dir)
        
        # Intent classification model
        # Trains on 15 sample queries (3 per category)
        # Can be retrained with larger dataset for better accuracy
        self.ml = MLModel()
        
        # Specialized agents - Each operates on different knowledge/capability
        self.retrieval_agent = InformationRetrievalAgent(self.rag.vectorstore)
        self.policy_agent = PolicyInterpretationAgent(self.rag.vectorstore)
        self.verification_agent = VerificationAgent(confidence_threshold=0.5)
        
        # Language model
        # GPT-2 chosen for: local execution, fast inference, reasonable quality
        # Could swap for: BERT, T5, Llama for better quality (slower)
        pipe = pipeline("text-generation", model="gpt2", max_length=512, truncation=True)
        llm = HuggingFacePipeline(pipeline=pipe)
        
        # Orchestrator - Coordinates all agents in proper sequence
        # Implements 7-step pipeline: Safety → Intent → Retrieval → Generation → Filtering → Verification → Logging
        self.orchestrator = AgentOrchestrator(
            ml_model=self.ml,
            retrieval_agent=self.retrieval_agent,
            policy_agent=self.policy_agent,
            verification_agent=self.verification_agent,
            llm=llm,
            metrics_logger=self.metrics_logger,
            safety_checker=self.safety_checker
        )
        
        # Cache for last retrieval results (used for verification)
        self.last_retrieved_docs = []

        # LLM instance
        self.llm = llm

        # Tools for legacy agent framework
        # These support alternative LangChain agent implementation
        tools = [
            Tool(
                name="Retrieve_Documents",
                func=self._retrieve_and_store,
                description="Retrieve top-3 relevant document chunks for a given query."
            ),
            Tool(
                name="Interpret_Policy",
                func=lambda q: str(self.policy_agent.interpret_policy(q)),
                description="Simplify complex education policies into student-friendly language with source citations."
            ),
            Tool(
                name="Categorize_Query",
                func=self.ml.predict_intent,
                description="Categorize the user's query into educational categories."
            )
        ]

        # Initialize LangChain agent framework
        # Alternative to orchestrator; uses ReAct pattern (Reason + Act)
        # Current system prefers orchestrator for deterministic control flow
        self.agent = initialize_agent(tools, llm, agent="zero-shot-react-description", verbose=True)

    def _retrieve_and_store(self, query):
        """
        Retrieve documents and cache for later verification.
        
        Helper method for LangChain agent framework.
        Stores results in self.last_retrieved_docs for verification use.
        
        Args:
            query (str): User query
            
        Returns:
            str: Concatenated document chunks
        """
        self.last_retrieved_docs = self.retrieval_agent.retrieve(query, k=3)
        return "\n".join(self.last_retrieved_docs)

    def respond(self, query):
        """
        Generate response using LangChain agent framework.
        
        Legacy method - prefer process_orchestrated() for better control.
        
        Process:
        1. Classify query intent
        2. Use LangChain agent with tools (retrieve, interpret, categorize)
        3. Return generated response
        
        Args:
            query (str): User question
            
        Returns:
            str: Response text
        """
        category = self.ml.predict_intent(query)
        response = self.agent.run(f"Query: {query}. Category: {category}. Use the tools to provide assistance.")
        return response

    def respond_with_verification(self, query):
        """
        Generate response and verify against sources.
        
        Legacy method - prefer process_orchestrated() with enable_verification=True.
        
        Process:
        1. Generate response using respond()
        2. Verify answer against retrieved documents
        3. Return answer + verification metrics
        
        Args:
            query (str): User question
            
        Returns:
            dict: {
                "answer": str - Generated response,
                "verification": dict - Confidence score, flags, explanation
            }
        """
        response = self.respond(query)
        
        # Verify the response
        verification_result = self.verification_agent.verify_answer(
            answer=response,
            source_documents=self.last_retrieved_docs,
            query=query
        )
        
        return {
            "answer": response,
            "verification": verification_result
        }
    
    def process_orchestrated(self, query: str, enable_verification: bool = True):
        """
        Process query using full orchestrator pipeline.
        
        Recommended main entry point for all query processing.
        
        Full 7-step pipeline:
        1. Safety Check - Validate query (legal, medical, privacy, etc.)
        2. Intent Classification - Categorize query (admissions, exams, etc.)
        3. Document Retrieval - Find relevant documents (FAISS)
        4. Response Generation - Use LLM with document context
        5. Response Filtering - Redact PII, flag issues
        6. Answer Verification - Check confidence against sources
        7. Metrics Logging - Record performance data
        
        Args:
            query (str): User question
            enable_verification (bool): Include verification step (default: True)
            
        Returns:
            dict: Comprehensive result with answer, sources, verification, safety warnings
        """
        return self.orchestrator.process(query, enable_verification=enable_verification)
    
    def process_policy_orchestrated(self, query: str):
        """
        Process policy-specific query using orchestrator.
        
        Specialized pipeline for education policy questions.
        Uses PolicyInterpretationAgent instead of generic LLM response.
        
        Process:
        1. Safety Check
        2. Document Retrieval
        3. Policy Interpretation (simplify with LLM)
        4. Verification
        5. Metrics Logging
        
        Args:
            query (str): Question about education policy
            
        Returns:
            dict: Policy interpretation with simplified explanation and sources
        """
        return self.orchestrator.process_policy_query(query)