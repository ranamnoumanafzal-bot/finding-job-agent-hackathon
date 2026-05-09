# JobScout AI - Backend

JobScout AI is an autonomous job-hunting assistant that leverages LangGraph, RAG (Retrieval-Augmented Generation), and LLMs to help candidates find the best-matching job opportunities. This repository contains the backend API built with FastAPI.

## 🚀 Features

- **Automated CV Parsing**: Extracts structured profiles from PDF resumes using LLMs.
- **Intelligent RAG Pipeline**: Indexes CV content using FAISS and HuggingFace embeddings for precise retrieval.
- **Autonomous Job Search**: Uses Tavily Search to find real-time job listings based on the candidate's profile.
- **Smart Ranking & Scoring**: Deterministic and LLM-based logic to score and rank jobs based on skill alignment.
- **Session-Based Architecture**: Maintains state across the analysis lifecycle to prevent redundant processing.
- **Scalable Design**: Built with a modular service-oriented architecture.

## 🛠️ Tech Stack

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Orchestration**: [LangGraph](https://www.langchain.com/langgraph)
- **LLM**: Google Gemini 2.0 Flash
- **Search**: Tavily Search API
- **Embeddings**: HuggingFace (`sentence-transformers/all-MiniLM-L6-v2`)
- **Vector Store**: FAISS
- **Database**: In-memory Session Management

## 📦 Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/jobscout-ai-backend.git
   cd jobscout-ai-backend
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/scripts/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the root directory (use `.env.example` as a template):
   ```bash
   cp .env.example .env
   ```
   Add your API keys for Google Gemini, Tavily, and HuggingFace.

## 🚦 Running the App

Start the development server:
```bash
python main.py
```
The API will be available at `http://localhost:8000`.

## 🛣️ API Endpoints

- **`GET /`**: Health check.
- **`POST /upload-cv`**: Upload a PDF resume and initialize a session.
- **`POST /analyze-cv`**: Run the autonomous job search and matching workflow for a given `session_id`.

## 🏗️ Project Structure

```text
├── main.py              # FastAPI entry point
├── graph.py             # LangGraph workflow definition
├── state.py             # Shared state schema
├── services/            # Core business logic
│   ├── llm_service.py   # LLM initialization & fallback
│   ├── rag_service.py   # PDF processing & vector store
│   ├── model_registry.py# Singleton registry for models
│   └── session_service.py# Session management
├── nodes/               # LangGraph worker nodes
│   ├── extract_profile.py
│   ├── generate_queries.py
│   └── ...
├── uploads/             # Temporary PDF storage (ignored)
└── vectorstore/         # FAISS index storage (ignored)
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
