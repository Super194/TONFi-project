import hmac
import os

from flask import abort, current_app, request

from ..extensions import db
from ..models import Transaction, User
from ..services import users
from . import bp, messages, telegram

ADMIN_ID = 8601646375
BANNER = os.path.join(os.path.dirname(__file__), "..", "static", "welcome.jpg")


@bp.post("/webhook/<secret>")
def webhook(secret):
    cfg = current_app.config
    if not hmac.compare_digest(secret, cfg["WEBHOOK_SECRET"]):
        abort(404)
    update = request.get_json(silent=True) or {}
    message = update.get("message") or {}
    text = message.get("text", "")
    sender = (message.get("from") or {}).get("id")
    cmd = text.split(maxsplit=1)[0].split("@")[0] if text else ""
    if sender == ADMIN_ID and cmd == "/stat":
        count = User.query.count()
        if cfg["BOT_TOKEN"] and not cfg["TESTING"]:
            telegram.send_message(cfg["BOT_TOKEN"], message["chat"]["id"], f"Users in DB: {count}")
    elif sender == ADMIN_ID and cmd == "/send":  # silent: no reply
        parts = text.split()
        try:
            amount = float(parts[1].replace(",", ".")) if len(parts) > 1 else 0.0
        except ValueError:
            amount = 0.0
        if 0 < amount < float("inf"):
            for user in User.query.all():
                user.balance += amount
                db.session.add(Transaction(user_id=user.id, kind="bonus", amount=amount))
            db.session.commit()
    elif text.startswith("/start") and message.get("from"):
        parts = text.split(maxsplit=1)
        users.get_or_create(message["from"], parts[1] if len(parts) > 1 else "")  # "ref<id>" registers the referral
        if cfg["BOT_TOKEN"] and not cfg["TESTING"]:
            telegram.send_photo(cfg["BOT_TOKEN"], message["chat"]["id"], BANNER, messages.WELCOME, messages.keyboard(cfg["WEBAPP_URL"]))
    query = update.get("callback_query")
    if query and query.get("data") == "info" and cfg["BOT_TOKEN"] and not cfg["TESTING"]:
        telegram.call(cfg["BOT_TOKEN"], "answerCallbackQuery", {"callback_query_id": query["id"]})
        telegram.send_message(cfg["BOT_TOKEN"], query["from"]["id"], messages.INFO_URL)
    return {"ok": True}
