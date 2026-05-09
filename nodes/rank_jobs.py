from state import AgentState

def rank_jobs_node(state: AgentState):
    """
    Ranks evaluated jobs by score in descending order.
    """
    evaluated_jobs = state.get("evaluated_jobs", [])
    
    # Sort by score descending
    ranked_jobs = sorted(evaluated_jobs, key=lambda x: x.get("score", 0), reverse=True)
    
    print(f"✅ Ranked {len(ranked_jobs)} jobs. Workflow complete.")
    return {"ranked_jobs": ranked_jobs}
