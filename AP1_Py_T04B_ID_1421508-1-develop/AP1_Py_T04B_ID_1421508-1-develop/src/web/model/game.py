from pydantic import BaseModel
import uuid

class FieldModel(BaseModel):
    cells: list[list[int]]

class GameModel(BaseModel):
    id: uuid.UUID
    field: FieldModel
    state_type: str
    current_player: uuid.UUID | None = None
    winner: uuid.UUID | None = None
    player_x: uuid.UUID | None = None
    player_o: uuid.UUID | None = None
    vs_computer: bool