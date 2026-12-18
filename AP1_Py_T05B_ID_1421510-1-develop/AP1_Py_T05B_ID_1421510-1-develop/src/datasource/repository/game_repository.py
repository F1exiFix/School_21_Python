import uuid
from sqlalchemy import case, func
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
        
    def find_finished_by_user(self, user_id: uuid.UUID) -> list[Game]:
        with SessionLocal() as s:
            models = s.query(GameModel).filter(
                GameModel.state_type.in_(["win", "draw"]), (GameModel.player_x == str(user_id)) | (GameModel.player_o == str(user_id))).order_by(GameModel.created_at.desc()).all()
            return [to_domain(m) for m in models]
    
    def get_top_players(self, n: int) -> list[dict]:
        with SessionLocal() as s:
            rows = s.query(
                func.coalesce(GameModel.player_x, GameModel.player_o).label("user_id"),
                func.sum(case((GameModel.winner.isnot(None), 1), else_=0)).label("wins"),
                func.count(GameModel.id).label("total"),
            ).filter(
                GameModel.state_type.in_(["win", "draw"])
            ).group_by(
                func.coalesce(GameModel.player_x, GameModel.player_o)
            ).all()

            result = []
            for r in rows:
                ratio = (r.wins / r.total) if r.total else 0.0
                result.append({"user_id": r.user_id, "win_ratio": float(ratio)})
            result.sort(key=lambda x: x["win_ratio"], reverse=True)
            return result[:n]