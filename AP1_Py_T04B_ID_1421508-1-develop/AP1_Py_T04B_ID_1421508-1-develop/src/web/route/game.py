from flask import Blueprint, request, jsonify
from web.mapper.game_mapper import to_web
from domain.model.field import Field
from domain.model.game import Game
from domain.model.state import GameState, GameStateType
import uuid

def make_game_bp(game_service, authenticator, game_repo):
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
        )
        game_repo.save(game)
        return jsonify({"game_id": str(gid)}), 201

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
        return jsonify({"success": True})

    @bp.route("/games/<uuid:game_id>", methods=["POST"])
    @authenticator.protect
    def update_game(game_id):
        game = game_repo.find_by_id(game_id)
        if not game:
            return jsonify({"error": "Game not found"}), 404
        new_field = Field(request.json["field"]["cells"] if "cells" in request.json["field"] else request.json["field"])
        if not game_service.validate_field(game.field, new_field):
            return jsonify({"error": "Invalid field: previous moves changed or wrong number of moves"}), 400
        game.field = new_field
        game = game_service.check_finish(game)
        if game.state.type == GameStateType.MOVE and game.vs_computer:
            game.field = game_service.next_move(game)
            game = game_service.check_finish(game)
        game_repo.save(game)
        return jsonify(to_web(game)), 200

    @bp.route("/games/<uuid:game_id>", methods=["GET"])
    @authenticator.protect
    def get_game(game_id):
        game = game_repo.find_by_id(game_id)
        if not game:
            return jsonify({"error": "Game not found"}), 404
        return jsonify(to_web(game))

    return bp