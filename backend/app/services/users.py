from flask import current_app as app

from ..extensions import db
from ..models import Seen, User
from . import referrals


def get_or_create(tg, start_param="", source="app"):
    uid = int(tg["id"])
    user, created = db.session.get(User, uid), False
    if not user:
        user = User(id=uid, balance=app.config["START_BALANCE"])
        db.session.add(user)
        created = True
    user.first_name = tg.get("first_name") or user.first_name
    user.last_name = tg.get("last_name") or user.last_name
    user.username = tg.get("username") or user.username
    if created:
        db.session.flush()
        if start_param.startswith("ref") and start_param[3:].isdigit():
            referrals.register(user, int(start_param[3:]))
    if not db.session.get(Seen, (uid, source)):
        db.session.add(Seen(user_id=uid, kind=source))
    db.session.commit()
    return user
