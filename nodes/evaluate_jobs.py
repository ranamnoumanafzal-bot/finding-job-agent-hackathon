import os
from state import AgentState
from services.llm_service import llm_service
from langchain_core.prompts import ChatPromptTemplate
from services.rag_service import rag_service
from services.scoring_service import scoring_service
from services.matching_service import matching_service

async def evaluate_jobs_node(state: AgentState):
    """
    Evaluates job matches using deterministic scoring and LLM reasoning.
    Max 1 LLM call per job for reasoning generation.
    """
    profile = state.get("profile", {})
    jobs = state.get("jobs", [])
    session_id = state.get("session_id")
    cv_text = state.get("cv_text", "")
    
    if not jobs:
        print("⚠️ No jobs to evaluate.")
        return {"evaluated_jobs": []}
        
    # 3. Fix RAG Retriever Usage
    retriever = None
    if session_id:
        retriever = rag_service.get_retriever(session_id)
    
    evaluated_jobs = []
    
    print(f"🧐 Evaluating {len(jobs)} jobs using logic-driven core...")
    
    for job in jobs:
        # 1. Logic-based Skill & Role Matching
        overlap = matching_service.get_skill_overlap(profile.get("skills", []), f"{job.get('title', '')} {job.get('snippet', '')}")
        
        # 2. Deterministic Scoring
        score = scoring_service.calculate_score(profile, job)
        
        evaluated_jobs.append({
            **job,
            "score": score,
            "matched_skills": overlap["matched"],
            "missing_skills": overlap["missing"][:5],
            "reasoning": "" # Will be populated in reasoning node
        })
        
    print(f"✅ Logic-based evaluation complete for {len(evaluated_jobs)} jobs")
    return {"evaluated_jobs": evaluated_jobs}
