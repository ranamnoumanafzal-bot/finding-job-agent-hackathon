from typing import List, Dict, Any
import re

class ScoringService:
    def calculate_score(self, 
                        candidate_profile: Dict[str, Any], 
                        job_details: Dict[str, Any]) -> float:
        """
        Calculates match score using deterministic formula:
        score = (skill_match * 50) + (role_match * 25) + (experience_match * 15) + (location_match * 10)
        """
        
        # 1. Skill Match (50%)
        candidate_skills = [s.lower().strip() for s in candidate_profile.get("skills", []) if s]
        job_description = job_details.get("description", "").lower() + " " + job_details.get("title", "").lower()
        
        skill_match_score = 0
        if candidate_skills:
            matched_skills = [s for s in candidate_skills if s in job_description]
            skill_ratio = len(matched_skills) / len(candidate_skills)
            skill_match_score = skill_ratio * 50
        
        # 2. Role Match (25%)
        candidate_roles = [r.lower().strip() for r in candidate_profile.get("roles", []) if r]
        job_title = job_details.get("title", "").lower()
        
        role_match_score = 0
        if candidate_roles:
            if any(role in job_title for role in candidate_roles):
                role_match_score = 25
            elif any(role in job_description for role in candidate_roles):
                role_match_score = 15 # Partial match if role in description but not title
        
        # 3. Experience Match (15%)
        candidate_exp = candidate_profile.get("experience_years", 0)
        # Try to extract required years from job description
        req_exp_match = re.search(r"(\d+)\+?\s*(?:years?|yrs?)", job_description)
        required_exp = float(req_exp_match.group(1)) if req_exp_match else 0
        
        experience_match_score = 0
        if required_exp == 0:
            experience_match_score = 15 # No experience required or mentioned
        elif candidate_exp >= required_exp:
            experience_match_score = 15
        elif candidate_exp >= (required_exp * 0.7):
            experience_match_score = 10
        elif candidate_exp > 0:
            experience_match_score = 5
            
        # 4. Location Match (10%)
        candidate_loc = str(candidate_profile.get("location", "remote")).lower()
        job_loc = str(job_details.get("location", "")).lower()
        
        location_match_score = 0
        # If either is remote, full match for location (assuming remote-first job search)
        if "remote" in candidate_loc or "remote" in job_loc or "remote" in job_description:
            location_match_score = 10
        elif candidate_loc != "unknown" and candidate_loc != "" and (candidate_loc in job_description or candidate_loc in job_loc):
            location_match_score = 10
        else:
            # Default to 0 if definitely no match, or 5 if ambiguous
            location_match_score = 0
            
        final_score = skill_match_score + role_match_score + experience_match_score + location_match_score
        return round(min(final_score, 100), 1)

scoring_service = ScoringService()

