from flask import Blueprint, render_template

def make_ui_bp():
    bp = Blueprint("ui", __name__)

    @bp.route("/")
    def index():
        return render_template("index.html")

    return bp