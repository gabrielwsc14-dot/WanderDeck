#!/usr/bin/env python3
# =============================================================================
# WanderDeck Pro — Utilitários Compartilhados
# =============================================================================

import os
import sys
import socket
import logging
from pathlib import Path

def get_local_ip():
    """Obtém o IP local da máquina."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def registrar_mdns(nome, porta):
    """Registra o servidor no mDNS"""
    try:
        from zeroconf import ServiceInfo, Zeroconf
        
        ip = get_local_ip()
        info = ServiceInfo(
            "_http._tcp.local.",
            f"{nome}._http._tcp.local.",
            addresses=[socket.inet_aton(ip)],
            port=porta,
            server=f"{nome}.local."
        )
        
        zeroconf = Zeroconf()
        zeroconf.register_service(info)
        return zeroconf, ip
    except ImportError:
        return None, get_local_ip()
    except Exception as e:
        print(f"[AVISO] Erro ao registrar mDNS: {e}")
        return None, get_local_ip()

def silenciar_werkzeug():
    """Remove logs do Werkzeug"""
    logging.getLogger("werkzeug").setLevel(logging.ERROR)

def carregar_config():
    """Carrega config.json ou cria padrão"""
    config_path = Path(__file__).parent / "config.json"
    if config_path.exists():
        try:
            import json
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    
    # Estrutura padrão
    return {
        "botoes": {
            str(i): {"nome": "", "atalho": "", "imagem": ""}
            for i in range(16)
        }
    }

def salvar_config(config):
    """Salva config.json"""
    try:
        import json
        config_path = Path(__file__).parent / "config.json"
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False
