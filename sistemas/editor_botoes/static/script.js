// =============================================================================
// WanderDeck Pro — JavaScript (Frontend Logic)
// =============================================================================

// Elementos do DOM
const grade = document.getElementById('grade');
const loading = document.getElementById('loading');
const statusDot = document.getElementById('status-dot');
const footerMessage = document.getElementById('footer-message');

// Variáveis globais
let totalBotoes = 0;
let botoes = [];
let isOnline = false;
let pingInterval = null;

// ─── INICIALIZAÇÃO ────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', inicializar);

// Detectar quando o app entra em foreground (PWA)
document.addEventListener('visibilitychange', () => {
    if (!document.hidden) {
        // Volta do background, fazer ping
        verificarConexao();
    }
});

async function inicializar() {
    console.log('🚀 Inicializando WanderDeck...');
    
    // Registrar Service Worker para PWA
    if ('serviceWorker' in navigator) {
        try {
            // Criar SW inline se não existir
            await registrarServiceWorker();
        } catch (err) {
            console.log('⚠ Service Worker não disponível:', err);
        }
    }
    
    // Carregar configuração dos botões
    await carregarBotoes();
    
    // Iniciar ping de conectividade
    verificarConexao();
    pingInterval = setInterval(verificarConexao, 10000); // A cada 10 segundos
    
    // Limpar interval quando a aba é fechada
    window.addEventListener('beforeunload', () => {
        if (pingInterval) clearInterval(pingInterval);
    });
}

// ─── SERVICE WORKER (PWA) ─────────────────────────────────────────────────

async function registrarServiceWorker() {
    // Se não houver um sw.js, criar um dinamicamente
    const swCode = `
self.addEventListener('install', (e) => {
    self.skipWaiting();
});

self.addEventListener('activate', (e) => {
    e.waitUntil(clients.claim());
});

self.addEventListener('fetch', (e) => {
    // Apenas cache para arquivos estáticos
    if (e.request.url.includes('.css') || e.request.url.includes('.js')) {
        e.respondWith(
            fetch(e.request).catch(() => new Response('Offline'))
        );
    } else {
        e.respondWith(fetch(e.request));
    }
});
    `;
    
    try {
        const blob = new Blob([swCode], { type: 'application/javascript' });
        const swUrl = URL.createObjectURL(blob);
        await navigator.serviceWorker.register(swUrl, { scope: '/' });
        console.log('✓ Service Worker registrado');
    } catch (err) {
        console.log('⚠ Falha ao registrar SW:', err);
    }
}

// ─── CARREGAR BOTÕES ──────────────────────────────────────────────────────

async function carregarBotoes() {
    try {
        const response = await fetch('/api/config', { cache: 'no-store' });
        
        if (!response.ok) throw new Error('Falha ao carregar config');
        
        const data = await response.json();
        botoes = data.botoes || [];
        totalBotoes = botoes.length;
        
        renderizarGrade();
        loading.classList.add('loading--hidden');
        
        console.log(`✓ ${totalBotoes} botões carregados`);
        
    } catch (err) {
        console.error('❌ Erro ao carregar botões:', err);
        footerMessage.textContent = 'Erro ao carregar botões do servidor';
        loading.innerHTML = '<p style="color: #e94560;">Erro de conexão</p>';
    }
}

// ─── RENDERIZAR GRADE ─────────────────────────────────────────────────────

function renderizarGrade() {
    grade.innerHTML = '';
    
    botoes.forEach((botao) => {
        const card = document.createElement('button');
        card.className = 'card';
        card.id = `btn-${botao.id}`;
        card.setAttribute('data-botao-id', botao.id);
        card.setAttribute('data-atalho', botao.atalho || '');
        
        // Se houver atalho configurado, mostrar no title
        if (botao.atalho) {
            card.title = `Atalho: ${botao.atalho}`;
        }
        
        // Conteúdo do card
        let conteudo = '';
        
        if (botao.imagem) {
            conteudo += `<img src="${botao.imagem}" alt="${botao.nome}" class="card__image">`;
        }
        
        conteudo += `<span class="card__label">${botao.nome || `Botão ${botao.id + 1}`}</span>`;
        
        card.innerHTML = conteudo;
        
        // Event listeners
        card.addEventListener('click', () => executarBotao(botao.id, card));
        
        grade.appendChild(card);
    });
}

// ─── EXECUTAR BOTÃO ───────────────────────────────────────────────────────

