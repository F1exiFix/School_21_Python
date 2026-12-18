import uuid
from datasource.model.base import SessionLocal
from datasource.model.game import GameModel
from datasource.mapper.game_mapper import to_domain, to_model
from domain.model.game import Game

class GameRepository:
    def save(self, game: Game) -> None:
        with SessionLocal() as s:
            m = to_model(game)
            existing = s.query(GameModel).get(game.id)
            if existing:
                for attr in ("field", "state_type", "current_player", "winner", "player_x", "player_o", "vs_computer"):
                    setattr(existing, attr, getattr(m, attr))
            else:
                s.add(m)
            s.commit()

    def find_by_id(self, game_id: uuid.UUID) -> Game | None:
        with SessionLocal() as s:
            m = s.query(GameModel).get(game_id)
            return to_domain(m) if m else None

    def find_waiting(self) -> list[Game]:
        with SessionLocal() as s:
            models = s.query(GameModel).filter_by(state_type="waiting").all()
            return [to_domain(m) for m in models]