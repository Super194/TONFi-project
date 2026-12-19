import hmac
import os

from flask import abort, current_app, request

from ..extensions import db
from ..models import BotState, Seen, Transaction, User
from ..services import users
from . import bp, messages, post, telegram

ADMIN_ID = 8601646375
BANNER = os.path.join(os.path.dirname(__file__), "..", "static", "welcome.jpg")


def stats():
    bot = {r[0] for r in db.session.query(Seen.user_id).filter_by(kind="bot")}
    app_ = {r[0] for r in db.session.query(Seen.user_id).filter_by(kind="app")}
    return (
        f"Users in DB: {User.query.count()}\n"
        f"Pressed Start in bot: {len(bot)}\n"
        f"Opened mini app: {len(app_)}\n"
        f"Pressed Start, never opened app: {len(bot - app_)}"
    )


@bp.post("/webhook/<secret>")
def webhook(secret):
    cfg = current_app.config
    if not hmac.compare_digest(secret, cfg["WEBHOOK_SECRET"]):
        abort(404)
    update = request.get_json(silent=True) or {}
    message = update.get("message") or {}
    text = message.get("text") or message.get("caption") or ""
    sender = (message.get("from") or {}).get("id")
    cmd = text.split(maxsplit=1)[0].split("@")[0] if text else ""
    if sender == ADMIN_ID and cmd == "/stat":
        text_out = stats()
        if cfg["BOT_TOKEN"] and not cfg["TESTING"]:
            telegram.send_message(cfg["BOT_TOKEN"], message["chat"]["id"], text_out)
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
    elif sender == ADMIN_ID and cmd == "/post":
        db.session.merge(BotState(key="awaiting_post", value="1"))
        db.session.commit()
        if cfg["BOT_TOKEN"] and not cfg["TESTING"]:
            telegram.send_message(cfg["BOT_TOKEN"], message["chat"]["id"], post.HELP)
    elif sender == ADMIN_ID and not cmd.startswith("/") and BotState.query.get("awaiting_post"):
        BotState.query.filter_by(key="awaiting_post").delete()
        db.session.commit()
        parsed = post.parse(text, message.get("entities") or message.get("caption_entities"))
        if parsed and cfg["BOT_TOKEN"] and not cfg["TESTING"]:
            post.start_broadcast(current_app._get_current_object(), cfg["BOT_TOKEN"], cfg["WEBAPP_URL"], message, parsed, message["chat"]["id"])
    elif text.startswith("/start") and message.get("from"):
        parts = text.split(maxsplit=1)
        users.get_or_create(message["from"], parts[1] if len(parts) > 1 else "", "bot")  # "ref<id>" registers the referral
        if cfg["BOT_TOKEN"] and not cfg["TESTING"]:
            telegram.send_photo(cfg["BOT_TOKEN"], message["chat"]["id"], BANNER, messages.WELCOME, messages.keyboard(cfg["WEBAPP_URL"]))
    query = update.get("callback_query")
    if query and query.get("data") == "info" and cfg["BOT_TOKEN"] and not cfg["TESTING"]:
        telegram.call(cfg["BOT_TOKEN"], "answerCallbackQuery", {"callback_query_id": query["id"]})
        telegram.send_message(cfg["BOT_TOKEN"], query["from"]["id"], messages.INFO_URL)
    return {"ok": True}
