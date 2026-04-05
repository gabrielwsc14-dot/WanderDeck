# 📁 Estrutura do Projeto WanderDeck Pro

```
WanderDeck/
│
├── 📄 app.py                      ⭐ Servidor Flask principal com mDNS
├── 📄 comandos.py                 ⭐ Lógica de execução de comandos
├── 📄 config.json                 ⭐ Configuração dos botões
├── 📄 requirements.txt            ⭐ Dependências Python
│
├── 📂 templates/
│   └── 📄 index.html              ⭐ Interface PWA (HTML5)
│
├── 📂 static/
│   ├── 📄 style.css               ⭐ Estilos (Glassmorphism + Responsivo)
│   ├── 📄 script.js               ⭐ Front-end logic + PWA
│   ├── 📄 manifest.json           ⭐ PWA manifest
│   ├── 📄 icon-192.png            (opcional) Ícone 192×192
│   └── 📄 icon-512.png            (opcional) Ícone 512×512
│
├── 📚 DOCUMENTAÇÃO
│   ├── 📄 README.md               📖 Documentação completa
│   ├── 📄 QUICKSTART.md           ⚡ Começar em 5 minutos
│   ├── 📄 MIGRATION.md            🔄 Guia de migração da versão antiga
│   ├── 📄 STRUCTURE.md            📁 Este arquivo
│   └── 📄 ATALHOS_EXEMPLOS.js     🔗 Exemplos de atalhos
│
├── 🚀 SCRIPTS
│   ├── 📄 start.bat               Start server (Windows)
│   ├── 📄 start.sh                Start server (Linux/Mac)
│   └── 📄 .gitignore              Git ignore rules
│
└── 🗑️ ARQUIVOS ANTIGOS (Pode deletar)
    ├── main.py                    Kivy app (antigo)
    ├── wanderdeck_servidor.py     Flask puro (antigo)
    ├── wanderdeck_pro.py          Flask + Tkinter (antigo)
    ├── wanderdeck_config.py       Editor Tkinter (antigo)
    └── buildozer.spec             Buildozer config (antigo)
```

---

## 📊 Matriz de Arquivos

| Arquivo | Tipo | Função | Editável |
|---------|------|--------|----------|
| `app.py` | Python | Servidor Flask + mDNS | ✅ Avançado |
| `comandos.py` | Python | Execução de comandos | ✅ Avançado |
| `config.json` | JSON | Config dos botões | ✅ Fácil |
| `templates/index.html` | HTML | Interface do app | ✅ Médio |
| `static/style.css` | CSS | Estilos glassmorphism | ✅ Médio |
| `static/script.js` | JS | PWA + Fetch + Vibrate | ✅ Médio |
| `static/manifest.json` | JSON | PWA manifest | ✅ Fácil |
| `requirements.txt` | TXT | Dependências | ✅ Fácil |

---

## 🔄 Fluxo de Dados

```
┌─────────────────────────────────────────────────────────┐
│             Celular (Navegador/PWA)                     │
│  ┌─────────────────────────────────────────────────┐   │
│  │  index.html + style.css + script.js             │   │
│  │  - Grade de 2 colunas (glassmorphism)          │   │
│  │  - Botões com animações suaves                 │   │
│  │  - Vibração háptica ao clicar                  │   │
│  └──────────────────┬──────────────────────────────┘   │
└─────────────────────┼─────────────────────────────────┘
                      │
                      │ HTTP POST
                      │ /api/executar/:id
                      │
┌─────────────────────▼─────────────────────────────────┐
│          PC (Servidor Flask - app.py)                 │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Rotas:                                         │  │
│  │  - GET  /               → index.html           │  │
│  │  - GET  /api/config     → config.json          │  │
│  │  - GET  /api/ping       → status OK            │  │
│  │  - POST /api/executar/:id → comando            │  │
│  │  - GET  /manifest.json  → PWA manifest         │  │
│  └──────────────────┬──────────────────────────────┘  │
│  ┌──────────────────▼──────────────────────────────┐  │
│  │  comandos.py                                    │  │
│  │  ├─ Atalhos: pyautogui.hotkey()                │  │
│  │  ├─ Programas: subprocess.Popen()              │  │
│  │  └─ URLs: browser padrão                       │  │
│  └─────────────────────────────────────────────────┘  │
│                                                        │
│  🌐 mDNS: wanderdeck.local (Zeroconf)                │
└────────────────────────────────────────────────────────┘
```

---

## 🎛️ Componentes Principais

### Backend (`app.py`)
- **Framework:** Flask 3.0
- **mDNS:** Zeroconf (anúncia `wanderdeck.local`)
- **Rotas:**
  - `GET /` — Interface PWA
  - `GET /api/config` — Botões JSON
  - `POST /api/executar/<id>` — Executa comando
  - `GET /api/ping` — Heartbeat
  - `GET /manifest.json` — PWA metadata

