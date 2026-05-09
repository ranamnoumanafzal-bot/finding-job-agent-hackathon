---
title: JobScout AI Backend
emoji: 🤖
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
---

# JobScout AI - Backend

JobScout AI is an autonomous job-hunting assistant that leverages LangGraph, RAG (Retrieval-Augmented Generation), and LLMs to help candidates find the best-matching job opportunities. This backend is fully deployable on Hugging Face Spaces using Docker.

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
- **Deployment**: Docker / Hugging Face Spaces

## 📦 Local Setup

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd backend
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file:
   ```env
   GOOGLE_API_KEY=your_key
   TAVILY_API_KEY=your_key
   HF_TOKEN=your_key
   ```

5. **Run the app**:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

## 🐳 Docker Run

1. **Build the image**:
   ```bash
   docker build -t jobscout-backend .
   ```

2. **Run the container**:
   ```bash
   docker run -p 7860:7860 --env-file .env jobscout-backend
   ```

## 🤗 Hugging Face Spaces Deployment

1. **Create a new Docker Space** on Hugging Face.
2. **Push your code** to the Space repository:
   ```bash
   git remote add hf https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
   git push hf main
   ```
3. **Configure Secrets** in the Space settings:
   - `GOOGLE_API_KEY`
   - `TAVILY_API_KEY`
   - `HF_TOKEN`

## 🛣️ API Endpoints

- **`GET /`**: Health check.
- **`POST /upload-cv`**: Upload a PDF resume and initialize a session.
- **`POST /analyze-cv`**: Run the autonomous job search and matching workflow.
- **`GET /jobs`**: Get filtered jobs for a session.
- **`POST /favorite-job`**: Add job to favorites.
- **`GET /favorites`**: List favorite jobs.
- **`POST /chat/global`**: Chat with the assistant about job search.
- **`POST /chat/job`**: Chat with the assistant about a specific job.

## 🏗️ Project Structure

```text
├── main.py              # FastAPI entry point
├── Dockerfile           # Deployment configuration
├── requirements.txt     # Python dependencies
├── services/            # Business logic (LLM, RAG, Sessions)
├── nodes/               # LangGraph workflow nodes
├── state.py             # LangGraph state definition
└── graph.py             # LangGraph orchestration
```

## 📄 License

This project is licensed under the MIT License.
