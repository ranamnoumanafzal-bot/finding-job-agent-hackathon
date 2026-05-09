from langgraph.graph import StateGraph, START, END
from state import AgentState
from nodes.parse_cv import parse_cv_node
from nodes.extract_profile import extract_profile_node
from nodes.generate_queries import generate_queries_node
from nodes.search_jobs import search_jobs_node
from nodes.evaluate_jobs import evaluate_jobs_node
from nodes.rank_jobs import rank_jobs_node
from nodes.generate_reasoning import generate_reasoning_node

def create_job_scout_graph():
    # Initialize the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("parse_cv", parse_cv_node)
    workflow.add_node("extract_profile", extract_profile_node)
    workflow.add_node("generate_queries", generate_queries_node)
    workflow.add_node("search_jobs", search_jobs_node)
    workflow.add_node("evaluate_jobs", evaluate_jobs_node)
    workflow.add_node("rank_jobs", rank_jobs_node)
    workflow.add_node("generate_reasoning", generate_reasoning_node)

    # Set edges
    # The entry point is generate_queries as per current main.py usage
    # but we'll define the full sequence for robustness
    workflow.add_edge(START, "generate_queries")
    workflow.add_edge("generate_queries", "search_jobs")
    workflow.add_edge("search_jobs", "evaluate_jobs")
    workflow.add_edge("evaluate_jobs", "rank_jobs")
    workflow.add_edge("rank_jobs", "generate_reasoning")
    workflow.add_edge("generate_reasoning", END)

    # Compile the graph
    return workflow.compile()

job_scout_graph = create_job_scout_graph()
