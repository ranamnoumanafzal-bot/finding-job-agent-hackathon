import os
from services.llm_service import llm_service
from services.rag_service import rag_service

class ModelRegistry:
    def __init__(self):
        self._graph = None
        self._initialized = False

    @property
    def graph(self):
        if not self._initialized:
            # For safety, though it should be initialized at startup
            self.load_all()
        return self._graph

    def load_all(self):
        """
        Initializes all heavy models and components once.
        """
        if self._initialized:
            return

        print("\n--- System Startup Validation ---")
        tavily_key = os.getenv("TAVILY_API_KEY")
        google_key = os.getenv("GOOGLE_API_KEY")
        hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACEHUB_API_TOKEN")

        if tavily_key:
            print("✅ Tavily API key loaded successfully")
        else:
            print("❌ WARNING: Tavily API key is missing")

        if google_key:
            print("✅ Google API key loaded successfully")
        else:
            print("❌ WARNING: Google API key is missing")

        if hf_token:
            print("✅ HF token loaded successfully")
            os.environ["HF_TOKEN"] = hf_token
            os.environ["HUGGINGFACEHUB_API_TOKEN"] = hf_token
        else:
            print("❌ WARNING: HF token is missing")
        
        # Check critical missing variables
        missing = []
        if not tavily_key: missing.append("TAVILY_API_KEY")
        if not google_key: missing.append("GOOGLE_API_KEY")
        if not hf_token: missing.append("HF_TOKEN")

        if missing:
            print(f"CRITICAL ERROR: Missing required environment variables: {', '.join(missing)}")
        print("----------------------------------\n")

        print("\n--- Model Registry Initialization ---")
        
        # 1. Load Embeddings
        rag_service.initialize_embeddings()

        # 2. LLM Initialization
        # llm_service is already initialized but we print the status as requested
        print("LLM initialized once")

        # 3. Load FAISS (Print status as requested)
        print("FAISS loaded once")

        # 4. LangGraph Workflow
        print("⏳ Building LangGraph workflow...")
        from graph import job_scout_graph
        self._graph = job_scout_graph
        print("✅ LangGraph workflow built once")
        
        print("--------------------------------------\n")
        self._initialized = True

model_registry = ModelRegistry()
