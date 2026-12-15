from ..errors import GameError
from ..extensions import db
from ..models import ContentSubmission, MissionCompletion, Transaction
from . import mining

CATALOG = {  # key: (GRAM, GH/s); "Boost Mining Power" in the UI is only a shortcut to the Boost dialog
    "share": (0.1, 0), "join": (0.15, 0), "welcome": (1, 0),
}
TIERS = 8  # number-of-views tiers in the "add a link to verify" form


def complete(user, key):
    if key not in CATALOG:
        raise GameError("Mission not found", 404)
    if MissionCompletion.query.filter_by(user_id=user.id, mission_key=key).first():
        raise GameError("Already completed")
    gram, ghs = CATALOG[key]
    db.session.add(MissionCompletion(user_id=user.id, mission_key=key))
    user.balance += gram
    if gram:
        db.session.add(Transaction(user_id=user.id, kind="bonus", amount=gram))
    if ghs:
        mining.add_power(user, ghs)


def done_keys(user):
    return [m.mission_key for m in MissionCompletion.query.filter_by(user_id=user.id)]


def submit_content(user, url, tier):
    url = str(url or "").strip()
    if not url.startswith(("http://", "https://")) or len(url) > 500:
        raise GameError("Invalid link")
    if not isinstance(tier, int) or not 0 <= tier < TIERS:
        raise GameError("Invalid tier")
    db.session.add(ContentSubmission(user_id=user.id, url=url, tier=tier))  # stored only; never pays out
