# ----------------------------------------------------------------------------
# FILE: relay_api/api.py
# ----------------------------------------------------------------------------
"""REST blueprint exposing one route family for the relays."""
from flask import Blueprint, jsonify, request

from .relay_board import RelayBoard, UniPiRelayError  # noqa: F401  (documentation hint)
from .config import Config

bp = Blueprint("api", __name__, url_prefix="/api/relays")


def board() -> RelayBoard:
    from flask import current_app
    return current_app.extensions["relay_board"]


def _relay_response(relay_id, state):
    return jsonify({"relay": relay_id, "state": bool(state)})


# -- collection -------------------------------------------------------------

@bp.get("")
def list_relays():
    states = board().get_all_states()
    return jsonify({
        "relays": [
            {"relay": i, "state": states[i]} for i in sorted(states)
        ]
    })


@bp.post("/all/on")
def all_on():
    board().set_all(True)
    return jsonify({"relays": "all", "state": True})


@bp.post("/all/off")
def all_off():
    board().set_all(False)
    return jsonify({"relays": "all", "state": False})


# -- individual relays ------------------------------------------------------

@bp.get("/<int:relay_id>")
def get_relay(relay_id):
    return _relay_response(relay_id, board().get_state(relay_id))


@bp.route("/<int:relay_id>", methods=["POST", "PUT"])
def set_relay(relay_id):
    """Set a relay from a JSON body: {"state": true} (also accepts 1/0/"on")."""
    payload = request.get_json(silent=True) or {}
    state = payload.get("state")
    if state in (1, "1", "on", "ON", True):
        state = True
    elif state in (0, "0", "off", "OFF", False):
        state = False
    elif state is None:
        return jsonify({"error": "missing 'state' in JSON body"}), 400
    else:
        return jsonify({"error": f"invalid state: {state!r}"}), 400

    board().set_state(relay_id, state)
    return _relay_response(relay_id, state)


@bp.post("/<int:relay_id>/on")
def relay_on(relay_id):
    board().set_state(relay_id, True)
    return _relay_response(relay_id, True)


@bp.post("/<int:relay_id>/off")
def relay_off(relay_id):
    board().set_state(relay_id, False)
    return _relay_response(relay_id, False)


@bp.post("/<int:relay_id>/toggle")
def relay_toggle(relay_id):
    return _relay_response(relay_id, board().toggle(relay_id))


# -- error handling -----------------------------------------------------------

@bp.errorhandler(UniPiRelayError)
def handle_bad_relay(exc):
    # Raised for relay ids outside 1..8
    from unipi_relay import UniPiRelayError as _Err
    if isinstance(exc, _Err):
        return jsonify({"error": str(exc)}), 404
    raise exc
