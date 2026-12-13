from flask import g, request

from ..services import orders, wallet
from . import authed, bp, reply


@bp.post("/orders")
@authed
def create_order():
    order = orders.create(g.user, (request.get_json(silent=True) or {}).get("amount"))
    return reply(order={"id": order.id, "amount": order.amount, "gh": order.gh, "bonus_gh": order.bonus_gh})


@bp.post("/orders/<int:order_id>/pay")
@authed
def pay_order(order_id):
    orders.pay_demo(g.user, order_id)
    return reply()


@bp.post("/withdrawals")
@authed
def create_withdrawal():
    body = request.get_json(silent=True) or {}
    wallet.withdraw(g.user, body.get("address"), body.get("amount"))
    return reply()
