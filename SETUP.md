# 🚀 WanderDeck Pro — Instalação Rápida

## ⚡ Instalação em 3 Passos

### 1️⃣ Instalar Python (Se não tiver)

[Faça download aqui](https://www.python.org/downloads/) — Desça até encontrar "Windows Installer" e baixe

Ao instalar, **MARQUE "Add Python to PATH"** ✅

### 2️⃣ Instalar Dependências

```cmd
python install_deps.bat
```

Duplo-clique ou execute no CMD. Vai instalar: Flask, Zeroconf, Psutil, PyAutoGUI

**Nota:** Execute isso UM A VEZ. Depois nunca mais precisa.

### 3️⃣ Iniciar WanderDeck

```cmd
python start_all.bat
```

Ou duplo-clique em `start_all.bat`

3 janelas devem abrir em segundos (não 5 minutos!)

---

## 🌐 Como Acessar

### Via mDNS (.local) — Recomendado

No seu celular/PC, abra um navegador e acesse:

```
http://hub.local:5000
```

Pronto! Você vê os 3 botões (Editor, Monitor)

### Via IP — Se mDNS não funcionar

1. No seu PC, abra CMD e digite:
   ```cmd
   ipconfig
   ```

2. Procure por "IPv4 Address" — algo como `192.168.1.100`

3. No celular, acesse:
   ```
   http://SEU_IP:5000
   ```

---

## 📱 Conectar pelo USB Tethering

1. Conecte o celular no PC com cabo USB
2. Nas Configurações do celular → USB Tethering (ativar)
3. No celular, abra navegador e acesse `http://hub.local:5000`
4. Pronto!

---

## ✅ Checklist

- [ ] Python instalado ({python --version} no CMD)
- [ ] Dependências instaladas ({python install_deps.bat} executado)
- [ ] WanderDeck iniciado ({start_all.bat} executado)
- [ ] 3 janelas de comando abertas (hub, editor, monitor)
- [ ] Navegador abrindo `http://hub.local:5000`

---

## 🚨 Problemas?

### Hub não abre (porta 5000)

1. Verifique firewall:
   ```cmd
   netstat -ano | findstr :5000
   ```
   Se aparecer algo, a porta está em uso.

2. Tente usar IP direto: `http://192.168.1.XXX:5000`

3. Reinicie o roteador WiFi

### mDNS não funciona (quer .local mas não abre)

Use IP direto: `http://SEU_IP:5000`

### Python não é reconhecido (CMD)

Reinstale Python e MARQUE "Add Python to PATH"

---

**Enjoy! 🎮📱**
