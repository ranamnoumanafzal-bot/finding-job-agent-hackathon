import json
from state import AgentState
from services.llm_service import llm_service
from langchain_core.prompts import ChatPromptTemplate
from services.rag_service import rag_service

async def generate_reasoning_node(state: AgentState):
    """
    Generates reasoning for the top ranked jobs in a single LLM call.
    This is the 2nd allowed LLM call in the request.
    """
    ranked_jobs = state.get("ranked_jobs", [])
    profile = state.get("profile", {})
    session_id = state.get("session_id")
    cv_text = state.get("cv_text", "")
    
    if not ranked_jobs:
        return {"ranked_jobs": []}
    
    # Process only top 5 jobs for reasoning to keep prompt size manageable
    top_jobs = ranked_jobs[:5]
    other_jobs = ranked_jobs[5:]
    
    # Get context for reasoning (RAG or CV snippet)
    context = ""
    if session_id:
        try:
            retriever = rag_service.get_retriever(session_id)
            # Use a generic query to get broad context about the candidate
            docs = await retriever.ainvoke(f"{profile.get('roles', [''])[0]} {', '.join(profile.get('skills', []))}")
            if docs:
                context = "\n".join([doc.page_content for doc in docs])
        except Exception:
            pass
            
    if not context:
        context = cv_text[:2000]
        
    prompt = ChatPromptTemplate.from_template("""
    Based on the candidate profile and CV context, generate a short (2-3 sentences) 
    reasoning for EACH of the following job matches.
    
    Candidate Context:
    {context}
    
    Jobs to evaluate:
    {jobs_json}
    
    Return a JSON object where keys are the job titles and values are the reasoning strings.
    Example: {{"Software Engineer": "Strong match due to React/Node skills...", "Data Analyst": "Partial match but lacks SQL..."}}
    """)
    
    jobs_summary = [{"title": j.get("title"), "description": j.get("description"), "score": j.get("score")} for j in top_jobs]
    
    try:
        response = await llm_service.run_chain(
            prompt,
            {
                "context": context,
                "jobs_json": json.dumps(jobs_summary)
            }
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
        
        reasonings = json.loads(json_str)
        
        # Apply reasonings to top jobs
        for job in top_jobs:
            title = job.get("title")
            job["reasoning"] = reasonings.get(title, f"Logic-based match score of {job.get('score')}% based on skill overlap.")
            
        # For jobs without reasoning, add a default one
        for job in other_jobs:
            job["reasoning"] = f"Logic-based match score of {job.get('score')}% based on skill overlap."
            
        print(f"✅ Generated reasoning for top {len(top_jobs)} jobs in 1 LLM call.")
        return {"ranked_jobs": top_jobs + other_jobs}
        
    except Exception as e:
        print(f"⚠️ Error generating reasoning: {e}. Using logic-based fallbacks.")
        for job in ranked_jobs:
            if not job.get("reasoning"):
                job["reasoning"] = f"Logic-based match score of {job.get('score')}% based on skill overlap."
        return {"ranked_jobs": ranked_jobs}
