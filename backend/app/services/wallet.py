from flask import current_app as app

from ..errors import GameError
from ..extensions import db
from ..models import Order, Referral, Transaction


def is_locked(user):
    """Withdrawals need at least one paid order (active deposit/boost) or 50 level-1 referrals."""
    paid = Order.query.filter_by(user_id=user.id, status="paid").first()
    refs = Referral.query.filter_by(referrer_id=user.id, level=1).count()
    return not (paid or refs >= 50)


def withdraw(user, address, amount):
    """Demo withdrawal: only changes the GRAM balance and writes a history row."""
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        raise GameError("Invalid amount")
    if not str(address or "").strip() or amount < app.config["MIN_WITHDRAW"]:
        raise GameError("Enter address and amount ≥ 15")
    if amount > user.balance:
        raise GameError("Insufficient balance")
    if is_locked(user):
        raise GameError("Withdrawals are locked: an active deposit or 50 referrals is required", 403)
    user.balance -= amount
    db.session.add(Transaction(user_id=user.id, kind="withdrawal", amount=amount))
