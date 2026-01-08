from typing import Dict, List
from langchain.llms import HuggingFacePipeline
from transformers import pipeline
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import time
from utils.safety_checker import SafetyChecker

class AgentOrchestrator:
    """
    Central coordinator that orchestrates the entire response pipeline.
    
    This orchestrator manages the following workflow:
    1. Safety Check - Validates query against policy/legal/privacy rules
    2. Intent Classification - Determines query category
    3. Document Retrieval - Fetches relevant information via RAG
    4. Response Generation - Creates answer using LLM
    5. Response Filtering - Redacts sensitive data
    6. Verification - Checks answer reliability against sources
    7. Metrics Logging - Tracks performance and accuracy
    
    Architecture Pattern: Chain of Responsibility with Error Handling
    """
    
    def __init__(self, ml_model, retrieval_agent, policy_agent, verification_agent, llm=None, metrics_logger=None):
        """
        Initialize the orchestrator with all required agents.
        
        Args:
            ml_model: Intent classification model
            retrieval_agent: Document retrieval agent
            policy_agent: Policy interpretation agent
            verification_agent: Answer verification agent
            llm: Language model for response generation
            metrics_logger: Optional metrics logger for tracking performance
        """
        self.ml_model = ml_model
        self.retrieval_agent = retrieval_agent
        self.policy_agent = policy_agent
        self.verification_agent = verification_agent
        self.metrics_logger = metrics_logger
        self.safety_checker = SafetyChecker()
        
        # Initialize LLM if not provided
        if llm is None:
            pipe = pipeline("text-generation", model="gpt2", max_length=256, truncation=True)
            self.llm = HuggingFacePipeline(pipeline=pipe)
        else:
            self.llm = llm
        
        # Define response generation prompt
        self.response_prompt = PromptTemplate(
            input_variables=["query", "intent", "context"],
            template="""Based on the following information, provide a helpful and accurate response:

Query: {query}
Intent: {intent}
Context from Documents:
{context}

Response:"""
        )
        
        self.response_chain = LLMChain(llm=self.llm, prompt=self.response_prompt)

    def process(self, query: str, enable_verification: bool = True) -> Dict:
        """
        Orchestrate the complete processing flow.
        
        Args:
            query: User query
            enable_verification: Whether to verify the response
        
        Returns:
            Dictionary with complete processing results
        """
        
        start_time = time.time()
        
        # Step 0: Safety Check
        safety_check = self.safety_checker.check_query_safety(query)
        
        if not safety_check["is_safe"]:
            response_time = time.time() - start_time
            return {
                "status": "blocked",
                "query": query,
                "reason": "Safety check failed",
                "block_message": safety_check["block_message"],
                "safety_warnings": safety_check["disclaimers"],
                "response_time_seconds": round(response_time, 3)
            }
        
        try:
            # Step 1: Classify Intent
            intent = self._classify_intent(query)
            
            # Step 2: Retrieve Relevant Documents
            retrieved_docs = self._retrieve_documents(query)
            
            # Step 3: Generate Response
            response = self._generate_response(query, intent, retrieved_docs)
            
            # Step 3b: Filter response for safety
            filtered_response, response_warnings = self.safety_checker.filter_response(response)
            
            # Step 4: Verify Output (if enabled)
            verification = None
            if enable_verification:
                verification = self._verify_response(filtered_response, retrieved_docs, query)
            
            # Calculate response time
            response_time = time.time() - start_time
            
            # Step 5: Prepare Final Output
            result = {
                "status": "success",
                "query": query,
                "intent": intent,
                "response": filtered_response,
                "retrieved_documents": retrieved_docs,
                "verification": verification,
                "response_time_seconds": round(response_time, 3),
                "safety_warnings": safety_check.get("disclaimers", []) + response_warnings,
                "triggered_safety_categories": safety_check.get("triggered_categories", []),
                "processing_steps": [
                    "Safety Check",
                    "Intent Classification",
                    "Document Retrieval",
                    "Response Generation",
                    "Response Filtering",
                    "Output Verification" if enable_verification else "Verification Skipped"
                ]
            }
            
            # Log metrics if logger is available
            if self.metrics_logger:
                confidence_score = verification["confidence_score"] if verification else None
                self.metrics_logger.log_query_processing(
                    query=query,
                    intent=intent,
                    response_time=response_time,
                    mode="Orchestrated",
                    verification_score=confidence_score,
                    success=True
                )
                
                if verification:
                    self.metrics_logger.log_verification_result(
                        query=query,
                        confidence_score=verification["confidence_score"],
                        is_supported=verification["is_supported"],
                        keyword_overlap=verification["keyword_overlap"],
                        presence_score=verification["presence_score"]
                    )
            
            return result
        
        except Exception as e:
            response_time = time.time() - start_time
            
            if self.metrics_logger:
                self.metrics_logger.log_query_processing(
                    query=query,
                    intent="unknown",
                    response_time=response_time,
                    mode="Orchestrated",
                    success=False,
                    error_message=str(e)
                )
            
            return {
                "status": "error",
                "query": query,
                "error_message": str(e),
                "response_time_seconds": round(response_time, 3),
                "safety_warnings": safety_check.get("disclaimers", [])
            }

    def _classify_intent(self, query: str) -> str:
        """Step 1: Classify the query intent."""
        intent = self.ml_model.predict_intent(query)
        return intent

    def _retrieve_documents(self, query: str, k: int = 3) -> List[str]:
        """Step 2: Retrieve relevant documents."""
        docs = self.retrieval_agent.retrieve(query, k=k)
        return docs

    def _generate_response(self, query: str, intent: str, documents: List[str]) -> str:
        """Step 3: Generate response using LLM."""
        context = "\n---\n".join(documents) if documents else "No relevant documents found."
        
        try:
            response = self.response_chain.run(
                query=query,
                intent=intent,
                context=context
            )
            return response.strip()
        except Exception as e:
            return f"Error generating response: {str(e)}"

    def _verify_response(self, response: str, documents: List[str], query: str) -> Dict:
        """Step 4: Verify the response against source documents."""
        verification = self.verification_agent.verify_answer(
            answer=response,
            source_documents=documents,
            query=query
        )
        return verification

    def process_policy_query(self, query: str) -> Dict:
        """
        Special processing flow for policy-related queries.
        Uses policy agent for interpretation.
        """
        start_time = time.time()
        
        try:
            # Step 1: Classify Intent
            intent = self._classify_intent(query)
            
            # Step 2: Interpret Policy
            policy_result = self.policy_agent.interpret_policy(query)
            
            response_time = time.time() - start_time
            
            # Step 3: Prepare structured output
            result = {
                "status": "success",
                "query": query,
                "intent": intent,
                "type": "policy_interpretation",
                "interpretation": policy_result["interpretation"],
                "sources": policy_result["sources"],
                "disclaimer": policy_result["disclaimer"],
                "response_time_seconds": round(response_time, 3),
                "processing_steps": [
                    "Intent Classification",
                    "Policy Interpretation",
                    "Source Citation"
                ]
            }
            
            # Log metrics
            if self.metrics_logger:
                self.metrics_logger.log_query_processing(
                    query=query,
                    intent=intent,
                    response_time=response_time,
                    mode="Policy Interpreter",
                    success=True
                )
            
            return result
        
        except Exception as e:
            response_time = time.time() - start_time
            
            if self.metrics_logger:
                self.metrics_logger.log_query_processing(
                    query=query,
                    intent="unknown",
                    response_time=response_time,
                    mode="Policy Interpreter",
                    success=False,
                    error_message=str(e)
                )
            
            return {
                "status": "error",
                "query": query,
                "error_message": str(e),
                "response_time_seconds": round(response_time, 3)
            }

    def get_processing_summary(self, result: Dict) -> str:
        """Generate a human-readable summary of the processing."""
        summary = f"""
Processing Summary:
{'='*50}
Query: {result['query']}
Intent: {result['intent']}
Status: {result['status']}
Processing Steps: {' → '.join(result['processing_steps'])}

Response Quality:
{'='*50}
"""
        
        if result.get('verification'):
            verification = result['verification']
            summary += f"""
Confidence Score: {verification['confidence_score']:.0%}
Supported by Sources: {'✅ Yes' if verification['is_supported'] else '❌ No'}
Keyword Overlap: {verification['keyword_overlap']:.0%}
Content Presence: {verification['presence_score']:.0%}
Recommendation: {verification['recommendation']}
"""
        
        return summary
