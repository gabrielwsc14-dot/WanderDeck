# 🎨 Guia de Ícones — WanderDeck Pro

Este arquivo ajuda você a criar/usar ícones para os botões e para o PWA.

---

## 📱 Tamanhos Necessários

### Para PWA (obrigatório)
```
icon-192.png   (192×192 pixels)  - Home screen (Android)
icon-512.png   (512×512 pixels)  - Splash screen (iOS)
```

### Para Botões (opcional)
```
44×44 pixels   - Ideal para botões
Qualquer tamanho - O navegador redimensiona
```

---

## 📁 Onde Colocar

```
WanderDeck/
└─ static/
   ├─ icon-192.png    ← PWA icon pequeno
   ├─ icon-512.png    ← PWA icon grande
   ├─ icon-maskable-192.png    ← Alternativo
   └─ icon-maskable-512.png    ← Alternativo
```

---

## 🎯 Como Criar Ícones

### Opção 1: Usar Ferramentas Online

**Recomendado:** https://www.favicon-generator.org/

1. Upload sua imagem (PNG, JPG, SVG)
2. Gere múltiplos tamanhos
3. Download `.zip`
4. Coloque em `static/`

### Opção 2: Python + PIL

```python
from PIL import Image

# Abrir imagem original
img = Image.open("logo.png")

# Redimensionar para 192px
img_192 = img.resize((192, 192), Image.Resampling.LANCZOS)
img_192.save("static/icon-192.png")

# Redimensionar para 512px
img_512 = img.resize((512, 512), Image.Resampling.LANCZOS)
img_512.save("static/icon-512.png")

print("Ícones criados!")
```

### Opção 3: ImageMagick (CLI)

```bash
convert logo.png -resize 192x192 icon-192.png
convert logo.png -resize 512x512 icon-512.png
```

### Opção 4: Adobe/Figma

Se tiver acesso a ferramentas profissionais, crie lá e export em PNG.

---

## 🖼️ Design Recomendado

### Cores (conforme tema WanderDeck)
```
Fundo: #0f0f1a (escuro)
Accent: #00d4aa (ciano) ou #1ade88 (verde)
```

### Forma
- Quadrado com bordas suaves (24px raio)
- OU circular
- OU usar símbolo do seu gost

### Exemplo ASCII
```
+─────────────────+
│                 │
│      🎛️        │
│                 │
+─────────────────+
```

---

## 🔗 Ícones para Botões Individuais

### Em config.json

```json
{
  "botoes": {
    "0": {
      "nome": "Copiar",
      "atalho": "ctrl+c",
      "imagem": "static/icons/copy.png"
    }
  }
}
```

### Formato Suportados
- PNG (recomendado)
- JPG/JPEG
- GIF
- SVG (alguns navegadores)

### Tamanhos Recomendados
```
44×44 px   - Ideal para botões
64×64 px   - Mais genroso
96×96 px   - Muito grande
```

---

## 📊 Ícones Unicode (Alternativa Fácil)

Se não tiver ícones visuais, use emojis/ Unicode!

```json
"nome": "📋 Copiar"
"nome": "🌐 Chrome"
"nome": "💾 Salvar"
"nome": "🔊 Volume +"
"nome": "▶️ Play"
"nome": "🎨 Paint"
"nome": "📁 Pasta"
"nome": "⚙️ Configuração"
```

---

## 🎨 Gerar Ícone do Tipo Data-URI

Se preferir não ter arquivo:

```python
import base64
from PIL import Image
import io

img = Image.new("RGB", (192, 192), color=(15, 15, 26))
# ... desenhar no `img`

buffered = io.BytesIO()
img.save(buffered, format="PNG")
data_uri = "data:image/png;base64," + base64.b64encode(buffered.getvalue()).decode()

print(data_uri)
# Copie para config.json
```

---

## 🔄 Tamanhos PWA

### Baseline
```
192×192  - Android homescreen
512×512  - Android splash screen
```

### Adicionais (opcional)
```
96×96    - Tablet
128×128  - Desktop shortcut
256×256  - Intermediate
384×384  - Intermediate+
```

### Com Maskable (Android 12+)
```
icon-maskable-192.png
icon-maskable-512.png
```

Verifique `manifest.json` para referências.

---

## 📦 Exemplo Completo

### Estrutura
```
static/
├─ icon-192.png          ← PWA
├─ icon-512.png          ← PWA
├─ icons/                ← Botões
│  ├─ copy.png
│  ├─ paste.png
│  ├─ chrome.png
│  ├─ calculator.png
│  └─ ...
└─ style.css
```

### config.json
```json
{
  "botoes": {
    "0": {
      "nome": "📋 Copiar",
      "atalho": "ctrl+c",
      "imagem": "static/icons/copy.png"
    },
    "1": {
      "nome": "📌 Colar",
      "atalho": "ctrl+v",
      "imagem": "static/icons/paste.png"
    },
    "2": {
      "nome": "🌐 Chrome",
      "atalho": "chrome",
      "imagem": "static/icons/chrome.png"
    }
  }
}
```

---

## 🎨 Boas Práticas

✅ **Faça:**
- Use PNG com fundo transparente (RGBA)
- Tamanhos quadrados (todas as dimensões iguais)
- Margens internas (padding ~20%)
- Cores que contrastam com fundo #0f0f1a
- Testes em celular antes de distribuir

❌ **Evite:**
- JPG (sem transparência)
- Ícones muito pequenos (< 32px)
- Muito detalhado (fica só "borrão")
- Cores muito claras (desaparece no fundo escuro)
- Arquivos gigantes (optimize PNG)

---

## 🛠️ Ferramentas Gratuitas

| Ferramenta | URL | Uso |
|-----------|-----|-----|
| **TinyPNG** | tinypng.com | Comprimir PNG |
| **Favicon Generator** | favicon-generator.org | Gerar ícones |
| **Adobe Express** | express.adobe.com | Design online |
| **Figma** | figma.com | Design profissional |
| **GIMP** | gimp.org | Editor desktop |
| **Inkscape** | inkscape.org | Vetorial desktop |

---

## 📋 Checklist de Ícones

- [ ] PWA icon-192.png (192×192)
- [ ] PWA icon-512.png (512×512)
- [ ] (Optional) icon-maskable-192.png
- [ ] (Optional) icon-maskable-512.png
- [ ] Botões com ícones (44×44 cada)
- [ ] Todos em `static/`
- [ ] Referenciados em config.json
- [ ] Teste no celular
- [ ] PNGs otimizados

---

## 🚀 Próximo Passo

Depois de adicionar ícones:

1. Recarregue página no celular (F5)
2. Verifique se aparecem nos botões
3. PWA mostrará ícone na home screen

Pronto! Seu WanderDeck está visualmente completo.

---

**Dica:** Comece com emojis/unicode e adicione ícones customizados depois! 🎨✨
