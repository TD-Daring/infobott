import os
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS

import config
import ff_engine
import bot as tg_bot

app = Flask(__name__)
CORS(app)

_bot_started = False


def _start_bot_once():
    global _bot_started
    if _bot_started:
        return
    _bot_started = True
    t = threading.Thread(target=tg_bot.run_bot, daemon=True)
    t.start()


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "running",
        "brand": config.BRAND_NAME,
        "version": config.RELEASEVERSION,
        "mode": "Telegram Bot + Read-Only GET API",
        "endpoint": "/info?uid=UID",
        "health": "/health",
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "brand": config.BRAND_NAME,
        "pool": ff_engine.get_pool_status(),
    })


@app.route("/info", methods=["GET"])
def get_info():
    uid = (request.args.get("uid") or "").strip()
    if not uid:
        return jsonify({"error": "UID required"}), 400
    if not uid.isdigit():
        return jsonify({"error": "Invalid UID"}), 400

    data = ff_engine.fetch_player_info(uid)
    if not data:
        return jsonify({"error": "Player not found"}), 404
    return jsonify(data)


if __name__ == "__main__":
    _start_bot_once()
    port = int(os.getenv("PORT", "5004"))
    app.run(host="0.0.0.0", port=port, debug=False)
