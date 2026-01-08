from langchain.llms import HuggingFacePipeline
from transformers import pipeline
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

class PolicyInterpretationAgent:
    """
    Policy Simplification Agent for complex education policies.
    
    Purpose: Transform dense, technical policy language into student-friendly explanations.
    
    Approach:
    1. Retrieve relevant policy documents from RAG system
    2. Use LLM (GPT-2) to simplify technical language
    3. Include legal disclaimer (NOT legal advice)
    4. Cite source documents with metadata
    
    Key Principle: Accessibility
    - Complex policies are barriers for students
    - Simplification increases policy understanding
    - Sources enable students to verify/get official guidance
    """
    
    def __init__(self, vectorstore):
        """
        Initialize policy interpretation agent.
        
        Args:
            vectorstore: FAISS vector database containing policy documents
        """
        self.vectorstore = vectorstore
        
        # Initialize Language Model
        # GPT-2 chosen for local execution and acceptable quality
        # Alternative: Could use larger models (BERT, T5) for better quality but slower
        pipe = pipeline("text-generation", model="gpt2", max_length=512, truncation=True)
        self.llm = HuggingFacePipeline(pipeline=pipe)
        
        # Prompt template for policy interpretation
        # Three key components:
        # 1. Legal disclaimer (protect institution and users)
        # 2. Instructions for simplification (clarity, short sentences, examples)
        # 3. Output format (student-friendly explanation)
        self.prompt_template = PromptTemplate(
            input_variables=["policy_text"],
            template="""
DISCLAIMER: This is NOT legal advice. Please consult with your institution's student services for official guidance.

Simplify the following education policy into student-friendly language. Use simple words, short sentences, and practical examples. Focus on what students need to know and do.

Policy:
{policy_text}

Student-Friendly Explanation:
"""
        )
        
        # LLMChain: Combines prompt template + LLM for single-step execution
        # Alternative: Could build multi-step chain for more complex reasoning
        self.chain = LLMChain(llm=self.llm, prompt=self.prompt_template)

    def interpret_policy(self, query, k=3):
        """
        Retrieve and simplify education policies related to user query.
        
        Args:
            query (str): User question about policies
            k (int): Number of policy documents to retrieve (default: 3)
            
        Returns:
            dict: {
                "interpretation": str - Simplified policy explanation
                "sources": list - Retrieved policy documents with metadata
                "disclaimer": str - Legal disclaimer
            }
            
        Workflow:
        1. Retrieve top-k relevant policy documents using semantic search
        2. Combine documents and feed to LLM
        3. LLM generates simplified version
        4. Return with sources and legal disclaimer
        """
        
        # Safety check: Must have loaded documents first
        if self.vectorstore is None:
            return {
                "interpretation": "No policy documents available.",
                "sources": []
            }
        
        # Retrieve relevant policy documents
        # Uses cosine similarity in embedding space (semantic relevance)
        docs = self.vectorstore.similarity_search(query, k=k)
        
        # Handle no results case
        if not docs:
            return {
                "interpretation": "No relevant policies found for your query.",
                "sources": []
            }
        
        # Combine all retrieved documents
        # Separator allows LLM to distinguish between multiple policies
        policy_texts = "\n\n---\n\n".join([doc.page_content for doc in docs])
        
        # Generate simplified explanation using LLM
        # Chain automatically formats prompt with policy_texts variable
        interpretation = self.chain.run(policy_text=policy_texts)
        
        # Extract sources with metadata for student reference
        # Includes: policy excerpt, source file, page number, etc.
        sources = []
        for i, doc in enumerate(docs, 1):
            source_info = {
                "source_number": i,
                # Truncate to 200 chars to keep UI manageable
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                # Metadata: source file name, page number, etc.
                "metadata": doc.metadata if hasattr(doc, 'metadata') else {}
            }
            sources.append(source_info)
        
        return {
            "interpretation": interpretation,
            "sources": sources,
            "disclaimer": "DISCLAIMER: This is NOT legal advice. Please consult with your institution's student services for official guidance."
        }
