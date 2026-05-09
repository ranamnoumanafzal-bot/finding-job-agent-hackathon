import uuid
from typing import Dict, Any, Optional

class SessionService:
    def __init__(self):
        # In-memory session storage
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def create_session(self) -> str:
        """Creates a new session and returns the session_id."""
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "session_id": session_id,
            "vectorstore_path": None,
            "profile": None,
            "cv_text": None,
            "metadata": {}
        }
        return session_id

    def update_session(self, session_id: str, data: Dict[str, Any]):
        """Updates an existing session with new data."""
        if session_id in self.sessions:
            self.sessions[session_id].update(data)
        else:
            raise ValueError(f"Session {session_id} not found")

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves session data."""
        return self.sessions.get(session_id)

    def delete_session(self, session_id: str):
        """Deletes a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]

session_service = SessionService()
