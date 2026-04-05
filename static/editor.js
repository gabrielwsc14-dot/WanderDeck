// =============================================================================
// WanderDeck Pro — Editor de Botões (JavaScript)
// Captura de Teclas + Edição em Tempo Real
// =============================================================================

const API_BASE = "/api";
const TOTAL_BUTTONS = 32;

let botaoAtual = 0;
let capturando = false;
let teclasCapturadas = [];

// ─── INICIALIZAÇÃO ────────────────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", async () => {
    await carregarBotoes();
    configurarEventos();
});

// ─── CARREGAR BOTÕES DA API ───────────────────────────────────────────────

async function carregarBotoes() {
    try {
        const response = await fetch(`${API_BASE}/botoes`);
        const data = await response.json();

        const grid = document.getElementById("button-grid");
        grid.innerHTML = "";

        data.botoes.forEach((botao) => {
            const item = document.createElement("div");
            item.className = "editor-grid-item";
            if (botao.id === botaoAtual) item.classList.add("active");

            // Criar contêiner flexível
            const container = document.createElement("div");
            container.style.display = "flex";
            container.style.flexDirection = "column";
            container.style.alignItems = "center";
            container.style.justifyContent = "center";
            container.style.width = "100%";
            container.style.height = "100%";
            container.style.gap = "4px";

            // Verificar se é uma imagem base64
            const isBase64Image = botao.imagem && botao.imagem.startsWith("data:");

            if (isBase64Image) {
                const img = document.createElement("img");
                img.src = botao.imagem;
                img.style.maxWidth = botao.nome ? "40px" : "100%";
                img.style.maxHeight = botao.nome ? "40px" : "100%";
                img.style.objectFit = "contain";
                img.style.transition = "all 0.2s";
                container.appendChild(img);
            } else if (botao.imagem) {
                // Emoji ou texto como ícone
                const icon = document.createElement("div");
                icon.textContent = botao.imagem || "📌";
                icon.style.fontSize = botao.nome ? "24px" : "48px";
                icon.style.lineHeight = "1";
                container.appendChild(icon);
            }

            // Adicionar nome se existir
            if (botao.nome) {
                const nome = document.createElement("div");
                nome.textContent = botao.nome;
                nome.style.fontSize = "10px";
                nome.style.color = "#a0a0d0";
                nome.style.wordBreak = "break-word";
                nome.style.maxWidth = "100%";
                container.appendChild(nome);
            } else if (!botao.imagem) {
                // Se não há nome nem imagem, mostrar ID padrão
                const nome = document.createElement("div");
                nome.textContent = `Botão ${botao.id}`;
                nome.style.fontSize = "10px";
                nome.style.color = "#a0a0d0";
                container.appendChild(nome);
            }

            item.appendChild(container);

            item.addEventListener("click", () => {
                selecionarBotao(botao.id);
            });

            grid.appendChild(item);
        });

        // Carregar dados do primeiro botão
        await carregarFormulario(botaoAtual);
    } catch (error) {
        console.error("Erro ao carregar botões:", error);
        mostrarStatus("Erro ao carregar botões", "error");
    }
}

// ─── SELECIONAR BOTÃO ─────────────────────────────────────────────────────

async function selecionarBotao(id) {
    botaoAtual = id;
    await carregarBotoes();
    await carregarFormulario(id);
}

// ─── CARREGAR FORMULÁRIO COM DADOS DO BOTÃO ──────────────────────────────

async function carregarFormulario(id) {
    try {
        const response = await fetch(`${API_BASE}/botoes/${id}`);
        const botao = await response.json();

        document.getElementById("button-id").value = botao.id;
        document.getElementById("button-name").value = botao.nome;
        document.getElementById("button-hotkey").value = botao.atalho;
        document.getElementById("button-icon").value = botao.imagem;

        // Atualizar preview
        atualizarPreview();

        // Limpar status de captura
        document.getElementById("capture-status").textContent = "Pronto para capturar";
        document.getElementById("capture-status").className = "capture-status";
        capturando = false;
        teclasCapturadas = [];
    } catch (error) {
        console.error("Erro ao carregar botão:", error);
    }
}

// ─── CONFIGURAR EVENTOS ───────────────────────────────────────────────────

