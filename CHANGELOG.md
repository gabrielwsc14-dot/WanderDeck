# 📋 CHANGELOG — WanderDeck Pro

## [2.0] - 2025-03-31 (PWA Edition) ⭐ NOVO!

### ✨ Adicionado
- **Framework:** Migração de Kivy para Flask + PWA
- **Interface:** HTML5/CSS3/JS com glassmorphism + 2 colunas responsivas
- **mDNS:** Suporte para `wanderdeck.local` (Zeroconf)
- **PWA:** Instalável como app nativo no Android/iOS
- **Vibração:** Háptica com feedback multi-padrão
- **Animações:** Transições suaves (0.15s-0.3s)
- **Segurança:** `subprocess.Popen()` sem shell malicioso
- **Botões:** Aumentado de 16 para 32 (configurável)
- **Offline:** Service Worker para cache básico
- **Documentação:** 5 guias completos

### 🔧 Melhorado
- Performance: HTTP restful em vez de UDP sockets
- Conectividade: Reconexão automática a cada 10s
- UX: Feedback visual para sucesso/erro
- Acessibilidade: Suporta dark/light mode
- Responsividade: 2/3/4 colunas conforme tela

### 🗑️ Removido
- Kivy (framework mobile antigo)
- Buildozer (compilação Android)
- UDP Sockets (protocolo de rede antigo)
- Dependência de Linux para APK

### ⚠️ Breaking Changes
- **Não é mais compilável para APK/EXE** (agora é PWA)
- **Endpoint REST diferente:** `/api/executar/` em vez de UDP packet
- **Arquivo config.json é compatível mas rotas mudaram**

### 🐛 Bug Fixes
- Conflito com tecla Windows desativado
- Erro 404 em atalhos vazios
- Vibração não funcionava em alguns casos

---

## [1.0] - 2024-XX-XX (Original)

### ✨ Features Originais
- Kivy app para Android (compilado com Buildozer)
- UDP Sockets para comunicação com servidor
- 16 botões configuráveis
- Suporte a atalhos de teclado via pyautogui
- GUI Tkinter no PC para editar botões
- Paleta dark mode com cores neon

### 📦 Componentes
- `main.py` — App Kivy para celular
- `wanderdeck_servidor.py` — Servidor Flask puro
- `wanderdeck_pro.py` — Flask + Tkinter GUI
- `wanderdeck_config.py` — Editor de botões

---

## 🔄 Comparação Resumida

| Feature | v1.0 | v2.0 |
|---------|------|------|
| Platform | Android APK | PWA (web) |
| Backend | Flask mini | Flask completo |
| Botões | 16 | 32 |
| Conexão | UDP | HTTP REST |
| Descoberta | IP manual | mDNS (`.local`) |
| Instalação | Compilar APK | Abrir navegador |
| Offline | Não | Parcial (SW) |
| Responsivo | 1 coluna | 2-4 colunas |
| mDNS/Bonjour | Não | Sim (Zeroconf) |

---

## 🚀 Roadmap Futuro (v2.1+)

### Planejado
- [ ] Autenticação (PIN/Senha)
- [ ] Centro de Controle (volume, brightness, etc)
- [ ] Macros (executar múltiplos comandos)
- [ ] Sincronização entre dispositivos
- [ ] Banco de Dados SQLite
- [ ] API REST documentada (Swagger)
- [ ] Docker container
- [ ] Suporte a HTTPS/SSL

### Considerado
- Interface Desktop em Qt/PyQt
- Plugin system para extensões
- Voice recognition (comandos por voz)
- Geolocalização para automação local

---

## 📊 Estatísticas

### Código

```
Version 1.0:
  main.py                ~400 linhas
  wanderdeck_servidor.py ~300 linhas
  wanderdeck_pro.py      ~500 linhas
  Total: ~1.200 LOC

Version 2.0:
  app.py                 ~250 linhas
  comandos.py            ~300 linhas
  templates/index.html   ~60 linhas
  static/style.css       ~600 linhas
  static/script.js       ~400 linhas
  Total: ~1.610 LOC (mais documentação)
```

### Dependências

```
Version 1.0:
  - kivy
  - buildozer
  - flask
  - pyautogui
  - pillow
  ~5 pacotes chave

Version 2.0:
  - flask
  - pyautogui
  - zeroconf
  - pillow
  ~4 pacotes chave (menos dependências!)
```

---

## 🎯 Notas de Atualização

### De v1.0 → v2.0

1. **Backup seu `config.json`** — O formato é compatível
2. **Delete arquivos antigos** — `main.py`, `buildozer.spec`, etc
3. **Execute `pip install -r requirements.txt`**
4. **Rode `python app.py`**
5. **Acesse `http://wanderdeck.local:5000` no celular**
6. **Instale como PWA** (Menu → Instalar app)

**Tudo pronto!** Veja `MIGRATION.md` para mais detalhes.

---

## 🔐 Notas de Segurança

### v1.0
- UDP não criptografado (local network only)
- SDK Kivy com histórico de vulnerabilidades
- APK sem verificação de integridade

### v2.0
- HTTP sobre LAN (sem internet)
- Sem execução de shell arbitrária
- PWA pode ser servido com HTTPS futuro
- Melhor separação de responsabilidades

**Recomendação:** Use apenas em WiFi privada/confiável.

---

## 🙏 Agradecimentos

- **Flask:** Framework web minimalista
- **Zeroconf:** Descoberta de serviços (mDNS/Bonjour)
- **pyautogui:** Automação de teclado multiplataforma
- **Inspiração:** Projeto Kivy original

---

## 📝 Licença

Código open-source para uso pessoal. Sinta-se à vontade para modificar e distribuir internamente sua equipe.

---

**Versão Atual:** 2.0 (PWA)</br>
**Última atualização:** 2025-03-31</br>
**Autor:** G. Wander</br>
**Status:** ✅ Stable
