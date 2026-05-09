from typing import List, Dict, Any

class ScoringService:
    def calculate_score(self, 
                        candidate_profile: Dict[str, Any], 
                        job_details: Dict[str, Any]) -> float:
        """
        Calculates match score using deterministic formula:
        score = (skill_match_ratio * 50) + (role_match * 25) + (experience_match * 15) + (location_match * 10)
        """
        
        # 1. Skill Match (50%)
        candidate_skills = [s.lower() for s in candidate_profile.get("skills", [])]
        job_snippet = job_details.get("snippet", "").lower()
        job_title = job_details.get("title", "").lower()
        
        if not candidate_skills:
            skill_ratio = 0
        else:
            matched_skills = [s for s in candidate_skills if s in job_snippet or s in job_title]
            skill_ratio = len(matched_skills) / len(candidate_skills)
        
        skill_score = skill_ratio * 50
        
        # 2. Role Match (25%)
        candidate_roles = [r.lower() for r in candidate_profile.get("roles", [])]
        role_match = 0
        if candidate_roles:
            if any(role in job_title for role in candidate_roles):
                role_match = 25
            elif any(role in job_snippet for role in candidate_roles):
                role_match = 15 # Partial match if role in snippet but not title
        
        # 3. Experience Match (15%)
        candidate_exp = candidate_profile.get("experience_years", 0)
        # Try to extract required years from job snippet
        import re
        req_exp_match = re.search(r"(\d+)\+?\s*(?:years?|yrs?)", job_snippet)
        required_exp = float(req_exp_match.group(1)) if req_exp_match else 0
        
        experience_match = 0
        if candidate_exp >= required_exp:
            experience_match = 15
        elif candidate_exp >= (required_exp * 0.7):
            experience_match = 10
        elif candidate_exp > 0:
            experience_match = 5
            
        # 4. Location Match (10%)
        candidate_loc = candidate_profile.get("location", "remote").lower()
        job_loc = job_details.get("location", "remote").lower() # Tavily might not always give location directly
        
        location_match = 0
        if "remote" in candidate_loc or "remote" in job_loc:
            location_match = 10
        elif candidate_loc != "unknown" and candidate_loc in job_snippet:
            location_match = 10
        elif candidate_loc != "unknown" and candidate_loc in job_title:
            location_match = 10
        else:
            # Default to some match if not strictly mismatched
            location_match = 5
            
        final_score = skill_score + role_match + experience_match + location_match
        return round(min(final_score, 100), 1)

scoring_service = ScoringService()
