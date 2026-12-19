from datetime import datetime, timezone

from .extensions import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(db.Model):
    id = db.Column(db.BigInteger, primary_key=True)  # Telegram user id
    first_name = db.Column(db.String(128))
    last_name = db.Column(db.String(128))
    username = db.Column(db.String(64))
    balance = db.Column(db.Float, default=0.0, nullable=False)
    gh = db.Column(db.Float, default=0.0, nullable=False)
    started = db.Column(db.Boolean, default=False, nullable=False)
    mined_pending = db.Column(db.Float, default=0.0, nullable=False)
    last_tick = db.Column(db.DateTime, default=utcnow, nullable=False)
    bonus_used = db.Column(db.Boolean, default=False, nullable=False)
    referrer_id = db.Column(db.BigInteger, db.ForeignKey("user.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("user.id"), index=True, nullable=False)
    kind = db.Column(db.String(16), nullable=False)  # deposit | withdrawal | bonus (demo records only)
    amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("user.id"), index=True, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    gh = db.Column(db.Float, nullable=False)
    bonus_gh = db.Column(db.Float, default=0.0, nullable=False)
    status = db.Column(db.String(16), default="new", nullable=False)  # new | paid
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class MissionCompletion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("user.id"), nullable=False)
    mission_key = db.Column(db.String(32), nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "mission_key"),)


class Referral(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    referrer_id = db.Column(db.BigInteger, db.ForeignKey("user.id"), index=True, nullable=False)
    referee_id = db.Column(db.BigInteger, db.ForeignKey("user.id"), nullable=False)
    level = db.Column(db.Integer, nullable=False)
    __table_args__ = (db.UniqueConstraint("referrer_id", "referee_id"),)


class ContentSubmission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("user.id"), nullable=False)
    url = db.Column(db.String(512), nullable=False)
    tier = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(24), default="demo_pending", nullable=False)  # never pays out
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class Seen(db.Model):
    """Where a user has been seen: pressed /start in the bot ("bot") or opened the mini app ("app")."""
    user_id = db.Column(db.BigInteger, db.ForeignKey("user.id"), primary_key=True)
    kind = db.Column(db.String(8), primary_key=True)


class BotState(db.Model):
    key = db.Column(db.String(32), primary_key=True)
    value = db.Column(db.String(64), nullable=False)
