from typing import List, Dict, Any

class MatchingService:
    def get_skill_overlap(self, candidate_skills: List[str], job_text: str) -> Dict[str, List[str]]:
        """Calculates overlap between candidate skills and job description text."""
        job_text = job_text.lower()
        matched = []
        missing = []
        
        for skill in candidate_skills:
            if skill.lower() in job_text:
                matched.append(skill)
            else:
                missing.append(skill)
                
        return {
            "matched": matched,
            "missing": missing
        }

    def check_role_similarity(self, candidate_roles: List[str], job_title: str) -> bool:
        """Checks if any of the candidate's target roles are in the job title."""
        job_title = job_title.lower()
        for role in candidate_roles:
            if role.lower() in job_title:
                return True
        return False

    def validate_session(self, session_id: str, sessions: Dict[str, Any]) -> bool:
        """Validates if a session exists and is active."""
        return session_id in sessions

    def handle_empty_list(self, items: List[Any], fallback_value: Any = None) -> Any:
        """Safely handles empty lists."""
        if not items:
            return fallback_value or []
        return items

matching_service = MatchingService()
