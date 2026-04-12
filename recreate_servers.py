#!/usr/bin/env python3
import os
from pathlib import Path

# Código de cada servidor
APP_HUB = """#!/usr/bin/env python3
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
    print("\\n" + "="*60)
    print("  Hub Central")
    print("="*60)
    zeroconf, ip_local = registrar_mdns(MDNS_NAME, FLASK_PORT)
    print(f"\\n  IP Local: {ip_local}\\n  Porta: {FLASK_PORT}\\n")
    try:
        app.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\\n\\nHub parado")
    finally:
        if zeroconf:
            try:
                zeroconf.close()
            except:
                pass
"""

APP_EDITOR = """#!/usr/bin/env python3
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
    print("\\n" + "="*60)
    print("  Editor de Botoes")
    print("="*60)
    zeroconf, ip_local = registrar_mdns(MDNS_NAME, FLASK_PORT)
    print(f"\\n  IP Local: {ip_local}\\n  Porta: {FLASK_PORT}\\n")
    try:
        app.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\\n\\nEditor parado")
    finally:
        if zeroconf:
            try:
                zeroconf.close()
            except:
                pass
"""

APP_MONITOR = """#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from flask import Flask, render_template_string, jsonify
import psutil
from utils import registrar_mdns, silenciar_werkzeug

FLASK_PORT = 5002
MDNS_NAME = "monitor"

app = Flask(__name__)
silenciar_werkzeug()

HTML = '''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Monitor</title><style>
body{background:#1a1a35;color:#e0e0ff;font-family:sans-serif;padding:20px}h1{color:#00d4aa}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}.card{background:rgba(26,26,46,0.5);border:1px solid #00d4aa;border-radius:8px;padding:20px}
.value{font-size:2.5rem;font-weight:700;color:#00d4aa}.bar{background:#333;height:10px;border-radius:5px;overflow:hidden}
.fill{height:100%;background:linear-gradient(90deg,#00d4aa,#1ade88)}
</style></head><body><h1>Monitor</h1><div class="grid">
<div class="card"><strong>CPU</strong><div class="value" id="cpu">--</div><div class="bar"><div class="fill" id="f1" style="width:0%"></div></div></div>
<div class="card"><strong>RAM</strong><div class="value" id="ram">--</div><div class="bar"><div class="fill" id="f2" style="width:0%"></div></div></div>
<div class="card"><strong>DISK</strong><div class="value" id="disk">--</div><div class="bar"><div class="fill" id="f3" style="width:0%"></div></div></div>
</div><script>async function u(){const r=await fetch('/api/stats');const d=await r.json();document.getElementById('cpu').innerText=Math.round(d.cpu_percent)+'%';document.getElementById('f1').style.width=d.cpu_percent+'%';document.getElementById('ram').innerText=Math.round(d.memory_percent)+'%';document.getElementById('f2').style.width=d.memory_percent+'%';document.getElementById('disk').innerText=d.disk_percent+'%';document.getElementById('f3').style.width=d.disk_percent+'%'}u();setInterval(u,2000);</script></body></html>'''

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/stats", methods=["GET"])
def stats():
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    return jsonify({"cpu_percent": cpu, "memory_percent": mem.percent, "disk_percent": disk.percent})

@app.route("/api/ping", methods=["GET"])
def ping():
    return jsonify({"ok": True, "server": "monitor"})

if __name__ == "__main__":
    print("\\n" + "="*60)
    print("  Monitor")
    print("="*60)
    zeroconf, ip_local = registrar_mdns(MDNS_NAME, FLASK_PORT)
    print(f"\\n  IP Local: {ip_local}\\n  Porta: {FLASK_PORT}\\n")
    try:
        app.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\\n\\nMonitor parado")
    finally:
        if zeroconf:
            try:
                zeroconf.close()
            except:
                pass
"""

# Deletar e recriar
for name, code in [("app_hub.py", APP_HUB), ("app_editor.py", APP_EDITOR), ("app_monitor.py", APP_MONITOR)]:
    filepath = Path(name)
    if filepath.exists():
        filepath.unlink()
        print(f"[DELETE] {name}")
    
    with open(name, 'w', encoding='utf-8') as f:
        f.write(code)
    print(f"[CREATE] {name} ({len(code)} bytes)")

print("\n[OK] Todos os 3 arquivos recreados!")
