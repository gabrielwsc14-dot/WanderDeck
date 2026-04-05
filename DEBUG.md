# 🔍 Troubleshooting & Debug

## 🆘 Problemas Comuns

### ❌ "ModuleNotFoundError: No module named 'flask'"

**Solução:**
```bash
pip install flask
# ou
pip install -r requirements.txt
```

---

### ❌ "ModuleNotFoundError: No module named 'zeroconf'"

**Solução:**
```bash
pip install zeroconf
```

**O que faz:** Registra o servidor como `wanderdeck.local` na rede  
**Se não instalar:** Será preciso usar IP local (ex: `192.168.1.100:5000`)

---

### ❌ "Address already in use" (porta 5000)

**Solução 1:** Parar outro processo na porta 5000
```bash
# Windows PowerShell (admin):
netstat -ano | findstr :5000
taskkill /PID [PID_NUMBER] /F

# Linux/Mac:
lsof -i :5000
kill -9 [PID]
```

**Solução 2:** Usar porta diferente
Edite `app.py` e mude `FLASK_PORT = 5000` para outro valor (ex: 8000)

---

### ❌ "mDNS registrado mas celular não encontra"

**Causas possíveis:**
1. **Celular em rede WiFi diferente** - Use mesma rede
2. **Firewall bloqueando** - Desative ou adicione exceção para porta 5000
3. **Router não suporta mDNS** - Use IP local em vez de `.local`

**Teste:**
```bash
# No PC:
ping wanderdeck.local

# No celular (WiFi):
http://192.168.1.XXX:5000  # Substitua XXX
```

---

### ❌ "Página branca no celular"

**Causas:**
1. Servidor não respondendo
2. Arquivo `index.html` não encontrado
3. Erro de JavaScript

**Debug:**
1. Pressione **F12** no navegador → Console
2. Procure por erros vermelho
3. Veja aba **Network** → verifique 404s

**Solução:**
```bash
# Verifique se templates/index.html existe:
ls templates/index.html  # Windows: dir templates\index.html

# Reinicie servidor:
Ctrl+C → python app.py
```

---

### ❌ "Botão não funciona / POST 500"

**Causas:**
1. Atalho inválido no `config.json`
2. Programa não existe no PATH
3. Erro no `comandos.py`

**Debug no terminal:**
```bash
# Veja erro exato do servidor:
python app.py  # Procure por [ERROR] ou traceback
```

**Teste o atalho manualmente:**
```python
# No Python:
import pyautogui
pyautogui.hotkey('ctrl', 'c')  # Testa Ctrl+C
```

**Se funcionar em Python mas não no WanderDeck:**
- Verifique sintaxe em `config.json` (lowercase, com +)
- Exemplo: `"ctrl+c"` não `"Ctrl+C"`

---

### ❌ "Vibração não funciona"

**Normal em alguns casos:**
- Nem todo navegador suporta `navigator.vibrate()`
- Alguns celulares têm vibração desativada
- iOS Safari tem suporte limitado

**Verificar suporte:**
```javascript
// No console do navegador (F12):
navigator.vibrate ? "Suportado" : "Não suportado"

// Testar:
navigator.vibrate(100)  // Deve vibrar 100ms
```

**Não é bloqueador** - O app funciona sem vibração.

---

### ❌ "PWA não instala"

**Checklist:**
- [ ] Acessa via **HTTP** (não HTTPS)
- [ ] Em navegador **Chrome** (não Firefox/Safari em alguns casos)
- [ ] Menu disponível: **Menu (⋮) → Instalar app**
- [ ] Arquivo `/manifest.json` existe e válido

**Verificar manifest:**
```bash
curl http://localhost:5000/manifest.json
```

**Se não aparecer "Instalar":**
- Tente em **Chrome** em vez de Firefox
- Limpe cache: **Ctrl+Shift+Delete**
- Feche e reabra navegador

---

### ❌ "GET /api/config HTTP 404"

**Causa:** Rota não registrada em Flask

**Solução:**
1. Verifique `app.py` tem rota `@app.route("/api/config")`
2. Reinicie servidor
3. Limpe cache do navegador

---

### ❌ "Celular vê "Desconectado" (ponto vermelho)"

**Causa:** `GET /api/ping` não responde

**Debug:**
```bash
# Teste no PC:
curl -v http://localhost:5000/api/ping

# Deve retornar:
# {"ok": true, "server": "WanderDeck Pro"}

# Se falhar, servidor não está rodando:
python app.py
```

**No celular:**
- Verifique WiFi conectada
- Recarregue página (F5)
- Aguarde 10 segundos (ping automático)

---

## 📋 Logs de Exemplo

### ✅ Servidor Iniciando (Sucesso)

```
============================================================
  WanderDeck Pro — Servidor PWA
============================================================

✓ mDNS registrado: http://wanderdeck.local:5000
  IP local: http://192.168.1.100:5000

▸ Iniciando servidor na porta 5000...
▸ Abra no seu celular: http://wanderdeck.local:5000

⚠ Para parar o servidor: Pressione Ctrl+C
```

