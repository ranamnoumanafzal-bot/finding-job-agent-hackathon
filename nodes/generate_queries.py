import os
import json
from state import AgentState
from services.llm_service import llm_service
from langchain_core.prompts import ChatPromptTemplate

async def generate_queries_node(state: AgentState):
    """
    Generates 5 optimized job search queries based on the candidate's profile.
    """
    profile = state.get("profile", {})
    
    prompt = ChatPromptTemplate.from_template("""
    Based on the candidate profile below, generate 5 optimized job search queries.
    Focus on job titles, key skills, and location/remote preferences.
    
    Profile:
    {profile}
    
    Return ONLY a JSON array of 5 strings.
    Example: ["Python backend developer remote", "FastAPI engineer Pakistan", "AI engineer LangChain remote"]
    """)
    
    try:
        response = await llm_service.run_chain(
            prompt, 
            {"profile": json.dumps(profile)}
        )
        
        json_str = response.content
        if "```json" in json_str:
            parts = json_str.split("```json")
            if len(parts) > 1:
                json_str = parts[1].split("```")[0].strip()
        elif "```" in json_str:
            parts = json_str.split("```")
            if len(parts) > 1:
                json_str = parts[1].split("```")[0].strip()
            
        queries = json.loads(json_str)
        
        # 2. Fix Query Generation Node - Ensure it NEVER returns empty list
        if not queries or not isinstance(queries, list):
            print("⚠️ LLM returned empty or invalid queries. Using fallback.")
            raise ValueError("Empty queries from LLM")
            
        print(f"✅ Generated {len(queries[:5])} job search queries")
        return {"queries": queries[:5]}
        
    except Exception as e:
        print(f"⚠️ Error generating queries: {e}. Using deterministic fallback.")
        # 2. Fix Query Generation Node - Fallback based on profile
        roles = profile.get("roles", [])
        # Defensive programming: safe indexing
        role = roles[0] if roles else "Software Engineer"
        location = profile.get("location", "Remote")
        
        fallback_queries = [
            f"{role} jobs {location}",
            f"{role} remote roles",
            "software engineer backend jobs",
            f"{role} developer"
        ]
        print(f"✅ Generated {len(fallback_queries)} fallback queries")
        return {"queries": fallback_queries}
