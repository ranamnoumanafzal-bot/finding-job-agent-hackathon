import re
from typing import List, Dict, Any

class ParserService:
    def __init__(self):
        # Common skills across tech and business
        self.skill_keywords = [
            "python", "javascript", "typescript", "react", "node", "aws", "docker", "kubernetes",
            "sql", "nosql", "mongodb", "postgresql", "java", "cpp", "c#", "ruby", "php", "go",
            "rust", "swift", "kotlin", "flutter", "react native", "next.js", "vue", "angular",
            "tailwind", "css", "html", "sass", "graphql", "rest api", "fastapi", "flask", "django",
            "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy", "machine learning", "ai",
            "nlp", "data science", "tableau", "powerbi", "project management", "agile", "scrum",
            "git", "ci/cd", "terraform", "ansible", "azure", "gcp", "linux", "devops", "qa", "testing"
        ]
        
        # Common job titles/roles
        self.role_keywords = [
            "software engineer", "full stack developer", "frontend developer", "backend developer",
            "data scientist", "data analyst", "product manager", "project manager", "devops engineer",
            "cloud architect", "ui/ux designer", "mobile developer", "qa engineer", "systems administrator",
            "security engineer", "machine learning engineer", "business analyst", "marketing manager",
            "sales representative", "customer success manager", "hr manager"
        ]

        # Education degree types
        self.degree_keywords = [
            "bachelor", "master", "phd", "associate", "diploma", "bs", "ms", "ba", "ma", "b.sc", "m.sc", "b.tech", "m.tech"
        ]

    def extract_skills(self, text: str) -> List[str]:
        """Extracts skills using keyword matching."""
        text = text.lower()
        found_skills = []
        for skill in self.skill_keywords:
            # Use word boundaries to avoid partial matches (e.g., 'go' in 'good')
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text):
                found_skills.append(skill.capitalize())
        return list(set(found_skills))

    def extract_roles(self, text: str) -> List[str]:
        """Extracts roles using keyword matching."""
        text = text.lower()
        found_roles = []
        for role in self.role_keywords:
            pattern = r'\b' + re.escape(role) + r'\b'
            if re.search(pattern, text):
                found_roles.append(role.title())
        return list(set(found_roles))

    def estimate_experience(self, text: str) -> float:
        """Estimates years of experience using regex."""
        # Patterns like "5 years", "10+ years", "3.5 yrs", "experience: 8 years"
        patterns = [
            r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience",
            r"(?:experience|work|total)\s*[:\-]?\s*(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)",
            r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s+(?:in|at)"
        ]
        
        all_matches = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            all_matches.extend([float(m) for m in matches])
            
        return max(all_matches) if all_matches else 0.0

    def parse_education(self, text: str) -> List[str]:
        """Parses education degrees."""
        text = text.lower()
        found_edu = []
        for degree in self.degree_keywords:
            pattern = r'\b' + re.escape(degree) + r'\b'
            if re.search(pattern, text):
                # Try to find the full line containing the degree for context
                match = re.search(r'^.*' + re.escape(degree) + r'.*$', text, re.MULTILINE)
                if match:
                    found_edu.append(match.group(0).strip().title())
                else:
                    found_edu.append(degree.upper())
        return list(set(found_edu))

    def extract_location(self, text: str) -> str:
        """Extracts location (very basic implementation)."""
        # Usually location is near 'Address' or at the top
        # We'll just look for common patterns
        match = re.search(r"Location:\s*(.*)|Address:\s*(.*)", text, re.IGNORECASE)
        if match:
            return (match.group(1) or match.group(2)).strip()
        
        # Look for "City, Country" patterns
        # This is hard without a database, but we can try common ones or just say "Detected from text"
        return "Not specified"

    def parse_cv(self, text: str) -> Dict[str, Any]:
        """Full CV parsing logic."""
        if not text:
            return {
                "skills": [],
                "roles": [],
                "experience_years": 0.0,
                "education": [],
                "location": "Unknown"
            }
            
        return {
            "skills": self.extract_skills(text),
            "roles": self.extract_roles(text),
            "experience_years": self.estimate_experience(text),
            "education": self.parse_education(text),
            "location": self.extract_location(text)
        }

parser_service = ParserService()
