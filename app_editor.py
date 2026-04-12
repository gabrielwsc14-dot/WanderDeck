#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from flask import Flask, render_template, request, jsonify
from utils import registrar_mdns, silenciar_werkzeug, carregar_config, salvar_config
from pathlib import Path

BASE_DIR = Path(__file__).parent
FLASK_PORT = 5001
MDNS_NAME = "editor"

app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))
silenciar_werkzeug()

@app.route("/")
def index():
    return render_template("editor.html")

@app.route("/api/config", methods=["GET"])
def get_config():
    config = carregar_config()
    return jsonify({"botoes": config.get("botoes", [])})

@app.route("/api/botoes/<int:botao_id>", methods=["POST"])
def save_button(botao_id):
    data = request.json
    config = carregar_config()
    if "botoes" not in config:
        config["botoes"] = []
    while len(config["botoes"]) <= botao_id:
        config["botoes"].append({})
    config["botoes"][botao_id] = data
    salvar_config(config)
    return jsonify({"ok": True})

@app.route("/api/ping", methods=["GET"])
def ping():
    return jsonify({"ok": True, "server": "editor"})

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  Editor de Botoes")
    print("="*60)
    zeroconf, ip_local = registrar_mdns(MDNS_NAME, FLASK_PORT)
    print(f"\n  IP Local: {ip_local}\n  Porta: {FLASK_PORT}\n")
    try:
        app.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\nEditor parado")
    finally:
        if zeroconf:
            try:
                zeroconf.close()
            except:
                pass