function configurarEventos() {
    const captureBtn = document.getElementById("capture-button");
    const saveBtn = document.getElementById("save-button");
    const clearBtn = document.getElementById("clear-button");
    const saveAllBtn = document.getElementById("save-all-button");
    const nameInput = document.getElementById("button-name");
    const iconInput = document.getElementById("button-icon");

    // Captura de Teclas
    captureBtn.addEventListener("click", iniciarCaptura);

    // Salvar Botão Individual
    saveBtn.addEventListener("click", salvarBotao);

    // Limpar Formulário
    clearBtn.addEventListener("click", limparFormulario);

    // Salvar Todos (recarregar config)
    saveAllBtn.addEventListener("click", salvarTodos);

    // Preview em Tempo Real
    nameInput.addEventListener("input", atualizarPreview);
    iconInput.addEventListener("input", atualizarPreview);
}

// ─── INICIAR CAPTURA DE TECLAS ────────────────────────────────────────────

function iniciarCaptura() {
    if (capturando) return;

    capturando = true;
    teclasCapturadas = [];

    const btn = document.getElementById("capture-button");
    const status = document.getElementById("capture-status");

    btn.classList.add("capturing");
    btn.textContent = "🛑 Capturando...";

    status.className = "capture-status capturing";
    status.textContent = "Pressione as teclas desejadas...";

    // Capturar eventos de teclado
    document.addEventListener("keydown", manipularTelaCapturando, true);

    // Capturar eventos de mouse (clique em qualquer lugar para finalizar)
    document.addEventListener("mousedown", finalizarCaptura, { once: true });

    // Timeout de 5 segundos
    setTimeout(() => {
        if (capturando) finalizarCaptura();
    }, 5000);
}

// ─── MANIPULAR TECLA DURANTE CAPTURA ──────────────────────────────────────

function manipularTelaCapturando(event) {
    if (!capturando) return;

    event.preventDefault();
    event.stopPropagation();

    // Mapear teclas especiais para nomes legíveis
    const teclaEspecialMap = {
        "Control": "ctrl",
        "Shift": "shift",
        "Alt": "alt",
        "Meta": "win",
        " ": "space",
        "Enter": "return",
        "Backspace": "backspace",
        "Delete": "delete",
        "Tab": "tab",
        "Escape": "escape",
        "Home": "home",
        "End": "end",
        "PageUp": "pageup",
        "PageDown": "pagedown",
        "ArrowUp": "up",
        "ArrowDown": "down",
        "ArrowLeft": "left",
        "ArrowRight": "right",
        "F1": "f1", "F2": "f2", "F3": "f3", "F4": "f4",
        "F5": "f5", "F6": "f6", "F7": "f7", "F8": "f8",
        "F9": "f9", "F10": "f10", "F11": "f11", "F12": "f12",
    };

    // Resetar teclas capturadas a cada novo evento keydown
    // Isso permite capturar combinações como Ctrl+Shift+A
    teclasCapturadas = [];

    // Adicionar modificadores na ordem padrão
    if (event.ctrlKey) teclasCapturadas.push("ctrl");
    if (event.shiftKey) teclasCapturadas.push("shift");
    if (event.altKey) teclasCapturadas.push("alt");
    if (event.metaKey) teclasCapturadas.push("win");

    // Obter a tecla pressionada
    let tecla = event.key;

    // NÃO é uma tecla modificadora solitária?
    if (!["Control", "Shift", "Alt", "Meta"].includes(event.key)) {
        // Mapetar tecla especial ou usar a tecla como está
        if (teclaEspecialMap[event.key]) {
            tecla = teclaEspecialMap[event.key];
        } else if (tecla === " ") {
            tecla = "space";
        } else {
            // Para letras e números, usar minúscula
            tecla = event.key.toLowerCase();
        }

        teclasCapturadas.push(tecla);

        // Finalizar captura (usuário pressionou uma tecla + modificadores)
        finalizarCaptura();
        return;
    }

    // Se chegou aqui, é apenas modificador (Ctrl, Shift, Alt, Win)
    // Mostrar status mas NÃO finalizar (esperando mais teclas)
    const atalho = teclasCapturadas.length > 0 ? teclasCapturadas.join("+") : "Segure +";
    document.getElementById("capture-status").textContent = `Capturando: ${atalho}`;
}

// ─── FINALIZAR CAPTURA ────────────────────────────────────────────────────

function finalizarCaptura() {
    if (!capturando) return;

    capturando = false;

    document.removeEventListener("keydown", manipularTelaCapturando, true);

    const btn = document.getElementById("capture-button");
    const status = document.getElementById("capture-status");
    const hotkeyInput = document.getElementById("button-hotkey");

    btn.classList.remove("capturing");
    btn.textContent = "🎯 Capturar";

    if (teclasCapturadas.length > 0) {
        const atalho = teclasCapturadas.join("+");
        hotkeyInput.value = atalho;

        status.className = "capture-status success";
        status.textContent = `✓ Capturado: ${atalho}`;

        // Voltar ao normal em 2 segundos
        setTimeout(() => {
            status.className = "capture-status";
            status.textContent = "Pronto para capturar";
        }, 2000);

        // Atualizar preview
        atualizarPreview();
    } else {
        status.className = "capture-status";
        status.textContent = "Nenhuma tecla capturada";
    }

    teclasCapturadas = [];
}

