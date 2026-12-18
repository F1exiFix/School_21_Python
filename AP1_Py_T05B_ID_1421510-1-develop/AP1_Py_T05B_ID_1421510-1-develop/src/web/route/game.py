from flask import Blueprint, request, jsonify
from web.mapper.game_mapper import to_web
from domain.model.field import Field
from domain.model.game import Game
from domain.model.state import GameState, GameStateType
from datetime import datetime
import uuid

def make_game_bp(game_service, authenticator, game_repo, user_service):
    bp = Blueprint("game", __name__)

    @bp.route("/games", methods=["POST"])
    @authenticator.protect
    def create_game():
        vs_computer = request.json.get("vs_computer", False)
        gid = uuid.uuid4()
        game = Game(
            id=gid,
            field=Field([[0]*3 for _ in range(3)]),
            state=GameState(
                type=GameStateType.MOVE if vs_computer else GameStateType.WAITING,
                current_player=request.user_id,
            ),
            player_x=request.user_id,
            player_o=None,
            vs_computer=vs_computer,
            created_at=datetime.utcnow(),
        )
        game_repo.save(game)
        return jsonify({
            "game_id": str(game.id),
            "field": {"cells": game.field.cells},
            "your_turn": True
        }), 201

    @bp.route("/games/available", methods=["GET"])
    @authenticator.protect
    def available_games():
        games = game_repo.find_waiting()
        return jsonify([{"game_id": str(g.id)} for g in games])

    @bp.route("/games/<uuid:game_id>/join", methods=["POST"])
    @authenticator.protect
    def join_game(game_id):
        game = game_repo.find_by_id(game_id)
        if not game or game.state.type != GameStateType.WAITING:
            return jsonify({"error": "Game not available"}), 400
        game.player_o = request.user_id
        game.state = GameState(GameStateType.MOVE, current_player=game.player_x)
        game_repo.save(game)
        return jsonify({
            "success": True,
            "field": {"cells": game.field.cells},  # <-- добавь это
            "your_turn": False
        })

    @bp.route("/games/<uuid:game_id>", methods=["POST"])
    @authenticator.protect
    def update_game(game_id):
        game = game_repo.find_by_id(game_id)
        if not game:
            return jsonify({"error": "Game not found"}), 404

        new_field = Field(request.json["field"]["cells"])
        
        if not game_service.validate_field(game.field, new_field):
            return jsonify({"error": "Invalid field"}), 400

        # 1. Применяем ход человека
        game.field = new_field

        # 2. Проверяем, не закончилась ли игра после хода человека
        game = game_service.check_finish(game)

        # 3. Если игра продолжается и это игра с ботом — делаем ход бота
        if game.state.type == GameStateType.MOVE and game.vs_computer:
            game.field = game_service.next_move(game)
            # 4. Проверяем, не закончилась ли игра после хода бота
            game = game_service.check_finish(game)

        # 5. Только теперь переключаем игрока (если игра не с ботом)
        if game.state.type == GameStateType.MOVE and not game.vs_computer:
            game.state.current_player = (
                game.player_o if game.state.current_player == game.player_x else game.player_x
            )

        # 6. Сохраняем
        game_repo.save(game)
        return jsonify(to_web(game)), 200

    @bp.route("/games/history", methods=["GET"])
    @authenticator.protect
    def game_history():
        games = game_service.get_finished_games(request.user_id)
        return jsonify([to_web(g) for g in games])

    @bp.route("/leaderboard", methods=["GET"])
    @authenticator.protect
    def leaderboard():
        n = int(request.args.get("n", 10))
        top = game_service.get_top_players(n)
        result = []
        for row in top:
            user = user_service.get_by_id(uuid.UUID(row["user_id"]))
            result.append({
                "user_id": row["user_id"],
                "login": user.login if user else None,
                "win_ratio": row["win_ratio"],
            })
        return jsonify(result)

    @bp.route("/games/<uuid:game_id>", methods=["GET"])
    @authenticator.protect
    def get_game(game_id):
        game = game_repo.find_by_id(game_id)
        if not game:
            return jsonify({"error": "Game not found"}), 404

        # Определяем, чей сейчас ход
        user_id = request.user_id
        is_player_x = str(game.player_x) == str(user_id)
        is_player_o = str(game.player_o) == str(user_id)

        if not (is_player_x or is_player_o):
            return jsonify({"error": "You are not a participant of this game"}), 403

        expected_player = "X" if is_player_x else "O"
        your_turn = game.state.current_player == expected_player

        return jsonify({
            "game_id": str(game.id),
            "field": {"cells": game.field.cells},
            "state_type": game.state.type.value,  # MOVE, WAITING, WIN, DRAW
            "your_turn": your_turn,
            "current_player": game.state.current_player,
            "winner": str(game.state.winner) if game.state.winner else None
        })

    return bp