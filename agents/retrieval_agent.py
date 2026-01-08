from langchain.vectorstores import FAISS

class InformationRetrievalAgent:
    """
    Semantic Document Retrieval Agent using FAISS vector database.
    
    Purpose: Find the most relevant document chunks to answer user queries.
    
    How it works:
    1. User query is embedded to 384-dimensional vector (same as training docs)
    2. FAISS performs fast approximate nearest neighbor search
    3. Returns top-k most similar document chunks (by cosine similarity)
    4. These chunks become context for LLM response generation
    
    Key Concept: Semantic Similarity
    - Similarity computed in embedding space, not keyword matching
    - "university fees" matches "tuition costs" (same meaning, different words)
    - Captures document intent and meaning, not just keywords
    """
    
    def __init__(self, vectorstore):
        """
        Initialize retrieval agent with pre-built FAISS index.
        
        Args:
            vectorstore: FAISS vectorstore containing all document embeddings
        """
        self.vectorstore = vectorstore

    def retrieve(self, query, k=5):
        """
        Retrieve top-k most relevant document chunks for a query.
        
        Args:
            query (str): User question or search query
            k (int): Number of top results to return (default: 5)
            
        Returns:
            list: List of document chunk texts, ranked by relevance
                  Empty list if no vectorstore available
                  
        Process:
        1. Embed query using same sentence-transformer model (384-dim vector)
        2. Find k nearest neighbors in FAISS index using cosine similarity
        3. Extract and return the text content of matching documents
        
        Example:
            query: "What are scholarship requirements?"
            Returns: [
                "Scholarships are available for students with GPA > 3.5...",
                "Financial aid covers tuition and some living expenses...",
                "Complete the FAFSA form to apply for aid..."
            ]
        """
        # Safety check: Vectorstore must be initialized with documents
        if self.vectorstore is None:
            return ["No vectorstore available. Please load documents first."]

        # Similarity search in FAISS
        # Returns: List of LangChain Document objects (contain page_content + metadata)
        docs = self.vectorstore.similarity_search(query, k=k)

        # Extract text content from document objects
        # LangChain Document has: page_content (text), metadata (source file, page num, etc.)
        return [doc.page_content for doc in docs]