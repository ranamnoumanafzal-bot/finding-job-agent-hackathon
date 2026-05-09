from typing import List, Dict, Any, TypedDict, Optional

class Job(TypedDict):
    title: str
    company: str
    link: str
    description: str
    source: str
    score: Optional[float] = 0.0
    matched_skills: Optional[List[str]] = []
    missing_skills: Optional[List[str]] = []
    reasoning: Optional[str] = ""

class Profile(TypedDict):
    skills: List[str]
    roles: List[str]
    experience_years: float
    education: List[str]
    location: str

class AgentState(TypedDict):
    session_id: str
    cv_path: str
    cv_text: str
    profile: Profile
    queries: List[str]
    jobs: List[Dict[str, Any]]
    evaluated_jobs: List[Dict[str, Any]]
    ranked_jobs: List[Dict[str, Any]]
    error: Optional[str]