### Controlador (`comandos.py`)
- **Atalhos:** `pyautogui.hotkey()` — Sem execução de shell malicioso
- **Programas:** `subprocess.Popen()` — Seguro com `shell=False`
- **URLs:** Shell=True apenas para protocolos (safer)
- **Funções auxil:** `volume_mais()`, `media_play_pause()`, etc.

### Frontend (`templates/index.html` + `static/`)
- **HTML5:** Semântico e acessível
- **CSS3:** Glassmorphism + Grid responsivo + Animações
- **JavaScript:** Fetch API + Service Worker + Vibration API
- **PWA:** Standalone mode no Android/iOS

### Configuração (`config.json`)
- **Até 32 botões** (era 16 na versão antiga)
- **Campos:** nome, atalho, imagem
- **Edição:** Manual direto no arquivo

---

## 🚀 Fluxo de Inicialização

```
1. Usuário executa: python app.py
   ↓
2. Flask inicia na porta 5000
   ↓
3. Zeroconf registra mDNS (wanderdeck.local)
   ↓
4. "✓ mDNS registrado:" mensagem no terminal
   ↓
5. Usuário acessa no celular: http://wanderdeck.local:5000
   ↓
6. Browser baixa index.html + CSS + JS
   ↓
7. script.js faz fetch para /api/config
   ↓
8. Grade de botões renderizada
   ↓
9. Usuário clica em botão
   ↓
10. script.js POST para /api/executar/:id
    ↓
11. app.py chamar comandos.py
    ↓
12. comandos.py executa atalho/programa
    ↓
13. PC faz a ação (copia, abre app, etc.)
    ↓
14. Feedback visual no celular (sucesso/erro)
```

---

## 📱 Responsividade

```
┌─────────────────────────────────┐
│  Mobile (< 500px)               │  2 colunas
│  ┌───────────────────────────┐  │
│  │  Botão  │  Botão          │  │
│  │  Botão  │  Botão          │  │
│  │  Botão  │  Botão          │  │
│  └───────────────────────────┘  │
└─────────────────────────────────┘

┌──────────────────────────────────────────┐
│  Tablet (768px - 1024px)                 │  3 colunas
│  ┌──────────────────────────────────────┐│
│  │  Botão  │  Botão  │  Botão           ││
│  │  Botão  │  Botão  │  Botão           ││
│  └──────────────────────────────────────┘│
└──────────────────────────────────────────┘

┌──────────────────────────────────────────────────┐
│  Desktop (> 1024px)                              │  4 colunas
│  ┌──────────────────────────────────────────────┐│
│  │  Botão  │  Botão  │  Botão  │  Botão        ││
│  │  Botão  │  Botão  │  Botão  │  Botão        ││
│  └──────────────────────────────────────────────┘│
└──────────────────────────────────────────────────┘
```

---

## 🎨 Design System

### Cores
```
--color-bg-primary: #0f0f1a          Fundo principal
--color-surface-glass: rgba(..., 0.35) Vidro 35% opacidade
--color-accent-cyan: #00d4aa         Ciano neon
--color-accent-green: #1ade88        Verde neon
--color-accent-danger: #e94560       Vermelho
```

### Espaçamento
```
--spacing-xs: 4px
--spacing-sm: 8px
--spacing-md: 12px
--spacing-lg: 16px
--spacing-xl: 24px
```

### Animações
```
--transition-fast: all 0.15s
--transition-smooth: all 0.3s
rotate: spin 3s infinite
scale: 0.95 ao clicar
pulse: 2s ease-in-out infinite
```

---

## 🔧 Dependências Críticas

```
flask==3.0.0        (Framework web)
pyautogui==0.9.53   (Automação de teclado)
zeroconf==0.131.0   (mDNS / Bonjour)
Pillow==10.1.0      (Processamento de imagens - opcional)
```

---

## 📊 Estatísticas

- **Templates:** 1 (index.html)
- **Estilos:** ~600 linhas CSS
- **Scripts:** ~400 linhas JS
- **Backend:** ~200 linhas Flask
- **Controlador:** ~300 linhas Python
- **Documentação:** ~3000 linhas total
- **Peso total (sem assets):** ~50KB

---

## 🔐 Segurança

✅ **Seguro:**
- Sem shell execution por padrão
- mDNS confinado à LAN local
- Sem credenciais/senhas armazenadas
- Service Worker com cache simples

⚠️ **Recomendações:**
- Use apenas em WiFi privada
- Não exponha ao internet público
- Considere adicionar autenticação para redes compartilhadas

---

**Última atualização:** 2025-03-31  
**Versão:** 2.0 (PWA Edition)  
**Autor:** G. Wander
