from flask import current_app as app

from ..extensions import db
from ..models import Referral, User
from . import mining


def register(user, ref_id):
    """Link a brand-new user to a referrer and pay demo bonuses up the 3-level chain."""
    parent = db.session.get(User, ref_id)
    if not parent or parent.id == user.id:
        return False
    cfg = app.config
    user.referrer_id = parent.id
    user.balance += cfg["GIFT_GRAM"]            # first-time gift
    mining.add_power(user, cfg["GIFT_GHS"])
    node, level = parent, 1
    while node and level <= 3:
        db.session.add(Referral(referrer_id=node.id, referee_id=user.id, level=level))
        gram, ghs = cfg["REF_REWARDS"][level]
        node.balance += gram
        mining.add_power(node, ghs)
        node = db.session.get(User, node.referrer_id) if node.referrer_id else None
        level += 1
    return True


def _mask(name):
    return str(name or "user")[:2] + "***"


def stats(user):
    counts, items = {1: 0, 2: 0, 3: 0}, []
    rows = Referral.query.filter_by(referrer_id=user.id).order_by(Referral.id.desc()).all()
    for r in rows:
        counts[r.level] += 1
        if len(items) < 50:
            u = db.session.get(User, r.referee_id)
            items.append({"name": _mask(u.first_name or u.username or u.id), "level": r.level})
    return {"l1": counts[1], "l2": counts[2], "l3": counts[3], "list": items}
