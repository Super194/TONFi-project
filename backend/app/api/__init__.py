import json
from functools import wraps

from flask import Blueprint, current_app, g, jsonify, request

from ..errors import GameError
from ..extensions import db
from ..security import validate_init_data
from ..services import state, users

bp = Blueprint("api", __name__)


def authed(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        cfg = current_app.config
        dev = request.headers.get("X-Dev-User")
        if dev and cfg["DEV_AUTH"]:
            tg = {"id": int(dev), "first_name": f"Dev{dev}"}
            start_param = (request.get_json(silent=True) or {}).get("start_param", "")
        else:
            init = request.headers.get("X-Telegram-Init-Data", "")
            try:
                data = validate_init_data(init, cfg["BOT_TOKEN"], cfg["AUTH_MAX_AGE"])
            except (ValueError, KeyError, json.JSONDecodeError) as e:
                reason = str(e) if isinstance(e, ValueError) else type(e).__name__
                current_app.logger.warning("auth rejected: %s (initData length %d)", reason, len(init))
                raise GameError(f"Unauthorized: {reason}", 401)
            tg, start_param = data["user"], data["start_param"]
        g.user = users.get_or_create(tg, start_param)
        return fn(*args, **kwargs)
    return wrapper


def reply(**extra):
    db.session.commit()
    return jsonify(state=state.build(g.user), **extra)


from . import mining, rate, session, social, wallet  # noqa: E402,F401  (register routes)
