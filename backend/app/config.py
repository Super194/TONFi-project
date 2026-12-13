import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///tonfi.db")
    BOT_TOKEN = os.getenv("BOT_TOKEN", "")
    BOT_USERNAME = os.getenv("BOT_USERNAME", "TONFiMiner_bot")
    WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "change-me")
    WEBAPP_URL = os.getenv("WEBAPP_URL", "")
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*")
    DEV_AUTH = os.getenv("DEV_AUTH", "0") == "1"
    AUTH_MAX_AGE = 86400


    START_BALANCE = 0.0
    BASE_GHS = 50.0
    HASH_RATE = 2.5e-6            # GRAM per GH/s per second
    MAX_OFFLINE_SECONDS = 86400   # mining accrues for at most 24h between settlements
    MIN_CLAIM = 0.015
    MIN_ORDER = 8.0
    MIN_WITHDRAW = 15.0
    GIFT_GRAM = 1.0               # first-time gift for users who join via a referral link
    GIFT_GHS = 2.0
    REF_REWARDS = {1: (0.5, 1.5), 2: (0.2, 0.75), 3: (0.05, 0.03)}  # level: (GRAM, GH/s)
    # Off by default. Only for the demo "Simulate payment" button; there is NO real payment processing.
    ALLOW_DEMO_PAYMENTS = os.getenv("ALLOW_DEMO_PAYMENTS", "0") == "1"


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    DEV_AUTH = True
    ALLOW_DEMO_PAYMENTS = True
    BOT_TOKEN = "123456:TEST"
