from flask import g

from ..services import mining
from . import authed, bp, reply


@bp.post("/mining/start")
@authed
def start():
    mining.start(g.user)
    return reply()


@bp.post("/mining/claim")
@authed
def claim():
    amount = mining.claim(g.user)
    return reply(claimed=amount)
