from . import authed, bp, reply


@bp.post("/auth")
@authed
def auth():
    return reply()


@bp.get("/state")
@authed
def get_state():
    return reply()
