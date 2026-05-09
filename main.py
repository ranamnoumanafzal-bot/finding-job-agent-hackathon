import os
import shutil
from dotenv import load_dotenv

# Load environment variables before importing other modules
load_dotenv()

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any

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

# Pydantic models
class AnalyzeRequest(BaseModel):
    session_id: str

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
    
    if not session_data.get("vectorstore_path"):
        # We can continue but log it
        print(f"⚠️ Warning: Session {session_id} is missing vectorstore_path")
    
    try:
        # Initial state for LangGraph
        initial_state = {
            "session_id": session_id,
            "cv_path": session_data["cv_path"],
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
            
        return {
            "profile": final_state["profile"],
            "jobs": final_state["ranked_jobs"]
        }
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
