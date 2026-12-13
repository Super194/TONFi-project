from ..models import Transaction
from . import mining, missions, referrals


def build(user):
    history = Transaction.query.filter_by(user_id=user.id).order_by(Transaction.id.desc()).limit(50).all()
    return {
        "id": user.id,
        "name": user.first_name or user.username or str(user.id),
        "balance": round(user.balance, 10),
        "gh": user.gh,
        "started": user.started,
        "mined": mining.mined(user),
        "bonus_used": user.bonus_used,
        "done": missions.done_keys(user),
        "refs": referrals.stats(user),
        "history": [{"kind": t.kind, "amount": t.amount, "ts": t.created_at.isoformat() + "Z"} for t in history],
    }