### ✅ Requisições Normais

```
127.0.0.1 - - [31/Mar/2025 14:23:45] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Mar/2025 14:23:46] "GET /static/style.css HTTP/1.1" 200 -
127.0.0.1 - - [31/Mar/2025 14:23:46] "GET /static/script.js HTTP/1.1" 200 -
127.0.0.1 - - [31/Mar/2025 14:23:47] "GET /api/config HTTP/1.1" 200 -
127.0.0.1 - - [31/Mar/2025 14:23:48] "POST /api/executar/0 HTTP/1.1" 200 -
```

### ⚠️ Erro: Porta Em Uso

```
[ERROR] Falha ao iniciar servidor: [Errno 98] Address already in use
Ou no Windows:
[ERROR] Falha ao iniciar servidor: [Errno 10048] Only one usage of each socket address
```

**Solução:** Mude porta em `app.py` ou mate processo anterior

### ⚠️ Erro: mDNS Falha

```
[AVISO] Erro ao registrar mDNS: [Errno -65000] Unknown error
[AVISO] zeroconf não instalado. mDNS desativado.
  Execute: pip install zeroconf
```

**Solução:** `pip install zeroconf`  
**Status:** Não é crítico - use IP local em vez de `.local`

### ⚠️ Erro: Atalho Inválido

Celular clica no botão:
```
POST /api/executar/0 → 500 Internal Server Error
```

Terminal mostra:
```
[ERROR] Erro ao executar atalho 'CTRL+C': Tecla inválida
```

**Causa:** `config.json` tem `"CTRL+C"` (uppercase) em vez de `"ctrl+c"`

---

## 🔧 Debug Avançado

### Ativar Modo Debug Flask

Edite `app.py`:
```python
app.run(host="0.0.0.0", port=FLASK_PORT, debug=True, use_reloader=False)
```

**Cuidado:** Recarrega automático em mudanças (lento)

### Ver Requisições Detalhadas

```python
# Em app.py, antes de @app.route("/"):
from flask import request

@app.before_request
def log_request():
    print(f"[LOG] {request.method} {request.path}")
    print(f"      Headers: {dict(request.headers)}")
```

### Testar Vibrações

```javascript
// No console do navegador (F12):
navigator.vibrate(100)           // 100ms
navigator.vibrate([50, 30, 50])  // 3 pulsos
navigator.vibrate(0)             // Parar
```

### Verificar Service Worker

```javascript
// No console:
navigator.serviceWorker.getRegistrations().then(regs => {
  regs.forEach(reg => console.log("SW:", reg.scope));
});
```

---

## 📊 Verificação de Saúde

Script simples para testar tudo:
```bash
# 1. Teste Python
python --version

# 2. Teste dependências
python -c "import flask; import zeroconf; import pyautogui; print('OK')"

# 3. Teste servidor
python app.py &

# 4. Teste ping
curl http://localhost:5000/api/ping

# 5. Teste GET
curl http://localhost:5000/api/config

# 6. Teste POST
curl -X POST http://localhost:5000/api/executar/0
```

---

## 💾 Backup & Recovery

Se algo der errado:

```bash
# Backup config
cp config.json config.json.backup

# Restore
cp config.json.backup config.json

# Reset tudo
rm -rf venv
python -m venv venv
pip install -r requirements.txt
python app.py
```

---

## 🚀 Performance

### Measurear latência

**No PC (terminal):**
```bash
# Windows:
curl -w "@timing.txt" -o NUL -s http://localhost:5000/api/ping

# Linux/Mac:
curl -w "Total: %{time_total}s\n" -o /dev/null -s http://localhost:5000/api/ping
```

**Esperado:** < 100ms local network

### Otimizações

1. Desativar DEBUG mode
2. Desativar logs desnecessários
3. Usar cabo Ethernet em vez de WiFi
4. Fechar apps pesados no PC

---

## 🎓 Conceitos Úteis

**mDNS (Multicast DNS):**
```
wanderdeck.local → Zeroconf → Broadcast na rede
Celular descobre sem saber IP
```

**PWA Service Worker:**
```
Browser pede recurso
→ Primeiro cache (offline)
→ Depois fetch (online)
```

**Vibração Háptica:**
```
navigator.vibrate(100)
→ Browser pede ao SO
→ SO controla motor de vibração
```

---

## 📞 Suporte Final

Se nada funcionar:
1. Leia `README.md` novamente
2. Verifique `TESTE.md` passo a passo
3. Veja logs do servidor (terminal)
4. Verifique console do navegador (F12)
5. Teste cada componente isoladamente

**Boa sequência de debug:**
1. Server rodando? (`python app.py`)
2. Acesso local? (`http://localhost:5000`)
3. WiFi conectada?
4. Mesmo WiFi PC + celular?
5. Firewall desativado?
6. Porta 5000 aberta?

---

*Última atualização: 2025-03-31*  
*Versão: 2.0*
