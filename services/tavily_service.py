import os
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
        Search for jobs using Tavily API.
        """
        try:
            # We add keywords to focus on job sites if not already in query
            enhanced_query = f"{query} site:linkedin.com OR site:indeed.com OR site:wellfound.com OR site:remoteok.com"
            search_result = self.client.search(
                query=enhanced_query,
                search_depth="advanced",
                max_results=5
            )
            
            jobs = []
            for result in search_result.get("results", []):
                jobs.append({
                    "title": result.get("title", "Unknown Title"),
                    "company": self._extract_company(result.get("title", ""), result.get("content", "")),
                    "link": result.get("url", ""),
                    "snippet": result.get("content", ""),
                    "source": self._get_source(result.get("url", ""))
                })
            return jobs
        except Exception as e:
            print(f"Error searching jobs with Tavily: {e}")
            return []

    def _extract_company(self, title, content):
        # Very basic logic to find company name in title or content
        # Usually format is "Job Title at Company Name"
        if " at " in title:
            return title.split(" at ")[-1].strip()
        if " | " in title:
            return title.split(" | ")[-1].strip()
        return "N/A"

    def _get_source(self, url):
        if "linkedin" in url: return "LinkedIn"
        if "indeed" in url: return "Indeed"
        if "wellfound" in url: return "Wellfound"
        if "remoteok" in url: return "RemoteOK"
        return "Web"

tavily_service = TavilyService()
