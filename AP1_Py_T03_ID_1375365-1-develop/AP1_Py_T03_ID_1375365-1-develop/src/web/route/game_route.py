from uuid import UUID

from flask import Blueprint, jsonify, request

from domain.service.errors import InvalidGameError
from domain.service.game_service import GameService
from web.mapper.game_mapper import GameMapper
from web.model.current_game import CurrentGameModel


def create_game_blueprint(service: GameService) -> Blueprint:
    blueprint = Blueprint("game", __name__)
    mapper = GameMapper()
            
    @blueprint.get("/")
    def index():
        return jsonify({"status": "ok", "message": "Tic Tac Toe API"}), 200
    def play(game_id: str):
        try:
            game_uuid = UUID(game_id)
        except ValueError:
            return __bad_request(mapper, f"invalid game UUID: {game_id}")

        data = request.get_json(silent=True)
        if data is None:
            return __bad_request(
                mapper, "request body must be a JSON object with a 'board' field"
            )

        try:
            model = CurrentGameModel.from_dict(data)
        except (TypeError, ValueError) as error:
            return __bad_request(mapper, str(error))

        if model.uuid and model.uuid != str(game_uuid):
            return __bad_request(
                mapper,
                f"game UUID in the body ({model.uuid}) does not match "
                f"the URL ({game_uuid})",
            )

        game = mapper.to_domain_game(model, game_uuid)

        try:
            current_game = service.next_move(game)
        except InvalidGameError as error:
            return __bad_request(mapper, error.description)

        return jsonify(mapper.to_web_game(current_game).to_dict()), 200

    return blueprint


def __bad_request(mapper: GameMapper, message: str):
    return jsonify(mapper.to_error(message).to_dict()), 400
