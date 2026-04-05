# 🔄 Guia de Migração — De Kivy/UDP para Flask/PWA

Bem-vindo à nova era do WanderDeck! Essa versão substitui completamente a arquitetura antiga.

## ✅ O que mudou?

| Aspecto | Antigo | Novo |
|--------|--------|------|
| **Compilação** | Kivy → APK/EXE | PWA (web app) |
| **Transport** | UDP Sockets | HTTP REST |
| **Back-end** | `main.py` + `wanderdeck_servidor.py` | `app.py` |
| **Front-end** | Kivy (celular) | HTML5 + CSS3 + JS |
| **Descoberta** | IP fixo manual | mDNS (`wanderdeck.local`) |
| **Persistência** | socket.recvfrom | rotas Flask POST |

## 🛠️ Passos de Migração

### 1. Remover Dependências Antigas (Opcional)
```bash
# Você não precisa mais de:
pip uninstall kivy buildozer -y

# Manter:
pyautogui, flask, zeroconf
```

### 2. Converter config.json
Seu `config.json` antigo ainda funciona! Mas existe uma diferença:

**Antigo (16 botões):**
```json
{
  "botoes": {
    "0": {"nome": "Botão", "atalho": "ctrl+c", "imagem": ""}
  }
}
```

**Novo (até 32 botões):**
O formato é o mesmo, mas agora você pode ter até 32 botões em vez de 16.

**Seu arquivo antigo funcionará perfeitamente!** Basta usar `app.py` com o `config.json` existente.

### 3. Arquivos para DELETAR (Se Quiser)
```bash
# Estes arquivos não são mais necessários:
rm main.py                    # App Kivy antigo
rm wanderdeck_servidor.py     # Servidor Flask antigo (versão puro CLI)
rm wanderdeck_config.py       # Editor Tkinter de config (versão GUI antigo)
rm buildozer.spec            # Config do Buildozer (não é mais necessário)
rm wanderdeck_pro.spec       # Spec de compilação antigo
```

**Ou mantenha como backup!** Não vai atrapalhar o novo servidor.

### 4. Arquivos NOVOS a Usar
```bash
app.py                  # Novo servidor principal
comandos.py            # Nova lógica de execução
templates/index.html   # Interface PWA
static/style.css       # Estilos novos
static/script.js       # Front-end novo
static/manifest.json   # PWA manifest
requirements.txt       # Dependências Python
```

---

## 📋 Verificação de Compatibilidade

### Atalhos Antigos (Funcionam 100%)
```json
"atalho": "ctrl+shift+s"     ✅ Atalhos básicos
"atalho": "alt+tab"           ✅ Combinações
"atalho": "win+d"             ✅ Tecla Windows
```

### Programas (Funcionam)
```json
"atalho": "notepad"           ✅ Nomes comuns
"atalho": "chrome"            ✅ Programas do PATH
"atalho": "C:\\path\\prog.exe" ✅ Caminhos absolutos
```

### URLs (Novo!)
```json
"atalho": "https://google.com"  ✅ Novo: suporte a URLs
```

---

## 🔄 Transição Suave

### Fase 1️⃣: Teste a Nova Versão
```bash
# Mantenha o config.json antigo
python app.py

# Abra no celular: http://wanderdeck.local:5000
```

### Fase 2️⃣: Ajuste os Atalhos
Se algum botão não funcionar:
1. Edite `config.json`
2. Reinicie o servidor
3. Recarregue a página no celular

### Fase 3️⃣: Instale como PWA
No Android Chrome:
- Menu → **Instalar app**
- Agora é um app "nativo" 📱

---

## ⚠️ Possíveis Problemas

### ❌ "Botão não funciona como antes"
**Solução:** O novo `comandos.py` é mais seguro.
- Evita execução de shell malicioso
- Use `shell=True` apenas para URLs

Teste o atalho no terminla do PC primeiro:
```bash
# Windows
pyautogui.hotkey('ctrl', 'c')  # Python
python -c "import pyautogui; pyautogui.hotkey('ctrl', 'c')"
```

### ❌ "Interface não aparece igual"
**Solução:** O design mudou (glassmorphism).
- Cores: Cinza escuro + ciano/verde neon
- Layout: 2 colunas (otimizado para mobile)
- Animações: Mais suave e fluido

### ❌ "mDNS (wanderdeck.local) não funciona"
**Solução:** Use o IP local em vez disso:
```
http://192.168.1.100:5000    (substitua pelo seu IP)
```

Se nenhum funcionar, verifique:
```bash
# Windows:
ipconfig

# Procure por "IPv4 Address" da sua rede WiFi
```

---

## 🔑 Arquivo de Secrets (Opcional)

Se quiser rodar em HTTPS ou com autenticação, crie `secrets.py`:
```python
# secrets.py (NÃO versione isso!)
SECRET_KEY = "sua-chave-super-secreta"
REQUIRE_AUTH = False
```

Import em `app.py`:
```python
try:
    from secrets import SECRET_KEY, REQUIRE_AUTH
except ImportError:
    SECRET_KEY = "dev-key"
    REQUIRE_AUTH = False
```

---

## 📜 Manutenção do Arquivo config.json

O arquivo `config.json` é editável manualmente:

```json
{
  "botoes": {
    "0": {
      "nome": "Meu Comando",
      "atalho": "atalho+de+teclado",
      "imagem": "caminho/para/icon.png"
    }
  }
}
```

**Campos:**
- `nome`: Texto exibido no botão
- `atalho`: Comando (atalho, programa ou URL)
- `imagem`: Ícone (opcional) — pode ser path ou data-URI

---

## 🎯 Checklist de Migração

- [ ] Fiz backup do `config.json` antigo
- [ ] Instalei as novas dependências: `pip install -r requirements.txt`
- [ ] Rodei `python app.py` e acessei `http://wanderdeck.local:5000`
- [ ] Os botões funcionam no novo servidor
- [ ] Instalei como PWA no celular
- [ ] Testei alguns atalhos no PWA
- [ ] (Opcional) Deletei os arquivos antigos

---

## 📞 Suporte

Algo não funciona?

1. **Verifique os logs:** `python app.py` mostra erros
2. **Reinicar:** `Ctrl+C` e `python app.py`
3. **Limpar cache:** Ctrl+Shift+Delete no navegador
4. **Desinstalar PWA:** Settings → Apps → WanderDeck → Desinstalar

---

## 🚀 Próximos Passos

1. **Interface Desktop:** Crie uma GUI em Tkinter/PyQt para configurar botões graficamente
2. **Banco de Dados:** Use SQLite em vez de JSON para mais flexibilidade
3. **Dark/Light Mode:** O PWA já respeita `prefers-color-scheme`
4. **Ícones:** Crie PNGs customizados para cada botão

---

**Bem-vindo ao futuro do WanderDeck!** 🚀✨
