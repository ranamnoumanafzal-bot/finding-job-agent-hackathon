import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

class RAGService:
    def __init__(self):
        self.base_vector_db_path = "vectorstore"
        self._vectorstore_cache = {}
        self._embeddings = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=100
        )

    def initialize_embeddings(self):
        """
        Explicitly initializes the embedding model.
        """
        if self._embeddings is None:
            from langchain_huggingface import HuggingFaceEmbeddings
            self._embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
            print("Embeddings loaded once")

    @property
    def embeddings(self):
        if self._embeddings is None:
            # Fallback for safety, but should be called via initialize_embeddings during startup
            self.initialize_embeddings()
        return self._embeddings

    def process_cv(self, file_path: str, session_id: str):
        """
        Loads a PDF, splits it into chunks, creates embeddings, and stores them in FAISS.
        """
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        
        # Extract full text for profile analysis
        full_text = "\n".join([doc.page_content for doc in documents])
        
        # Split documents for RAG
        chunks = self.text_splitter.split_documents(documents)
        
        # Create and save FAISS index per session
        vector_db = FAISS.from_documents(chunks, self.embeddings)
        session_path = os.path.join(self.base_vector_db_path, session_id)
        os.makedirs(session_path, exist_ok=True)
        vector_db.save_local(session_path)
        
        # Cache the vectorstore
        self._vectorstore_cache[session_id] = vector_db
        
        return full_text, session_path

    def get_retriever(self, session_id: str):
        """
        Loads the FAISS index for a session and returns a retriever.
        """
        # Check cache first
        if session_id in self._vectorstore_cache:
            return self._vectorstore_cache[session_id].as_retriever()

        session_path = os.path.join(self.base_vector_db_path, session_id)
        if os.path.exists(session_path):
            try:
                vector_db = FAISS.load_local(
                    session_path, 
                    self.embeddings, 
                    allow_dangerous_deserialization=True
                )
                # Cache for future use
                self._vectorstore_cache[session_id] = vector_db
                return vector_db.as_retriever()
            except Exception as e:
                print(f"⚠️ Error loading FAISS for session {session_id}: {e}")
        return None

rag_service = RAGService()
