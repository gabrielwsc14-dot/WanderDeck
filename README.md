# 🎛️ WanderDeck Pro — PWA Edition

Controle seu PC via celular sobre WiFi local com uma interface moderna em glassmorphism. Sem internet necessária — tudo roda no seu hotspot local.

## 🚀 Setup Rápido

### 1️⃣ Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2️⃣ Iniciar o Servidor

```bash
python app.py
```

Você verá:
```
============================================================
  WanderDeck Pro — Servidor PWA
============================================================

✓ mDNS registrado: http://wanderdeck.local:5000
  IP local: http://192.168.1.100:5000

▸ Iniciando servidor na porta 5000...
▸ Abra no seu celular: http://wanderdeck.local:5000
```

### 3️⃣ Acessar no Celular

Abra no navegador do seu celular (na mesma rede WiFi):
```
http://wanderdeck.local:5000
```

Ou use o IP local:
```
http://192.168.1.100:5000
```

### 4️⃣ Instalar como PWA

1. No Android Chrome: Menu → **Instalar app**
2. No iOS Safari: Compartilhar → **Adicionar à Tela Inicial**

Agora parece um app nativo em tela cheia!

---

## 🛠️ Configurar Botões

Os botões são configurados no arquivo `config.json`:

```json
{
  "botoes": {
    "0": {
      "nome": "Meu Botão",
      "atalho": "ctrl+shift+s",
      "imagem": ""
    },
    "1": {
      "nome": "Chrome",
      "atalho": "chrome",
      "imagem": ""
    }
  }
}
```

### Tipos de Comandos Suportados

#### 1. **Atalhos de Teclado**
```json
"atalho": "ctrl+c"           // Copiar
"atalho": "alt+tab"          // Trocar janela
"atalho": "win+d"            // Desktop
"atalho": "shift+win+s"      // Screenshot
```

#### 2. **Abrir Programas**
```json
"atalho": "notepad"          // Programas comuns
"atalho": "chrome"
"atalho": "vscode"
"atalho": "firefox"
```

#### 3. **Caminhos Absolutos**
```json
"atalho": "C:\\Program Files\\7-Zip\\7zFM.exe"
```

#### 4. **URLs**
```json
"atalho": "https://google.com"
```

#### 5. **Abrir Pastas**
```json
"atalho": "explorer C:\\Users\\Documents"
```

---

## 🎨 Design & Interface

