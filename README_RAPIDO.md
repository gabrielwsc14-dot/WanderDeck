# WanderDeck Pro

Controle o Windows via atalhos de teclado remotamente através de qualquer dispositivo conectado na mesma rede (Wi-Fi, Hotspot ou USB Tethering).

## 🚀 Início Rápido

### 1. Instalar dependências (uma única vez):
```bash
pip install -r requirements.txt
```

### 2. Iniciar o servidor:
```bash
python start_server.py
```

Ou no Windows (com interface):
```bash
start_server.bat
```

### 3. Acessar no navegador:
```
http://wanderdeck.local:5000
```

> Funciona em: **Hotspot do PC**, **Wi-Fi do Roteador**, **USB Tethering** — tudo com o mesmo endereço!

---

## 📋 Arquivos Principais

| Arquivo | Descrição |
|---------|-----------|
| `start_server.py` | 🚀 Inicia o servidor (principal) |
| `wanderdeck_config.py` | 🎛️ Configurador gráfico de atalhos |
| `start_server.bat` | 💻 Inicia sem terminal (Windows) |
| `setup_autostart.bat` | ⚙️ Inicialização automática no Windows |

---

## 🔧 Configurar Atalhos

Execute enquanto o servidor está rodando:

```bash
python wanderdeck_config.py
```

- Configure nomes dos botões
- Capture atalhos (Win+E, Alt+Tab, etc.)
- Adicione imagens (convertidas para base64)

---

## 🤖 Inicialização Automática

Para iniciar o servidor automaticamente ao ligar o Windows:

```bash
setup_autostart.bat
```

(Precisa de privilégios de administrador)

---

## 📱 Uso

1. Conecte seu celular na mesma rede (Wi-Fi/Hotspot/USB)
2. Abra o navegador e acesse: `http://wanderdeck.local:5000`
3. Clique nos botões para executar os atalhos configurados

---

## 📂 Estrutura

```
WanderDeck/
├── start_server.py              ← Principal
├── wanderdeck_config.py         ← Configuração
├── start_server.bat/vbs         ← Atalhos Windows
├── setup_autostart.bat          ← Auto-startup
├── config.json                  ← Configurações (gerado)
└── sistemas/
    └── editor_botoes/           ← Sistema de botões
        ├── static/              ← CSS, JS
        ├── templates/           ← HTML
        └── config/              ← Dados
```

---

## 📖 Documentação Completa

Veja [GUIA_USO.md](GUIA_USO.md) para instruções detalhadas e troubleshooting.

---

## 🌐 Acesso

| Local | URL |
|-------|-----|
| Página Principal | `http://wanderdeck.local:5000/` |
| Editor de Botões | `http://wanderdeck.local:5000/editor` |
| API de Botões | `http://wanderdeck.local:5000/api/botoes` |

---

**Feito com ❤️ para você!** 🎯