async function executarBotao(botaoId, element) {
    const atalho = element.getAttribute('data-atalho');
    
    if (!atalho) {
        mostrarFeedback(element, 'error', 'Nenhum atalho configurado');
        return;
    }
    
    if (!isOnline) {
        mostrarFeedback(element, 'error', 'Servidor desconectado');
        return;
    }
    
    // Vibração háptica
    vibrar(50);
    
    // Remover estados anteriores
    element.classList.remove('state-success', 'state-error');
    
    try {
        const response = await fetch(`/api/executar/${botaoId}`, {
            method: 'POST',
            cache: 'no-store'
        });
        
        if (response.ok) {
            const data = await response.json();
            mostrarFeedback(element, 'success', '✓ Executado');
            vibrar([50, 30, 50]); // Vibração dupla para sucesso
            console.log(`✓ Botão ${botaoId} executado`, data);
        } else {
            mostrarFeedback(element, 'error', '❌ Erro na execução');
            vibrar([100, 30, 100, 30, 100]); // Vibração de erro
        }
        
    } catch (err) {
        console.error(`❌ Erro ao executar botão ${botaoId}:`, err);
        mostrarFeedback(element, 'error', 'Erro de conexão');
        vibrar([100, 30, 100]); // Vibração de erro
    }
}

// ─── FEEDBACK VISUAL ──────────────────────────────────────────────────────

function mostrarFeedback(element, tipo, mensagem) {
    // Aplicar classe de estado
    element.classList.remove('state-success', 'state-error');
    element.classList.add(tipo === 'success' ? 'state-success' : 'state-error');
    
    // Mostrar mensagem no rodapé se houver erro
    if (tipo === 'error') {
        footerMessage.textContent = mensagem;
    }
    
    // Remover estados após animação
    setTimeout(() => {
        element.classList.remove('state-success', 'state-error');
        if (tipo !== 'error') {
            verificarConexao(); // Atualizar mensagem normal
        }
    }, 700);
}

// ─── VIBRAÇÃO HÁPTICA ─────────────────────────────────────────────────────

function vibrar(pattern = 50) {
    if (!navigator.vibrate) {
        console.log('⚠ Vibração háptica não suportada');
        return;
    }
    
    try {
        navigator.vibrate(pattern);
    } catch (err) {
        console.log('⚠ Erro ao vibrar:', err);
    }
}

// ─── VERIFICAR CONEXÃO ────────────────────────────────────────────────────

async function verificarConexao() {
    try {
        const response = await fetch('/api/ping', {
            method: 'GET',
            cache: 'no-store',
            timeout: 5000
        });
        
        if (response.ok) {
            setOnline(true);
        } else {
            throw new Error('Resposta inválida');
        }
        
    } catch (err) {
        setOnline(false);
    }
}

function setOnline(online) {
    isOnline = online;
    
    if (online) {
        statusDot.className = 'status-dot online';
        footerMessage.textContent = 'Conectado • Toque em um botão para executar';
        console.log('✓ Conectado ao servidor');
    } else {
        statusDot.className = 'status-dot offline';
        footerMessage.textContent = 'Desconectado do servidor • Verifique a rede';
        console.log('✗ Desconectado do servidor');
    }
}

// ─── INSTALAR PWA ─────────────────────────────────────────────────────────

let deferredPrompt;

window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredPrompt = e;
    console.log('📲 PWA pronta para instalar');
});

window.addEventListener('appinstalled', () => {
    console.log('✓ PWA instalada como app');
    deferredPrompt = null;
});

// ─── DARK MODE / LIGHT MODE (RESPEITANDO PREFERÊNCIA) ────────────────────

function configurarTema() {
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const prefersLight = window.matchMedia('(prefers-color-scheme: light)').matches;
    
    if (prefersLight) {
        document.documentElement.setAttribute('data-theme', 'light');
    } else {
        document.documentElement.setAttribute('data-theme', 'dark');
    }
}

configurarTema();

// Detectar mudança de tema do sistema
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', configurarTema);

// ─── DEBUG (Remover em produção) ───────────────────────────────────────

window.wanderdeck = {
    botoes,
    isOnline,
    verificarConexao,
    executarBotao: (id) => {
        const card = document.querySelector(`[data-botao-id="${id}"]`);
        if (card) executarBotao(id, card);
    },
    recarregar: carregarBotoes,
    vibrar
};

console.log('💾 Objeto global wanderdeck disponível (debug)');
