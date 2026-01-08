from langchain.document_loaders import DirectoryLoader, TextLoader
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS
from langchain.llms import HuggingFacePipeline
from langchain.chains import RetrievalQA
from transformers import pipeline

class RAGSystem:
    """
    Retrieval-Augmented Generation (RAG) system for context-grounded responses.
    
    RAG workflow:
    1. Document Loading → Load PDFs/TXTs from data/ folder
    2. Text Chunking → Split into 1000-char chunks with 200-char overlap
    3. Embedding → Convert chunks to 384-dim vectors (sentence-transformers)
    4. Indexing → Store vectors in FAISS for fast similarity search
    5. Retrieval → Find top-3 most similar docs for user query
    6. Generation → Pass retrieved docs + query to LLM for answering
    """
    
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.vectorstore = None
        self.qa_chain = None
        self._setup()

    def _setup(self):
        """
        Initialize RAG pipeline:
        STEP 1: Load documents (TXT + PDF)
        STEP 2: Chunk documents for manageable context windows
        STEP 3: Generate semantic embeddings
        STEP 4: Build FAISS vector index
        STEP 5: Initialize LLM
        STEP 6: Create retrieval-augmented QA chain
        """
        
        # STEP 1: Load documents from directory
        # DirectoryLoader with glob patterns allows flexible file discovery
        # TXT files - plain text documents (policies, guidelines, etc.)
        txt_loader = DirectoryLoader(self.data_dir, glob="*.txt", loader_cls=TextLoader)
        txt_docs = txt_loader.load()

        # PDF files - scanned documents, papers, official policies
        pdf_loader = DirectoryLoader(self.data_dir, glob="*.pdf", loader_cls=PyPDFLoader)
        pdf_docs = pdf_loader.load()

        # Combine all loaded documents
        documents = txt_docs + pdf_docs

        if not documents:
            print("No documents found in the data directory.")
            return

        # STEP 2: Split text into chunks
        # Chunking strategy balances context window size vs. retrieval precision
        # chunk_size=1000: ~200-250 words per chunk (fits in BERT context)
        # chunk_overlap=200: Overlapping chunks maintain semantic continuity
        text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        docs = text_splitter.split_documents(documents)

        # STEP 3: Generate embeddings
        # sentence-transformers/all-MiniLM-L6-v2:
        # - 384-dimensional vectors
        # - Optimized for semantic similarity (not just keyword matching)
        # - ~50MB model, fast inference (<1ms per chunk)
        # - Pre-trained on 215M sentence pairs (high quality)
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

        # STEP 4: Build vector index
        # FAISS (Facebook AI Similarity Search):
        # - Fast approximate nearest neighbor search
        # - Flat index = exhaustive search (highest precision)
        # - Supports millions of vectors on consumer hardware
        # - Distance metric: cosine similarity (0-1 scale)
        self.vectorstore = FAISS.from_documents(docs, embeddings)

        # STEP 5: Initialize language model
        # GPT-2 chosen for:
        # - Local execution (no data sent to external APIs)
        # - Fast inference on CPU
        # - Sufficient quality for educational content
        # - Lightweight model size (~500MB)
        pipe = pipeline("text-generation", model="gpt2", max_length=512, truncation=True)
        llm = HuggingFacePipeline(pipeline=pipe)

        # STEP 6: Create QA chain
        # RetrievalQA combines retriever + LLM
        # Chain type "stuff" concatenates retrieved docs directly into context
        # Alternative: "map_reduce" for very long contexts (not needed here)
        self.qa_chain = RetrievalQA.from_chain_type(llm=llm, chain_type="stuff", retriever=self.vectorstore.as_retriever())

    def query(self, question):
        """Execute RAG query and return grounded response."""
        if self.qa_chain is None:
            return "No documents loaded. Please add documents to the data directory."
        return self.qa_chain.run(question)