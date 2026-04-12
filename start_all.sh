#!/bin/bash
# =============================================================================
# WanderDeck Pro — Iniciar Todos os Servidores (Linux/Mac)
# =============================================================================

set -e

cd "$(dirname "$0")"

echo ""
echo "============================================================================"
echo "  WanderDeck Pro — Iniciando Todos os Servidores"
echo "============================================================================"
echo ""

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "[ERRO] Python3 não encontrado. Instale com:"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "  macOS: brew install python3"
    exit 1
fi

echo "[OK] Python encontrado: $(python3 --version)"
echo ""

# Instalar dependências
echo "[*] Verificando dependências..."
python3 -m pip install --quiet -r requirements.txt 2>/dev/null || {
    echo "[!] Instalando dependências..."
    python3 -m pip install flask zeroconf psutil pyautogui
}

echo "[OK] Dependências OK"
echo ""

# Inicia os três servidores em background
echo "[*] Iniciando servidores..."
echo ""

python3 app_hub.py &
HUB_PID=$!

sleep 1

python3 app_editor.py &
EDITOR_PID=$!

sleep 1

python3 app_monitor.py &
MONITOR_PID=$!

sleep 1

echo ""
echo "============================================================================"
echo "  OK TODOS OS SERVIDORES INICIADOS!"
echo "============================================================================"
echo ""
echo "  PIDs dos processos:"
echo "    * Hub:     $HUB_PID"
echo "    * Editor:  $EDITOR_PID"
echo "    * Monitor: $MONITOR_PID"
echo ""
echo "  Acesse via mDNS (.local):"
echo "     * Hub:      http://hub.local:5000"
echo "     * Editor:   http://editor.local:5001"
echo "     * Monitor:  http://monitor.local:5002"
echo ""
echo "  Ou via IP direto:"
echo "     * Abra um navegador"
echo "     * Digite: http://SEU_IP:5000"
echo "     * (Encontre seu IP com: hostname -I)"
echo ""
echo "  Para parar, execute:"
echo "     kill $HUB_PID $EDITOR_PID $MONITOR_PID"
echo "  Ou pressione Ctrl+C"
echo ""
echo "============================================================================"
echo ""

# Aguardar sinais de parada
wait $HUB_PID $EDITOR_PID $MONITOR_PID
