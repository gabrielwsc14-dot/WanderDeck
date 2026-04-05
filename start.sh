#!/bin/bash

# =============================================================================
# WanderDeck Pro — Script de Inicialização (Linux/Mac)
# =============================================================================

set -e

echo ""
echo "============================================================================"
echo "  WanderDeck Pro — Servidor PWA"
echo "============================================================================"
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "[ERRO] Python 3 não encontrado."
    echo "Instale com: brew install python3 (Mac) ou apt install python3 (Linux)"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "[INFO] Python $PYTHON_VERSION detectado"

# Criar venv se não existir
if [ ! -d "venv" ]; then
    echo "[INFO] Criando ambiente virtual..."
    python3 -m venv venv
fi

# Ativar venv
source venv/bin/activate

# Instalar dependências
echo "[INFO] Verificando dependências..."
pip install -q -r requirements.txt

# Iniciar servidor
echo ""
echo "[INFO] Iniciando servidor Flask..."
echo ""
echo "  → Abra no seu celular: http://wanderdeck.local:5000"
echo "  → Ou use o IP local: http://192.168.X.X:5000"
echo ""
echo "  ⚠ Pressione Ctrl+C para parar o servidor"
echo ""

python3 app.py
