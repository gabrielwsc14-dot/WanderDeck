# 🧪 WanderDeck Pro — Teste Completo

Execute este teste para validar que tudo está funcionando.

---

## ✅ Checklist Pré-Requisitos

- [ ] Python 3.8+ instalado (`python --version`)
- [ ] Pip funcionando (`pip --version`)
- [ ] Celular na mesma WiFi que PC
- [ ] Arquivo `config.json` existe
- [ ] Arquivo `requirements.txt` existe

---

## 📊 Teste 1: Instalar Dependências

```bash
pip install -r requirements.txt
```

**Esperado:** Sem erros, mensagem: "Successfully installed"

**Se falhar:**
```bash
pip install --upgrade pip
pip install flask zeroconf pyautogui
```

---

## 🚀 Teste 2: Iniciar Servidor

```bash
python app.py
```

**Esperado:**
```
============================================================
  WanderDeck Pro — Servidor PWA
============================================================

✓ mDNS registrado: http://wanderdeck.local:5000
  IP local: http://192.168.1.XXX:5000

▸ Iniciando servidor na porta 5000...
▸ Abra no seu celular: http://wanderdeck.local:5000

⚠ Para parar o servidor: Pressione Ctrl+C
```

**Se falhar:**
```
[ERRO] Flask não instalado. Execute: pip install flask
```
→ Volte ao Teste 1

---

## 📱 Teste 3: Acessar no Celular

1. **Certifique-se:** Celular conectado na **mesma WiFi**
2. **Abra o navegador** no celular
3. **Digite:** `http://wanderdeck.local:5000`

**Esperado:**
- Página carrega em 1-2 segundos
- Vê "WanderDeck Pro" no cabeçalho
- Verde (●) ao lado do título (conectado)
- Grade de botões aparece

**Se não conectar:**
- Tente o IP local em vez de `.local`:  
  `http://192.168.1.XXX:5000`  
  (Substitua XXX pelo IP que aparece no terminal)

**Se a página não carrega:**
- Verifique se o PC e celular estão mesma WiFi
- Tente desativar firewall do Windows temporariamente
- Reinicie o servidor: `Ctrl+C` → `python app.py`

---

## 🎛️ Teste 4: Testar Atalho Simples

1. **No `config.json`**, verifique se botão 0 tem:
```json
"0": {"nome": "Copiar", "atalho": "ctrl+c", "imagem": ""}
```

2. **No navegador do celular**, clique no botão "Copiar"

**Esperado:**
- Botão muda para verde (sucesso)
- Vibração no celular (se suportado)
- Rodapé mostra: "Conectado • Toque em um botão"

**Se falhar:**
- Abra DevTools (F12) e verifique console do navegador
- Verifique logs do servidor (terminal)

---

## 🔗 Teste 5: Testar Programa

Configure um botão para abrir um programa comum:
```json
"1": {"nome": "Notepad", "atalho": "notepad", "imagem": ""}
```

**Clique no celular.**

**Esperado:**
- Notepad abre no PC
- Botão fica verde no celular

**Se não abrir:**
- Teste no PC: `python -c "import subprocess; subprocess.Popen('notepad')"`
- Se não funcionar aí, o programa nǃo está no PATH

---

## 🌐 Teste 6: Testar URL

Configure:
```json
"2": {"nome": "Google", "atalho": "https://google.com", "imagem": ""}
```

**Clique no celular.**

**Esperado:**
- Navegador padrão abre Google
- Botão fica verde

---

## 📲 Teste 7: Instalar como PWA

1. **No Android Chrome:**
   - Menu (três pontos) → "Instalar app"

2. **No iOS Safari:**
   - Ícone de compartilhamento → "Adicionar à Tela Inicial"

**Esperado:**
- App aparece na tela inicial
- Abre em tela cheia (sem barra do navegador)
- Funciona como app nativo

**Se não aparecer "Instalar":**
- Certifique-se que acessa via HTTP (não HTTPS)
- Tente em Chrome (não Safari/Firefox)

---

## 🎯 Teste 8: Verificar Responsividade

1. **No celular**, abra http://wanderdeck.local:5000
2. **Teste:**
   - Rotacionar tela (portrait → landscape)
   - Zoom (pinch)
   - Scroll

**Esperado:**
- Layout se adapta
- Botões redimensionam
- Sem overflow horizontal
- Sem lag em scroll

---

## 🔊 Teste 9: Vibração Háptica

Configure:
```json
"10": {"nome": "Vibrar", "atalho": "ctrl+c", "imagem": ""}
```

**Clique no botão no celular.**

**Esperado:**
- Tremida no celular (1-3 pulsos)

**Se não vibrar:**
- Verifique se vibração está ativada nas configurações do celular
- Nem todos os navegadores suportam (é opcional)

---

## ⚙️ Teste 10: Verificar Logs do Servidor

1. **Clique em um botão** no PWA
2. **Verifique terminal** do servidor PC

**Esperado:** Aparecer algo como:
```
INFO: GET /api/config HTTP/1.1
INFO: POST /api/executar/0 HTTP/1.1
INFO: Atalho executado: ctrl+c
```

**Se ver erros 404 ou 500:**
- Algo está errado nas rotas Flask
- Reinicie o servidor

---

## 🐌 Teste 11: Performance

Medir tempo de resposta:

```bash
# No PC, enquanto servidor roda:
curl -w "@timing.txt" -o /dev/null -s http://localhost:5000/api/ping
```

**Esperado:** < 100ms

**Se lento:**
- Desativar antivírus/firewall temporariamente
- Verificar se WiFi está congestionada
- Usar cabo Ethernet como alternativa

---

## 🔄 Teste 12: Reconexão

1. **Desative WiFi** no celular
2. **Aguarde 30 segundos**
3. **Reative WiFi**
4. **Clique em um botão**

**Esperado:**
- Ponto vermelho (●) em cima
- Status quebrado inicialmente
- Após alguns segundos, volta verde
- Botão funciona novamente

---

## 📝 Relatório de Teste

Preencha este template se encontrar problemas:

```
## Issue Report

**Ambiente:**
- Windows/Mac/Linux?
- Python versão: ?
- Celular: Android/iOS?
- Navegador: Chrome/Firefox/Safari?

**Problema:**
[Descrever brevemente]

**Steps to Reproduce:**
1. ...
2. ...
3. ...

**Esperado:**
[O que deveria acontecer]

**Atual:**
[O que acontece na verdade]

**Logs:**
[Colar de app.py window]

**Mensagens de erro:**
[Colar de console do navegador (F12)]
```

---

## ✨ Todos os Testes Passaram?

Parabéns! Seu WanderDeck está pronto! 🎉

**Próximos passos:**
1. Adicione seus atalhos favoritos ao `config.json`
2. Crie ícones customizados (44×44 PNG)
3. Compartilhe com amigos na rede
4. Instale como PWA no seu celular

---

## 🆘 Troubleshooting Rápido

| Problema | Solução |
|----------|---------|
| Não encontra `.local` | Use IP: `192.168.X.X:5000` |
| Atalho não funciona | Teste em PowerShell: `pyautogui.hotkey(...)` |
| Servidor não inicia | `pip install -r requirements.txt` |
| Celular vê "desconectado" | Mesmo WiFi? Firewall desativado? |
| PWA não instala | Acesse via HTTP (não HTTPS) |
| Página branca | F5 para recarregar. Limpar cache. |

---

**Boa sorte com seu novo painel de controle!** 🚀✨

Documentação: Veja `README.md` para mais detalhes.
