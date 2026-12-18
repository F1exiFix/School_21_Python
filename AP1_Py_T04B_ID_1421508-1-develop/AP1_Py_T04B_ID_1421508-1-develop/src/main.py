from flask import Flask
from datasource.model.base import Base, engine
from di.container import container
from web.route.auth import make_auth_bp
from web.route.game import make_game_bp
from web.route.user import make_user_bp

Base.metadata.create_all(engine)

app = Flask(__name__)
app.register_blueprint(make_auth_bp(container.auth_service, container.authenticator))
app.register_blueprint(make_game_bp(container.game_service, container.authenticator, container.game_repository))
app.register_blueprint(make_user_bp(container.user_service, container.authenticator))

if __name__ == "__main__":
    app.run(debug=True)