from state import AgentState
from services.rag_service import rag_service

def parse_cv_node(state: AgentState):
    """
    Parses the CV PDF and extracts text.
    """
    cv_path = state.get("cv_path")
    if not cv_path:
        return {"error": "No CV path provided"}
    
    session_id = state.get("session_id", "default_session")
    try:
        cv_text, _ = rag_service.process_cv(cv_path, session_id)
        return {"cv_text": cv_text}
    except Exception as e:
        return {"error": f"Failed to parse CV: {str(e)}"}
