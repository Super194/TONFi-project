import click
from flask import Flask, jsonify, request

from .config import Config
from .errors import GameError
from .extensions import db


def create_app(config=Config):
    app = Flask(__name__)
    app.config.from_object(config)
    db.init_app(app)

    from .api import bp as api_bp
    from .bot import bp as bot_bp
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(bot_bp, url_prefix="/bot")

    @app.errorhandler(GameError)
    def game_error(e):
        db.session.rollback()
        return jsonify(error=e.message), e.status

    @app.after_request
    def cors(resp):
        allowed = app.config["ALLOWED_ORIGINS"]
        origin = request.headers.get("Origin", "")
        if allowed == "*" or origin in [o.strip() for o in allowed.split(",")]:
            resp.headers["Access-Control-Allow-Origin"] = "*" if allowed == "*" else origin
            resp.headers["Access-Control-Allow-Headers"] = "Content-Type, X-Telegram-Init-Data, X-Dev-User"
            resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        return resp

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/health")
    def health():
        return {"ok": True, "demo": True}

    @app.cli.command("set-webhook")
    @click.argument("base_url")
    def set_webhook(base_url):
        """flask --app wsgi set-webhook https://your-backend.example.com"""
        from .bot import telegram
        cfg = app.config
        click.echo(telegram.call(cfg["BOT_TOKEN"], "setWebhook", {"url": f"{base_url.rstrip('/')}/bot/webhook/{cfg['WEBHOOK_SECRET']}"}))

    with app.app_context():
        db.create_all()
    return app
