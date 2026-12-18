import uuid
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import JSON
from datasource.model.base import Base

class GameModel(Base):
    __tablename__ = "games"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    field: Mapped[list] = mapped_column(JSON, nullable=False)
    state_type: Mapped[str] = mapped_column(nullable=False)
    current_player: Mapped[str | None] = mapped_column(nullable=True)
    winner: Mapped[str | None] = mapped_column(nullable=True)
    player_x: Mapped[str | None] = mapped_column(nullable=True)
    player_o: Mapped[str | None] = mapped_column(nullable=True)
    vs_computer: Mapped[bool] = mapped_column(default=False)