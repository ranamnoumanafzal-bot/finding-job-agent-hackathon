from state import AgentState
from services.parser_service import parser_service

async def extract_profile_node(state: AgentState):
    """
    Extracts candidate profile using pure Python logic (no LLM).
    """
    cv_text = state.get("cv_text", "")
    
    if not cv_text:
        print("⚠️ No CV text found. Returning empty profile.")
        return {"profile": {
            "skills": [],
            "roles": [],
            "experience_years": 0.0,
            "education": [],
            "location": "Unknown"
        }}

    try:
        # Pure logic extraction
        profile = parser_service.parse_cv(cv_text)
        
        print(f"✅ Logic-based extraction: {len(profile.get('skills', []))} skills, {len(profile.get('roles', []))} roles")
        return {"profile": profile}
    except Exception as e:
        print(f"⚠️ Error in logic-based extraction: {e}. Using fallback.")
        # Fallback profile
        return {"profile": {
            "skills": [],
            "roles": [],
            "experience_years": 0.0,
            "education": [],
            "location": "Unknown"
        }}
