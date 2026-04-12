#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from flask import Flask, render_template, jsonify
from utils import registrar_mdns, silenciar_werkzeug
from pathlib import Path

BASE_DIR = Path(__file__).parent
FLASK_PORT = 5000
MDNS_NAME = "hub"

app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))
silenciar_werkzeug()

@app.route("/")
def index():
    return render_template("hub.html")

@app.route("/api/ping", methods=["GET"])
def ping():
    return jsonify({"ok": True, "server": "hub"})

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  Hub Central")
    print("="*60)
    zeroconf, ip_local = registrar_mdns(MDNS_NAME, FLASK_PORT)
    print(f"\n  IP Local: {ip_local}\n  Porta: {FLASK_PORT}\n")
    try:
        app.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\nHub parado")
    finally:
        if zeroconf:
            try:
                zeroconf.close()
            except:
                pass
