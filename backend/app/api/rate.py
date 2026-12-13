from flask import jsonify

from ..errors import GameError
from ..services import rate
from . import bp


@bp.get("/rate")
def get_rate():
    usd = rate.get_usd()
    if usd is None:
        raise GameError("Rate unavailable", 503)
    return jsonify(usd=usd, symbol="TON", note="display only; GRAM has no real value")
