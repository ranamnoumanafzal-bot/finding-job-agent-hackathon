from state import AgentState
from services.tavily_service import tavily_service

def search_jobs_node(state: AgentState):
    """
    Searches for jobs using Tavily based on generated queries.
    """
    queries = state.get("queries", [])
    all_jobs = []
    
    if not queries:
        print("⚠️ No queries found in state. Skipping search.")
        return {"jobs": []}
    
    # To save credits/time, we can limit queries or run in parallel
    # For MVP, we'll run sequentially and deduplicate
    seen_links = set()
    
    for query in queries:
        try:
            jobs = tavily_service.search_jobs(query)
            if not jobs:
                continue
                
            for job in jobs:
                # Defensive programming: ensure job has link
                link = job.get("link")
                if link and link not in seen_links:
                    all_jobs.append(job)
                    seen_links.add(link)
        except Exception as e:
            print(f"⚠️ Error searching for query '{query}': {e}")
            continue
    
    # 4. Fix Tavily Search Node - Ensure it returns empty list if no jobs found
    print(f"✅ Found {len(all_jobs)} unique jobs across all queries")
    return {"jobs": all_jobs}