### Glassmorphism
- Fundo com blur e transparência (vidro fosco)
- Cores neutras: cinzas e pretos escuros
- Bordas sutis com detalhes em **ciano (#00d4aa)** e **verde neon (#1ade88)**

### Layout Responsivo
- **2 colunas** no mobile
- **3 colunas** em tablets
- **4 colunas** em desktop
- Buttons com `gap: 15px` e padding elegante
- Border radius: `12px`

### Animações
- **Transições suaves:** `all 0.2s ease`
- **Ao tocar:** `transform: scale(0.95)` (afunda levemente)
- **Feedback bem-sucedido:** Brilho ciano com checkmark
- **Feedback de erro:** Vibração e brilho vermelho

### Vibração Háptica
Quando você clica em um botão no celular:
- ✓ Sucesso: vibra 2x (feedback duplo)
- ✗ Erro: vibra 3x (feedback triplo)
- 📲 Normal: vibra 1x (toque simples)

---

## 📱 Compatibilidade

| Plataforma | Suporte | Notas |
|-----------|---------|-------|
| Android Chrome | ✅ Completo | Instala como PWA |
| iOS Safari | ✅ Completo | Modo standalone |
| Firefox Mobile | ✅ Completo | Sem PWA install |
| Desktop Chrome | ✅ Funciona | Use no localhost |
| Windows PC | ✅ Funciona | Veja `wanderdeck_pro.py` para GUI |

---

## 🔧 Troubleshooting

### ❌ "Não encontra wanderdeck.local"
1. Verifique se estão na **mesma WiFi**
2. Tente usar o **IP local** em vez do .local
3. Reinicie o servidor: `python app.py`

### ❌ "Atalho não funciona"
1. Verifique a sintaxe em `config.json`
2. Use sempre minúsculas: `ctrl`, não `Ctrl`
3. Teste no PC primeiro (abra um terminal e execute o comando)

### ❌ "PWA não instala"
1. Acesse via **HTTPS** (ou localhost): O servidor local USA HTTP
2. Adicione um certificado SSL se quiser HTTPS
3. No Android: Menu → Mais → Instalar app
4. No iOS: Compartilhar → Adicionar à Tela Inicial

### ❌ "Vibração não funciona"
- Vibração háptica requer suporte do dispositivo
- Nem todos os navegadores implementam `navigator.vibrate()`
- É opcional — o app funciona perfeitamente sem vibração

---

## 📜 Arquivo config.json

Você pode ter até **32 botões**. Cada um com:
- `nome`: Texto exibido no botão
- `atalho`: Comando a executar (atalho, programa ou URL)
- `imagem`: Caminho para ícone (PNG/JPG) — opcional

Exemplo completo:
```json
{
  "botoes": {
    "0": {"nome": "Copiar", "atalho": "ctrl+c", "imagem": ""},
    "1": {"nome": "Colar", "atalho": "ctrl+v", "imagem": ""},
    "2": {"nome": "Desfazer", "atalho": "ctrl+z", "imagem": ""},
    "3": {"nome": "Refazer", "atalho": "ctrl+y", "imagem": ""},
    "4": {"nome": "Chrome", "atalho": "chrome", "imagem": ""},
    "5": {"nome": "VSCode", "atalho": "code", "imagem": ""},
    "6": {"nome": "Google", "atalho": "https://google.com", "imagem": ""},
    "7": {"nome": "Documentos", "atalho": "explorer C:\\Users\\Documents", "imagem": ""}
  }
}
```

---

## 🔐 Segurança

- ✅ Roda apenas na LAN local (sem acesso à internet)
- ✅ Sem autenticação (confie na sua rede WiFi)
- ✅ Service Worker para cache offline
- ✅ `subprocess.Popen` seguro sem execução de shell malicioso

⚠️ **Nota:** Não exponha o servidor à internet pública. Use apenas em rede WiFi privada.

---

## 📁 Estrutura do Projeto

```
WanderDeck/
├── app.py                    # Servidor Flask principal
├── comandos.py              # Lógica de execução de comandos
├── config.json              # Configuração dos botões
├── requirements.txt         # Dependências Python
├── templates/
│   └── index.html           # Interface PWA
├── static/
│   ├── style.css           # Estilos (glassmorphism)
│   ├── script.js           # Lógica do front-end
│   └── manifest.json       # PWA manifest
└── README.md               # Este arquivo
```

---

## 🎯 Próximos Passos

### Interface Desktop (Opcional)
Se quiser uma GUI para configurar botões no PC, use `wanderdeck_pro.py` (versão anterior com Tkinter).

### Service Worker Offline
O app já tem suporte a offline. Para funcionar 100% offline, edite `script.js` e implemente cache de requisições.

### Ícones Personalizados
1. Crie imagens PNG (44×44px)
2. Adicione o caminho em `config.json`
3. Os ícones aparecem automaticamente no front-end

---

## 📝 Licença

Criado por **G. Wander** — Código aberto para uso pessoal.

---

## 💬 Suporte

Se tiver dúvidas ou problemas:
1. Verifique a conectividade WiFi
2. Restart do servidor: `Ctrl+C` e `python app.py`
3. Limpar cache do navegador (Ctrl+Shift+Delete)
4. Desinstalar PWA e reinstalar

---

**Aproveite seu novo painel de controle!** 🎛️✨
"# WanderDeck" 
"# WanderDeck" 
