# 🎯 WanderDeck Pro — Guia de Uso

## 📋 Estrutura do Projeto

```
WanderDeck/
├── start_server.py              ← EXECUTAR PARA INICIAR O SERVIDOR
├── wanderdeck_config.py         ← Configurador de Atalhos (opção gráfica)
├── start_server.bat             ← Inicia servidor (Windows com interface)
├── start_server.vbs             ← Inicia servidor silenciosamente
├── setup_autostart.bat          ← Configura inicialização automática no Windows
│
├── config.json                  ← Configuração de botões (gerado automaticamente)
├── requirements.txt             ← Dependências do projeto
│
└── sistemas/
    └── editor_botoes/           ← Sistema de edição de botões
        ├── config/              ← Pasta para configurações
        ├── static/              ← CSS, JS
        │   ├── editor.js
        │   ├── style.css
        │   └── script.js
        └── templates/           ← HTML
            └── editor.html
```

---

## 🚀 Como Usar

### 1️⃣ **Instalação de Dependências**

Execute uma única vez na pasta do projeto:

```bash
pip install -r requirements.txt
```

---

### 2️⃣ **Iniciar o Servidor**

**Opção A (Recomendado — Interface amigável):**
```bash
start_server.bat
```
- Inicia o servidor silenciosamente
- Abre automaticamente o navegador em `http://wanderdeck.local:5000`

**Opção B (Linha de comando):**
```bash
python start_server.py
```

---

### 3️⃣ **Configurar Atalhos**

Execute em qualquer momento (mesmo com o servidor rodando):

```bash
python wanderdeck_config.py
```

Isso abre a interface para:
- Adicionar nome aos botões
- Capturar atalhos (Win+E, Alt+F1, etc.)
- Selecionar imagens (convertidas para base64)

> **💡 Dica:** As imagens são convertidas para base64, então funcionam em qualquer dispositivo na rede!

---

### 4️⃣ **Acessar de Outros Dispositivos**

#### Via Hotspot do PC:
1. Ative o Hotspot do Windows
2. Conecte o celular e abra o navegador
3. Acesse: `http://wanderdeck.local:5000`

#### Via USB Tethering:
1. Conecte o celular via USB
2. Ative "Depuração USB" / "Tethering"
3. No navegador do celular, acesse: `http://wanderdeck.local:5000`

#### Via Wi-Fi do Roteador:
1. Conecte o PC à Wi-Fi
2. Conecte o celular à mesma Wi-Fi
3. Acesse: `http://wanderdeck.local:5000`

> **Todos os métodos funcionam com o mesmo endereço!** 🎉

---

### 5️⃣ **Iniciar Automaticamente no Windows** ⚙️

Execute **uma única vez** com privilégios de administrador:

```bash
setup_autostart.bat
```

Depois disso:
- ✓ O servidor iniciará automaticamente quando o Windows ligar
- ✓ Sem mostrar janela de terminal
- ✓ Para desativar, vá em: `Executar (Win+R)` → `shell:startup` → delete o atalho

---

## 📱 **Usando no Navegador**

### Hub Central (Página Inicial)
```
http://wanderdeck.local:5000/
```
Mostra todos os sistemas disponíveis

### Editor de Botões
```
http://wanderdeck.local:5000/editor
```
Interface gráfica para configurar e testar botões

---

## 🔐 URLs da API (Referência)

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/` | GET | Página hub central |
| `/editor` | GET | Interface do editor |
| `/api/botoes` | GET | Lista todos os botões |
| `/api/botoes/<id>` | GET | Dados de um botão |
| `/api/botoes/<id>` | POST | Salva dados de um botão |
| `/api/executar/<id>` | POST | Executa o atalho de um botão |
| `/api/ping` | GET | Verifica conectividade |

---

## 🛠️ **Expandindo com Novos Sistemas**

Quer adicionar mais páginas/sistemas? Crie uma pasta em `sistemas/`:

```
sistemas/
├── editor_botoes/      ← (atual)
├── monitor/            ← (novo sistema)
├── automacao/          ← (outro sistema)
└── relatorios/         ← (e assim por diante)
```

Cada sistema terá sua própria estrutura de arquivos e será acessível via:
- `http://wanderdeck.local:5000/monitor`
- `http://wanderdeck.local:5000/automacao`
- etc.

---

## 🐛 **Troubleshooting**

### "Falha ao conectar em wanderdeck.local"
- Verifique se `zeroconf` está instalado: `pip install zeroconf`
- Como alternativa, use o IP local: `http://192.168.0.XX:5000`
- Confirme que celular e PC estão na mesma rede

### "A porta 5000 já está em uso"
- Edite `start_server.py` e mude `FLASK_PORT = 5000` para outra porta (ex: 5001)

### "Erro ao executar atalho"
- Certifique-se de estar usando sintaxe correta: `ctrl+shift+a`
- Verifique se o programa alvo permite automação de teclado

---

## 📲 **Instalando como App Mobile**

No seu celular:
1. Abra `http://wanderdeck.local:5000`
2. Toque no menu (⋮) do Chrome
3. Selecione "Adicionar à tela inicial"
4. Escolha as imagens e nomes
5. Agora é um app! Acesso rápido como se fosse nativo

---

## ✅ Conclusão

Você agora tem um servidor WanderDeck operacional que:
- ✓ Funciona em **Wi-Fi, Hotspot e USB Tethering** simultaneamente
- ✓ Acessível via **um único nome**: `wanderdeck.local`
- ✓ Inicia **automaticamente** no Windows
- ✓ **Sem terminal visível** na tela
- ✓ **Escalável** para múltiplos sistemas futuros

🎉 Aproveite!
