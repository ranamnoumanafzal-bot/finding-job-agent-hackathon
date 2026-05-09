import os
import shutil
from dotenv import load_dotenv

# Load environment variables before importing other modules
load_dotenv()

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from enum import Enum

class WorkMode(str, Enum):
    remote = "remote"
    on_site = "on-site"
    hybrid = "hybrid"


from services.model_registry import model_registry

app = FastAPI(title="JobScout AI Backend")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """
    Initialize all heavy models and components once at server start.
    """
    model_registry.load_all()

@app.get("/")
async def root():
    return {
        "status": "JobScout AI running"
    }

from services.session_service import session_service
from services.rag_service import rag_service
from nodes.extract_profile import extract_profile_node

from services.llm_service import llm_service

# Pydantic models
class AnalyzeRequest(BaseModel):
    session_id: str

class FavoriteRequest(BaseModel):
    session_id: str
    job: Dict[str, Any]

class ChatJobRequest(BaseModel):
    session_id: str
    job_id: str
    message: str

class ChatGlobalRequest(BaseModel):
    session_id: str
    message: str

# Directories
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs("vectorstore", exist_ok=True)

@app.post("/upload-cv")
async def upload_cv(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Create session
    session_id = session_service.create_session()
    
    # Save file
    file_path = os.path.join(UPLOAD_DIR, f"{session_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 1. Process CV (RAG)
        cv_text, vectorstore_path = rag_service.process_cv(file_path, session_id)
        
        # 2. Extract Profile
        # We can call the node directly by creating a partial state
        temp_state = {
            "session_id": session_id,
            "cv_path": file_path,
            "cv_text": cv_text,
            "profile": {},
            "error": None
        }
        profile_result = await extract_profile_node(temp_state)
        profile = profile_result.get("profile")
        
        if not profile:
            raise Exception("Failed to extract candidate profile")
            
        # 3. Store in session
        session_service.update_session(session_id, {
            "vectorstore_path": vectorstore_path,
            "profile": profile,
            "cv_text": cv_text,
            "cv_path": file_path
        })
        
        return {
            "session_id": session_id,
            "message": "CV uploaded and processed successfully"
        }
        
    except Exception as e:
        # Cleanup session on failure? Maybe not necessary for hackathon
        return JSONResponse(
            status_code=500,
            content={"error": f"Processing failed: {str(e)}"}
        )

@app.post("/analyze-cv")
async def analyze_cv(request: AnalyzeRequest):
    session_id = request.session_id
    session_data = session_service.get_session(session_id)
    
    # 5. Fix Session Loading - Ensure session and required data exist
    if not session_data:
        return JSONResponse(
            status_code=404, 
            content={"error": "Session not found. Please upload your CV again."}
        )
    
    if not session_data.get("profile") or not session_data.get("cv_text"):
        return JSONResponse(
            status_code=400, 
            content={"error": "Invalid session or missing CV data. Please re-upload your CV."}
        )
    
    try:
        # Initial state for LangGraph
        initial_state = {
            "session_id": session_id,
            "cv_path": session_data.get("cv_path"),
            "cv_text": session_data["cv_text"],
            "profile": session_data["profile"],
            "queries": [],
            "jobs": [],
            "evaluated_jobs": [],
            "ranked_jobs": [],
            "error": None
        }
        
        # Run LangGraph workflow (starting from generate_queries)
        final_state = await model_registry.graph.ainvoke(initial_state)
        
        if final_state.get("error"):
            return JSONResponse(
                status_code=500,
                content={"error": final_state["error"]}
            )
            
        # Update session with recent jobs for context
        ranked_jobs = final_state.get("ranked_jobs", [])
        session_service.update_session(session_id, {"recent_jobs": ranked_jobs})
            
        return {
            "profile": final_state["profile"],
            "jobs": ranked_jobs
        }
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

# --- Jobs Endpoints ---

@app.get("/jobs")
async def get_jobs(
    session_id: str,
    country: Optional[str] = None,
    role: Optional[str] = None,
    work_mode: Optional[WorkMode] = None
):
    session = session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    jobs = session.get("recent_jobs", [])
    
    # Filter logic
    filtered_jobs = jobs
    
    if country:
        filtered_jobs = [j for j in filtered_jobs if country.lower() in j.get("location", "").lower()]
    
    if role:
        filtered_jobs = [j for j in filtered_jobs if role.lower() in j.get("title", "").lower()]
        
    if work_mode:
        wm_val = work_mode.value.lower()
        filtered_jobs = [j for j in filtered_jobs if wm_val in j.get("location", "").lower() or wm_val in j.get("description", "").lower()]
        
    return {"jobs": filtered_jobs}

# --- Favorites Endpoints ---

@app.post("/favorite-job")
async def add_favorite(request: FavoriteRequest):
    session_id = request.session_id
    job = request.job
    
    try:
        session_service.add_favorite(session_id, job)
        return {"message": "Job added to favorites"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/favorites")
async def get_favorites(session_id: str):
    session = session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"favorites": session.get("favorites", [])}

@app.delete("/favorite-job")
async def remove_favorite(session_id: str, job_id: str):
    try:
        session_service.remove_favorite(session_id, job_id)
        return {"message": "Job removed from favorites"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- Chat Endpoints ---

@app.post("/chat/job")
async def chat_job(request: ChatJobRequest):
    session = session_service.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    # Find job in recent_jobs or favorites
    all_jobs = session.get("recent_jobs", []) + session.get("favorites", [])
    job = next((j for j in all_jobs if str(j.get("id")) == str(request.job_id) or j.get("link") == request.job_id), None)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found in current session context")
        
    try:
        response = await llm_service.chat_job(session.get("profile", {}), job, request.message)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat/global")
async def chat_global(request: ChatGlobalRequest):
    session = session_service.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    try:
        response = await llm_service.chat_global(
            session.get("profile", {}), 
            session.get("recent_jobs", []), 
            session.get("favorites", []), 
            request.message
        )
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)

