import uuid
import json
import os
from typing import Dict, Any, Optional

class SessionService:
    def __init__(self):
        # Persistent session storage
        self.db_path = "sessions_db.json"
        self.sessions: Dict[str, Dict[str, Any]] = self._load_sessions()

    def _load_sessions(self) -> Dict[str, Dict[str, Any]]:
        """Loads sessions from disk if they exist."""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_sessions(self):
        """Saves sessions to disk."""
        try:
            with open(self.db_path, "w") as f:
                json.dump(self.sessions, f, indent=2)
        except Exception as e:
            print(f"Error saving sessions: {e}")

    def create_session(self) -> str:
        """Creates a new session and returns the session_id."""
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "session_id": session_id,
            "vectorstore_path": None,
            "profile": None,
            "cv_text": None,
            "favorites": [], # List of favorited jobs
            "recent_jobs": [], # Cache of last searched jobs for contextual chat
            "metadata": {}
        }
        self._save_sessions()
        return session_id

    def update_session(self, session_id: str, data: Dict[str, Any]):
        """Updates an existing session with new data."""
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "session_id": session_id,
                "vectorstore_path": None,
                "profile": None,
                "cv_text": None,
                "favorites": [],
                "recent_jobs": [],
                "metadata": {}
            }
        
        self.sessions[session_id].update(data)
        self._save_sessions()

    def add_favorite(self, session_id: str, job: Dict[str, Any]):
        """Adds a job to favorites."""
        session = self.get_session(session_id)
        if session:
            # Deduplicate by link or ID
            link = job.get("link")
            job_id = str(job.get("id"))
            if not any(f.get("link") == link or str(f.get("id")) == job_id for f in session["favorites"]):
                session["favorites"].append(job)
                self._save_sessions()

    def remove_favorite(self, session_id: str, job_id: str):
        """Removes a job from favorites."""
        session = self.get_session(session_id)
        if session:
            session["favorites"] = [f for f in session["favorites"] if str(f.get("id")) != str(job_id) and f.get("link") != job_id]
            self._save_sessions()

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves session data."""
        return self.sessions.get(session_id)


    def delete_session(self, session_id: str):
        """Deletes a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            self._save_sessions()

session_service = SessionService()
