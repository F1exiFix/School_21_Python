from flask import Flask
from flask_jwt_extended import JWTManager
from datasource.model.base import Base, engine
from di.container import container
from web.route.auth import make_auth_bp
from web.route.game import make_game_bp
from web.route.user import make_user_bp
from flask import Flask, render_template
from web.route.ui import make_ui_bp
from flask_cors import CORS

Base.metadata.create_all(engine)

app = Flask(
    __name__,
    template_folder="web/templates",
    static_folder="web/static/"
    )

CORS(app, supports_credentials=True)

app.config["JWT_SECRET_KEY"] = "super-secret-key" 
jwt = JWTManager(app)

app.register_blueprint(make_auth_bp(container.auth_service, container.authenticator)) 
app.register_blueprint(make_game_bp( 
    container.game_service, 
    container.authenticator, 
    container.game_repository, 
    container.user_service 
    )) 
app.register_blueprint(make_user_bp(container.user_service, container.authenticator)) 
app.register_blueprint(make_ui_bp())

@app.route("/") 
def index(): 
    return render_template("index.html") 

if __name__ == "__main__": 
    app.run(debug=True)