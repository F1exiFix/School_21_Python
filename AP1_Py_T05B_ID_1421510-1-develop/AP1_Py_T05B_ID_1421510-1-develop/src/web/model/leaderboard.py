from pydantic import BaseModel
import uuid

class LeaderboardEntry(BaseModel):
    user_id: uuid.UUID
    login: str
    win_ratio: float