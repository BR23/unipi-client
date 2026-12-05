# ----------------------------------------------------------------------------
# FILE: relay_api/__init__.py
# ----------------------------------------------------------------------------
"""Application factory: builds the Flask app and wires the pieces together."""
from flask import Flask, jsonify

from .config import Config
from .relay_board import RelayBoard
from .api import bp as api_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    board = RelayBoard()
    board.init_app(app)          # opens I2C immediately; raises if unreachable

    app.register_blueprint(api_bp)

    @app.get("/healthz")
    def healthz():
        # Cheap liveness probe; does not touch I2C.
        return jsonify({"status": "ok"})

    return app

