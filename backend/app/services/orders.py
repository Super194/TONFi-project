from flask import current_app as app

from ..errors import GameError
from ..extensions import db
from ..models import Order, Transaction
from . import mining


def create(user, amount):
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        raise GameError("Invalid amount")
    minimum = app.config["MIN_ORDER"]
    if amount < minimum:
        raise GameError(f"Minimum amount is {minimum:g} GRAM")
    order = Order(user_id=user.id, amount=amount, gh=amount * 10, bonus_gh=0 if user.bonus_used else amount)
    db.session.add(order)
    db.session.flush()
    return order


def pay_demo(user, order_id):
    """Marks an order as paid WITHOUT any real payment. Disable with ALLOW_DEMO_PAYMENTS=False."""
    if not app.config["ALLOW_DEMO_PAYMENTS"]:
        raise GameError("Demo payments are disabled", 403)
    order = db.session.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise GameError("Order not found", 404)
    if order.status != "new":
        raise GameError("Order already processed")
    bonus = 0 if user.bonus_used else order.bonus_gh  # first-deposit bonus works only once
    order.status = "paid"
    mining.add_power(user, order.gh + bonus)
    if bonus:
        user.bonus_used = True
    db.session.add(Transaction(user_id=user.id, kind="deposit", amount=order.amount))
    return order
