from flask import Blueprint

bp = Blueprint("bot", __name__)

from . import webhook  # noqa: E402,F401
