from flask import g, request

from ..services import missions
from . import authed, bp, reply


@bp.post("/missions/<key>/complete")
@authed
def complete_mission(key):
    missions.complete(g.user, key)
    return reply()


@bp.post("/contest")
@authed
def contest():
    body = request.get_json(silent=True) or {}
    missions.submit_content(g.user, body.get("url"), body.get("tier"))
    return reply()
