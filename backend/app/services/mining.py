from flask import current_app as app

from ..errors import GameError
from ..models import utcnow


def mined(user, now=None):
    now = now or utcnow()
    if not user.started:
        return user.mined_pending
    dt = min(max((now - user.last_tick).total_seconds(), 0), app.config["MAX_OFFLINE_SECONDS"])
    return user.mined_pending + user.gh * app.config["HASH_RATE"] * dt


def settle(user, now=None):
    now = now or utcnow()
    user.mined_pending = mined(user, now)
    user.last_tick = now


def add_power(user, ghs):
    settle(user)  # accrue with the old power before changing it
    user.gh += ghs


def start(user):
    if user.started:
        return
    settle(user)
    user.started = True
    user.last_tick = utcnow()
    user.gh += app.config["BASE_GHS"]


def claim(user):
    if not user.started:
        raise GameError("Start mining first")
    settle(user)
    amount = user.mined_pending
    if amount < app.config["MIN_CLAIM"]:
        raise GameError("Claim amount too small")
    user.balance += amount
    user.mined_pending = 0.0
    return amount
