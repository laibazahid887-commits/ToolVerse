// ToolVerse Admin - Global Core Client JS

// Anti-Flicker Preload Class Remover
window.addEventListener('DOMContentLoaded', () => {
    requestAnimationFrame(() => {
        document.body.classList.remove('preload');
    });
});

// Global Toast Notification System
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const toastMsg = document.getElementById('toastMsg');
    if (!toast || !toastMsg) return;
    
    toastMsg.innerText = message;
    toast.classList.remove('translate-y-24', 'opacity-0', 'pointer-events-none');
    toast.classList.add('translate-y-0', 'opacity-100');

    setTimeout(() => {
        toast.classList.add('translate-y-24', 'opacity-0', 'pointer-events-none');
        toast.classList.remove('translate-y-0', 'opacity-100');
    }, 3200);
}

// Command Palette (Ctrl+K)
function openCommandPalette() {
    const pal = document.getElementById('commandPalette');
    if (pal) {
        pal.classList.remove('hidden');
        const input = document.getElementById('paletteInput');
        if (input) input.focus();
    }
}

function closeCommandPalette() {
    const pal = document.getElementById('commandPalette');
    if (pal) pal.classList.add('hidden');
}

function filterPalette(query) {
    const items = document.querySelectorAll('#paletteResults a');
    items.forEach(item => {
        const text = item.innerText.toLowerCase();
        item.style.display = text.includes(query.toLowerCase()) ? 'flex' : 'none';
    });
}

// Global Keyboard Shortcuts
document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        openCommandPalette();
    }
    if (e.key === 'Escape') {
        closeCommandPalette();
        const nodesModal = document.getElementById('nodesHealthModal');
        if (nodesModal) nodesModal.classList.add('hidden');
        const drillModal = document.getElementById('drilldownModal');
        if (drillModal) drillModal.classList.add('hidden');
    }
});

// Nodes Health Modal
function openNodesHealthModal() {
    const modal = document.getElementById('nodesHealthModal');
    if (modal) modal.classList.remove('hidden');
}

function closeNodesHealthModal() {
    const modal = document.getElementById('nodesHealthModal');
    if (modal) modal.classList.add('hidden');
}

// Admin Theme Switcher System (Instant Rapid 0ms Engine)
function getAdminTheme() {
    return localStorage.getItem('tv_admin_theme') || localStorage.getItem('toolverse_theme') || 'light';
}

function applyAdminTheme(theme) {
    const root = document.documentElement;
    
    // Instant Transition Suppressor to make switching rapid, snappy and instant
    const css = document.createElement('style');
    css.type = 'text/css';
    css.appendChild(document.createTextNode(
        `*, *::before, *::after {
            -webkit-transition: none !important;
            -moz-transition: none !important;
            -o-transition: none !important;
            -ms-transition: none !important;
            transition: none !important;
        }`
    ));
    document.head.appendChild(css);

    if (theme === 'light') {
        root.classList.remove('dark');
        root.classList.add('light');
    } else {
        root.classList.add('dark');
        root.classList.remove('light');
    }
    localStorage.setItem('tv_admin_theme', theme);
    localStorage.setItem('toolverse_theme', theme);

    // Force instantaneous layout reflow
    const _ = window.getComputedStyle(css).opacity;

    // Clean up on next frame
    requestAnimationFrame(() => {
        requestAnimationFrame(() => {
            if (css.parentNode) {
                document.head.removeChild(css);
            }
        });
    });
}

function toggleAdminTheme() {
    const current = getAdminTheme();
    const next = current === 'dark' ? 'light' : 'dark';
    applyAdminTheme(next);
}
