import os
import logging
from typing import Any, Dict, Optional
from fastapi import HTTPException
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables import RunnableSequence
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

class LLMService:
    def __init__(self):
        # Configuration
        self.primary_model = "gemini-flash-latest"
        self.fallback_model = "gemini-flash-lite-latest"
        self.api_key = os.getenv("GOOGLE_API_KEY")

    def get_model(self, model_name: Optional[str] = None, temperature: float = 0.7) -> ChatGoogleGenerativeAI:
        """
        Returns a ChatGoogleGenerativeAI instance for the specified model.
        Defaults to primary model.
        """
        return ChatGoogleGenerativeAI(
            model=model_name or self.primary_model,
            google_api_key=self.api_key,
            temperature=temperature
        )

    async def run_chain(self, prompt: Any, input_data: Dict[str, Any], temperature: float = 0.7) -> Any:
        """
        Runs a prompt through the LLM with automatic fallback logic.
        """
        try:
            # Try with primary model
            llm = self.get_model(self.primary_model, temperature=temperature)
            chain = prompt | llm
            return await chain.ainvoke(input_data)
        except Exception as e:
            error_str = str(e)
            logger.warning(f"Primary model ({self.primary_model}) failed: {error_str}")
            
            # Fallback triggers: NOT_FOUND, RESOURCE_EXHAUSTED (429), or general model errors
            should_fallback = any(err in error_str for err in ["NOT_FOUND", "404", "503", "429", "RESOURCE_EXHAUSTED"]) or "model" in error_str.lower()
            
            if should_fallback:
                logger.info(f"🔄 Falling back to {self.fallback_model}...")
                try:
                    fallback_llm = self.get_model(self.fallback_model, temperature=temperature)
                    fallback_chain = prompt | fallback_llm
                    return await fallback_chain.ainvoke(input_data)
                except Exception as fe:
                    logger.error(f"❌ Fallback model ({self.fallback_model}) also failed: {fe}")
                    raise HTTPException(status_code=502, detail=f"LLM Fallback Error: {str(fe)}")
            
            # If it's not a known fallback-worthy error, raise it
            raise HTTPException(status_code=502, detail=f"LLM Service Error: {error_str}")

    def detect_intent(self, message: str) -> Optional[str]:
        """
        Rule-based intent detection for common commands.
        Returns the intent name if matched, else None.
        """
        msg = message.lower().strip()
        
        # Favorites intents
        if any(kw in msg for kw in ["show favorites", "open saved jobs", "my favorites", "saved jobs", "view favorites", "favorite jobs"]):
            return "show_favorites"
        
        # Navigation/UI intents
        if any(kw in msg for kw in ["filter remote", "remote jobs", "remote work", "work from home"]):
            return "filter_remote"
        
        if any(kw in msg for kw in ["filter on-site", "on-site jobs", "office jobs", "on-site work", "in-office"]):
            return "filter_onsite"
            
        if any(kw in msg for kw in ["filter hybrid", "hybrid jobs", "hybrid work"]):
            return "filter_hybrid"

        return None

    async def chat_job(self, profile: Dict[str, Any], job: Dict[str, Any], message: str) -> str:
        """
        Handles job-specific chat logic with hybrid rule-based engine.
        """
        intent = self.detect_intent(message)
        
        if intent == "show_favorites":
            return "Sure! You can view your favorites by clicking the star icon in the header or selecting 'Favorite Jobs' from the menu (⋮) in this chat."
        
        if intent and intent.startswith("filter_"):
            mode = intent.split("_")[1]
            return f"I've updated the job list to show {mode} positions. You can also use the filter buttons at the top of the dashboard!"

        from langchain_core.prompts import ChatPromptTemplate
        
        prompt = ChatPromptTemplate.from_template("""
        You are JobScout AI, a professional job assistant. 
        You are helping a candidate evaluate a specific job match.
        
        Candidate Profile:
        {profile}
        
        Job Details:
        Title: {title}
        Company: {company}
        Description: {description}
        Score: {score}%
        Matched Skills: {matched_skills}
        Missing Skills: {missing_skills}
        
        Candidate Question: {message}
        
        Provide a helpful, concise, and professional response. 
        Focus on why the job is a good fit or what the candidate might be missing.
        Do NOT change the score or make final decisions. Only explain and assist.
        """)
        
        response = await self.run_chain(prompt, {
            "profile": str(profile),
            "title": job.get("title"),
            "company": job.get("company"),
            "description": job.get("description"),
            "score": job.get("score"),
            "matched_skills": ", ".join(job.get("matched_skills", [])),
            "missing_skills": ", ".join(job.get("missing_skills", [])),
            "message": message
        })
        
        return response.content

    async def chat_global(self, profile: Dict[str, Any], top_jobs: list, favorites: list, message: str) -> str:
        """
        Handles global assistant chat logic with hybrid rule-based engine.
        """
        intent = self.detect_intent(message)
        
        if intent == "show_favorites":
            if not favorites:
                return "You haven't saved any jobs yet! You can favorite jobs by clicking the heart icon on any job card."
            fav_titles = ", ".join([j.get('title', 'Unknown') for j in favorites[:3]])
            count = len(favorites)
            return f"You have {count} saved jobs. Here are some of them: {fav_titles}. You can see the full list in the 'Favorite Jobs' menu (⋮)!"

        if intent and intent.startswith("filter_"):
            mode = intent.split("_")[1]
            return f"Searching for {mode} jobs for you... Please check the dashboard filters for real-time updates!"

        from langchain_core.prompts import ChatPromptTemplate
        
        prompt = ChatPromptTemplate.from_template("""
        You are JobScout AI, a professional career coach.
        Help the candidate with their overall job search strategy.
        
        Candidate Profile:
        {profile}
        
        Top 5 Recommended Jobs:
        {top_jobs}
        
        Saved/Favorite Jobs:
        {favorites}
        
        Candidate Question: {message}
        
        Provide strategic advice. You can compare jobs, suggest which ones to apply for first, 
        and help the candidate understand their market value.
        Keep responses concise, encouraging, and professional.
        """)
        
        # Format jobs for the prompt
        top_jobs_str = "\n".join([f"- {j.get('title')} at {j.get('company')} (Score: {j.get('score')}%)" for j in top_jobs[:5]])
        favorites_str = "\n".join([f"- {j.get('title')} at {j.get('company')}" for j in favorites])
        
        response = await self.run_chain(prompt, {
            "profile": str(profile),
            "top_jobs": top_jobs_str or "No recommendations yet.",
            "favorites": favorites_str or "No favorites saved yet.",
            "message": message
        })
        
        return response.content

# Singleton instance
llm_service = LLMService()

