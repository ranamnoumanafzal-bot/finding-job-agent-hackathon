import os
import re
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

class TavilyService:
    def __init__(self):
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError("TAVILY_API_KEY not found in environment variables")
        self.client = TavilyClient(api_key=api_key)

    def search_jobs(self, query: str):
        """
        Search for jobs using Tavily API and return structured job objects.
        """
        try:
            # Enhanced query for better job results
            enhanced_query = f"{query} jobs hiring 2024 site:linkedin.com/jobs/view OR site:indeed.com/viewjob OR site:lever.co OR site:greenhouse.io"
            
            search_result = self.client.search(
                query=enhanced_query,
                search_depth="advanced",
                max_results=10 # Increased to allow for better filtering
            )
            
            jobs = []
            seen_titles = set()
            
            for result in search_result.get("results", []):
                title = result.get("title", "")
                content = result.get("content", "")
                url = result.get("url", "")
                
                # 1. Clean Title
                clean_title = self._clean_job_title(title)
                
                # 2. Skip if title is too short or looks like a generic landing page
                if len(clean_title) < 5 or "jobs" in clean_title.lower() and len(clean_title) < 10:
                    continue
                
                # 3. Deduplicate by title
                if clean_title.lower() in seen_titles:
                    continue
                seen_titles.add(clean_title.lower())
                
                # 4. Extract Company
                company = self._extract_company(title, content, url)
                
                jobs.append({
                    "id": str(hash(url)), # Simple stable ID
                    "title": clean_title,
                    "company": company,
                    "link": url,
                    "description": content,
                    "source": self._get_source(url),
                    "location": self._extract_location(content)
                })
                
            return jobs[:5] # Return top 5 clean results
        except Exception as e:
            print(f"Error searching jobs with Tavily: {e}")
            return []

    def _clean_job_title(self, title):
        # Remove common web suffixes
        suffixes = [" - LinkedIn", " | Indeed.com", " - Glassdoor", " - Google Search", " | Job Search"]
        for suffix in suffixes:
            title = title.replace(suffix, "")
        
        # Remove pipe/dash separated site names if they look like suffixes
        title = re.split(r' \|| - | – ', title)[0]
        
        # Remove things in brackets
        title = re.sub(r'\[.*?\]', '', title)
        title = re.sub(r'\(.*?\)', '', title)
        
        return title.strip()

    def _extract_company(self, title, content, url):
        # Try to find company in title after "at"
        at_match = re.search(r" at (.*?)(?: - | \| |$)", title)
        if at_match:
            return at_match.group(1).strip()
            
        # Try to find company in URL (e.g., greenhouse.io/companyname)
        if "lever.co" in url:
            parts = url.split("/")
            if len(parts) > 3: return parts[3].capitalize()
        if "greenhouse.io" in url:
            parts = url.split("/")
            if len(parts) > 3: return parts[3].capitalize()
            
        # Fallback to content search
        # Look for "Company: X" or "X is hiring"
        company_match = re.search(r"(?:Company|Employer):\s*(.*?)(?:\n|$)", content)
        if company_match:
            return company_match.group(1).strip()
            
        return "N/A"

    def _extract_location(self, content):
        # Basic location extraction from snippet
        loc_match = re.search(r"(?:Location|Based in):\s*(.*?)(?:\n|,|$)", content)
        if loc_match:
            return loc_match.group(1).strip()
        
        if "Remote" in content or "remote" in content.lower():
            return "Remote"
            
        return "Unknown"

    def _get_source(self, url):
        if "linkedin" in url: return "LinkedIn"
        if "indeed" in url: return "Indeed"
        if "wellfound" in url: return "Wellfound"
        if "lever.co" in url: return "Lever"
        if "greenhouse.io" in url: return "Greenhouse"
        return "Web"

tavily_service = TavilyService()

