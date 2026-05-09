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
        self.primary_model = "gemini-2.0-flash"
        self.fallback_model = "gemini-1.5-flash-8b"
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
            
            # Fallback if primary model is not found or other API error
            if "NOT_FOUND" in error_str or "404" in error_str or "503" in error_str or "model" in error_str.lower():
                logger.info(f"🔄 Falling back to {self.fallback_model}...")
                try:
                    fallback_llm = self.get_model(self.fallback_model, temperature=temperature)
                    fallback_chain = prompt | fallback_llm
                    return await fallback_chain.ainvoke(input_data)
                except Exception as fe:
                    logger.error(f"❌ Fallback model ({self.fallback_model}) also failed: {fe}")
                    raise HTTPException(status_code=502, detail=f"LLM Fallback Error: {str(fe)}")
            
            # If it's not a model error, raise it
            raise HTTPException(status_code=502, detail=f"LLM Service Error: {error_str}")

# Singleton instance
llm_service = LLMService()