// ─── ATUALIZAR PREVIEW ────────────────────────────────────────────────────

function atualizarPreview() {
    const nome = document.getElementById("button-name").value || "Novo Botão";
    const iconValue = document.getElementById("button-icon").value || "📌";
    const isBase64Image = iconValue.startsWith("data:");

    const previewIconEl = document.getElementById("preview-icon");
    const previewNameEl = document.getElementById("preview-name");

    // Limpar conteúdo anterior
    previewIconEl.innerHTML = "";
    previewNameEl.textContent = nome;

    if (isBase64Image) {
        // Criar e mostrar imagem base64
        const img = document.createElement("img");
        img.src = iconValue;
        img.style.maxWidth = document.getElementById("button-name").value.trim() ? "48px" : "80px";
        img.style.maxHeight = document.getElementById("button-name").value.trim() ? "48px" : "80px";
        img.style.objectFit = "contain";
        previewIconEl.appendChild(img);
    } else {
        // Mostrar emoji ou texto
        previewIconEl.textContent = iconValue;
        previewIconEl.style.fontSize = document.getElementById("button-name").value.trim() ? "32px" : "64px";
    }
}

// ─── SALVAR BOTÃO ─────────────────────────────────────────────────────────

async function salvarBotao() {
    const id = parseInt(document.getElementById("button-id").value);
    const nome = document.getElementById("button-name").value.trim();
    const atalho = document.getElementById("button-hotkey").value.trim();
    const imagem = document.getElementById("button-icon").value.trim();

    if (!nome) {
        mostrarStatus("⚠ Nome é obrigatório", "error");
        return;
    }

    if (!atalho) {
        mostrarStatus("⚠ Atalho é obrigatório", "error");
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/botoes/${id}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                nome: nome,
                atalho: atalho,
                imagem: imagem
            })
        });

        const data = await response.json();

        if (data.ok) {
            mostrarStatus(`✓ Botão ${id} salvo com sucesso`, "success");
            await carregarBotoes();
        } else {
            mostrarStatus(`✗ Erro: ${data.erro}`, "error");
        }
    } catch (error) {
        console.error("Erro ao salvar botão:", error);
        mostrarStatus("Erro ao salvar botão", "error");
    }
}

// ─── LIMPAR FORMULÁRIO ────────────────────────────────────────────────────

function limparFormulario() {
    document.getElementById("button-name").value = "";
    document.getElementById("button-hotkey").value = "";
    document.getElementById("button-icon").value = "";
    atualizarPreview();
    mostrarStatus("Formulário limpo", "success");
}

// ─── SALVAR TUDO (Recarregar config) ──────────────────────────────────────

async function salvarTodos() {
    mostrarStatus("✓ Todas as alterações foram salvas!", "success");
    setTimeout(() => {
        window.location.reload();
    }, 1500);
}

// ─── MOSTRAR STATUS ────────────────────────────────────────────────────────

function mostrarStatus(mensagem, tipo = "info") {
    // Criar alerta flutuante
    const alerta = document.createElement("div");
    alerta.textContent = mensagem;
    alerta.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: ${tipo === "success" ? "rgba(26, 222, 136, 0.2)" : "rgba(233, 69, 96, 0.2)"};
        border: 1px solid ${tipo === "success" ? "#1ade88" : "#e94560"};
        color: ${tipo === "success" ? "#1ade88" : "#e94560"};
        padding: 12px 16px;
        border-radius: 8px;
        font-size: 14px;
        z-index: 9999;
        animation: slideIn 0.3s ease-out;
    `;

    document.body.appendChild(alerta);

    setTimeout(() => {
        alerta.style.animation = "slideOut 0.3s ease-out";
        setTimeout(() => alerta.remove(), 300);
    }, 2500);
}

// ─── ANIMAÇÕES CSS ────────────────────────────────────────────────────────

const style = document.createElement("style");
style.textContent = `
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(100px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }

    @keyframes slideOut {
        from {
            opacity: 1;
            transform: translateX(0);
        }
        to {
            opacity: 0;
            transform: translateX(100px);
        }
    }
`;

document.head.appendChild(style);
