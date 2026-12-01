// App Tools List

const TOOLS_LIST = [
  { name: 'HTML Viewer & Playground', category: 'Development', desc: 'Real-time HTML/CSS/JS live renderer', active: true },
  { name: 'JSON Formatter & Validator', category: 'Development', desc: 'Format and beautify complex JSON' },
  { name: 'CSS Minifier & Beautifier', category: 'Development', desc: 'Compress or format CSS code' },
  { name: 'Markdown Live Previewer', category: 'Text Analysis', desc: 'Real-time markdown rendering' },
  { name: 'SVG Optimizer & Viewer', category: 'Design Studio', desc: 'Clean and minify SVG graphics' },
  { name: 'Meta Tag Generator', category: 'Meta Tags', desc: 'Create OpenGraph & SEO head tags' },
  { name: 'Domain WHOIS Checker', category: 'Domains Tools', desc: 'Check domain registration details' },
];

// App State
let activeTab = 'html';
let htmlCode = `<div class="container">
  <div class="card">
    <div class="badge">Live Playground</div>
    <h1>Hello, ToolVerse! 🚀</h1>
    <p>Edit HTML, CSS, or JS in real-time, or paste a URL above to inspect live websites.</p>
    <button onclick="showAlert()">Click Me!</button>
  </div>
</div>`;

let cssCode = `body {
  margin: 0;
  padding: 40px 20px;
  font-family: system-ui, -apple-system, sans-serif;
  background: #f8fafc;
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
}
.card {
  background: white;
  padding: 32px;
  border-radius: 16px;
  box-shadow: 0 10px 25px rgba(0,0,0,0.05);
  border: 1px solid #e2e8f0;
  max-width: 420px;
  text-align: center;
}
.badge {
  display: inline-block;
  background: #eef2ff;
  color: #4f46e5;
  font-weight: 700;
  font-size: 11px;
  padding: 4px 10px;
  border-radius: 9999px;
  margin-bottom: 12px;
  text-transform: uppercase;
}
h1 { color: #0f172a; margin: 0 0 12px 0; font-size: 24px; font-weight: 800; }
p { color: #64748b; font-size: 14px; line-height: 1.6; margin: 0 0 20px 0; }
button {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: white;
  border: none;
  padding: 10px 24px;
  border-radius: 9999px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(99,102,241,0.3);
  transition: transform 0.2s;
}
button:hover { transform: translateY(-2px); }`;

let jsCode = `function showAlert() {
  console.log("Button clicked at " + new Date().toLocaleTimeString());
  alert("Interactive JavaScript works live!");
}`;

let activeFileName = '';
let autoUpdate = true;
let viewport = 'desktop';
let isFullscreen = false;
let showConsole = false;
let consoleLogs = [];
let renderTimeout = null;

// DOM Elements
const tabHtml = document.getElementById('tab-html');
const tabCss = document.getElementById('tab-css');
const tabJs = document.getElementById('tab-js');
const badgeHtml = document.getElementById('badge-html');
const badgeCss = document.getElementById('badge-css');
const badgeJs = document.getElementById('badge-js');
const codeEditor = document.getElementById('code-editor');
const statLines = document.getElementById('stat-lines');
const statChars = document.getElementById('stat-chars');
const previewIframe = document.getElementById('preview-iframe');
const previewFrameContainer = document.getElementById('preview-frame-container');

// Control Buttons
const processBtn = document.getElementById('process-btn');
const realtimeCheckbox = document.getElementById('realtime-sync-checkbox');
const viewportDesktop = document.getElementById('viewport-desktop');
const viewportTablet = document.getElementById('viewport-tablet');
const viewportMobile = document.getElementById('viewport-mobile');
const copyCodeBtn = document.getElementById('copy-code-btn');
const downloadBtn = document.getElementById('download-btn');
const newTabBtn = document.getElementById('new-tab-btn');
const toggleConsoleBtn = document.getElementById('toggle-console-btn');
const consoleBadge = document.getElementById('console-badge');
const fullscreenBtn = document.getElementById('fullscreen-btn');
const clearCodeBtn = document.getElementById('clear-code-btn');
const editorUploadBtn = document.getElementById('editor-upload-btn');
const uploadFileBtn = document.getElementById('upload-file-btn');
const fileInput = document.getElementById('file-input');

// URL Fetcher Elements
const fetchUrlForm = document.getElementById('fetch-url-form');
const urlInput = document.getElementById('url-input');
const fetchUrlBtn = document.getElementById('fetch-url-btn');
const fetchBtnText = document.getElementById('fetch-btn-text');
const fileIndicator = document.getElementById('file-indicator');
const activeFileNameEl = document.getElementById('active-file-name');
const clearFileBtn = document.getElementById('clear-file-btn');
const urlError = document.getElementById('url-error');
const urlErrorText = document.getElementById('url-error-text');

// Workspace Drag & Drop
const workspaceContainer = document.getElementById('workspace-container');
const dragDropOverlay = document.getElementById('drag-drop-overlay');

// Console Drawer Elements
const consoleDrawer = document.getElementById('console-drawer');
const consoleCount = document.getElementById('console-count');
const consoleLogsList = document.getElementById('console-logs-list');
const clearConsoleBtn = document.getElementById('clear-console-btn');

// Header Elements
const categoryDropdownBtn = document.getElementById('category-dropdown-btn');
const categoryDropdownMenu = document.getElementById('category-dropdown-menu');
const categoryChevron = document.getElementById('category-chevron');

// Search Modal Elements
const searchTriggerBtn = document.getElementById('search-trigger-btn');
const mobileSearchBtn = document.getElementById('mobile-search-btn');
const searchModal = document.getElementById('search-modal');
const closeSearchBtn = document.getElementById('close-search-btn');
const searchInput = document.getElementById('search-input');
const searchResultsList = document.getElementById('search-results-list');

// Generate Combined HTML Document
function generateCombinedDoc() {
  const consoleInterceptor = `
    <script>
      (function() {
        window.onerror = function(msg, url, line) {
          console.warn('Preview Log: ' + msg);
          return true;
        };
        const _log = console.log;
        const _error = console.error;
        const _warn = console.warn;
        
        function sendToParent(type, args) {
          try {
            window.parent.postMessage({
              type: 'CONSOLE_LOG',
              logType: type,
              message: Array.from(args).map(arg => 
                typeof arg === 'object' ? JSON.stringify(arg) : String(arg)
              ).join(' ')
            }, '*');
          } catch(e) {}
        }

        console.log = function(...args) { sendToParent('info', args); _log.apply(console, args); };
        console.error = function(...args) { sendToParent('error', args); _error.apply(console, args); };
        console.warn = function(...args) { sendToParent('warn', args); _warn.apply(console, args); };
      })();
    </script>
  `;

  const customStyles = cssCode && cssCode.trim() ? `
    <style>
      * {
        scrollbar-width: thin;
        scrollbar-color: rgba(148, 163, 184, 0.4) transparent;
      }
      ::-webkit-scrollbar { width: 6px; height: 6px; }
      ::-webkit-scrollbar-track { background: transparent; }
      ::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, 0.4); border-radius: 9999px; }
      ::-webkit-scrollbar-thumb:hover { background: rgba(99, 102, 241, 0.6); }
      ${cssCode}
    </style>
  ` : '';

  const customScripts = jsCode && jsCode.trim() ? `
    <script>
      try {
        ${jsCode}
      } catch(err) {
        console.error(err.message);
      }
    </script>
  ` : '';

  let rawHtml = (htmlCode || '').trim();
  if (!rawHtml) {
    rawHtml = '<div style="font-family:sans-serif; text-align:center; padding:40px; color:#94a3b8;">Empty HTML preview</div>';
  }

  // Base URL tag for external URL previews
  let baseTag = '';
  if (activeFileName && activeFileName.startsWith('Live URL: ')) {
    try {
      let target = activeFileName.replace('Live URL: ', '').trim();
      if (!target.endsWith('/')) target += '/';
      baseTag = `<base href="${target}">`;
    } catch(e) {}
  }

  // Strip existing base tags and CSP/X-Frame headers from rawHtml to allow local rendering
  let cleanHtml = rawHtml.replace(/<base\s+[^>]*>/gi, '');
  cleanHtml = cleanHtml.replace(/<meta[^>]*http-equiv=[\x27\x22](Content-Security-Policy|X-Frame-Options)[\x27\x22][^>]*>/gi, '');

  const isFullDoc = /<!doctype\s+html|<html[\s>]/i.test(cleanHtml);

  if (isFullDoc) {
    let doc = cleanHtml;
    const injection = `\n${baseTag}\n${consoleInterceptor}\n${customStyles}\n`;

    if (/<head[\s>]/i.test(doc)) {
      doc = doc.replace(/(<head[\s>][^>]*>)/i, `$1${injection}`);
    } else if (/<html[\s>]/i.test(doc)) {
      doc = doc.replace(/(<html[\s>][^>]*>)/i, `$1<head>${injection}</head>`);
    } else {
      doc = `<head>${injection}</head>\n` + doc;
    }

    if (customScripts) {
      if (/<\/body>/i.test(doc)) {
        doc = doc.replace(/<\/body>/i, `${customScripts}\n</body>`);
      } else {
        doc += customScripts;
      }
    }

    return doc;
  }

  // Fragment HTML
  return `
    <!DOCTYPE html>
    <html lang="en">
      <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        ${baseTag}
        ${consoleInterceptor}
        ${customStyles}
      </head>
      <body>
        ${cleanHtml}
        ${customScripts}
      </body>
    </html>
  `;
}

// Render Preview
function renderPreview() {
  if (!previewIframe) return;
  const doc = generateCombinedDoc();
  previewIframe.srcdoc = doc;
}

// Update Editor Badges & Stats
function updateEditorStats() {
  if (badgeHtml) badgeHtml.textContent = `(${htmlCode.length})`;
  if (badgeCss) badgeCss.textContent = `(${cssCode.length})`;
  if (badgeJs) badgeJs.textContent = `(${jsCode.length})`;

  const currentCode = activeTab === 'html' ? htmlCode : activeTab === 'css' ? cssCode : jsCode;
  const lines = currentCode.split('\n').length;
  const chars = currentCode.length;

  if (statLines) statLines.textContent = lines;
  if (statChars) statChars.textContent = chars;
}

// Switch Editor Tab
function switchTab(tab) {
  activeTab = tab;

  [tabHtml, tabCss, tabJs].forEach(t => {
    if (t) t.className = 'px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition text-slate-600 hover:bg-slate-200/70';
  });

  if (tab === 'html' && tabHtml) {
    tabHtml.className = 'px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition bg-indigo-600 text-white shadow-xs';
    if (codeEditor) {
      codeEditor.value = htmlCode;
      codeEditor.placeholder = 'Enter your HTML code here...';
    }
  } else if (tab === 'css' && tabCss) {
    tabCss.className = 'px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition bg-violet-600 text-white shadow-xs';
    if (codeEditor) {
      codeEditor.value = cssCode;
      codeEditor.placeholder = 'Enter your CSS styles here...';
    }
  } else if (tab === 'js' && tabJs) {
    tabJs.className = 'px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition bg-amber-600 text-white shadow-xs';
    if (codeEditor) {
      codeEditor.value = jsCode;
      codeEditor.placeholder = 'Enter your JavaScript code here...';
    }
  }

  updateEditorStats();
}

// Event Listeners for Editor
tabHtml?.addEventListener('click', () => switchTab('html'));
tabCss?.addEventListener('click', () => switchTab('css'));
tabJs?.addEventListener('click', () => switchTab('js'));

codeEditor?.addEventListener('keydown', (e) => {
  if (e.key === 'Tab') {
    e.preventDefault();
    const start = codeEditor.selectionStart;
    const end = codeEditor.selectionEnd;
    codeEditor.value = codeEditor.value.substring(0, start) + '  ' + codeEditor.value.substring(end);
    codeEditor.selectionStart = codeEditor.selectionEnd = start + 2;
    codeEditor.dispatchEvent(new Event('input'));
  }
});

codeEditor?.addEventListener('input', (e) => {
  const val = e.target.value;
  if (activeTab === 'html') htmlCode = val;
  else if (activeTab === 'css') cssCode = val;
  else if (activeTab === 'js') jsCode = val;

  updateEditorStats();

  if (autoUpdate) {
    clearTimeout(renderTimeout);
    renderTimeout = setTimeout(renderPreview, 80);
  }
});

// Process HTML button
processBtn?.addEventListener('click', renderPreview);

// Real-time Sync checkbox
realtimeCheckbox?.addEventListener('change', (e) => {
  autoUpdate = e.target.checked;
  if (autoUpdate) renderPreview();
});

// Clear Code Button
clearCodeBtn?.addEventListener('click', () => {
  if (activeTab === 'html') htmlCode = '';
  else if (activeTab === 'css') cssCode = '';
  else if (activeTab === 'js') jsCode = '';

  if (codeEditor) codeEditor.value = '';
  updateEditorStats();
  if (autoUpdate) renderPreview();
});

// Viewport Switcher
function setViewport(v) {
  viewport = v;
  [viewportDesktop, viewportTablet, viewportMobile].forEach(btn => {
    if (btn) btn.className = 'p-1.5 rounded-md transition text-slate-500 hover:text-slate-800';
  });

  if (!previewFrameContainer) return;

  if (v === 'desktop') {
    if (viewportDesktop) viewportDesktop.className = 'p-1.5 rounded-md transition bg-indigo-100 text-indigo-700 font-bold';
    previewFrameContainer.className = 'bg-white shadow-xl transition-all duration-300 rounded-xl overflow-hidden border border-slate-300 w-full h-full min-h-[480px]';
  } else if (v === 'tablet') {
    if (viewportTablet) viewportTablet.className = 'p-1.5 rounded-md transition bg-indigo-100 text-indigo-700 font-bold';
    previewFrameContainer.className = 'bg-white shadow-xl transition-all duration-300 rounded-xl overflow-hidden border border-slate-300 w-[768px] h-[550px]';
  } else if (v === 'mobile') {
    if (viewportMobile) viewportMobile.className = 'p-1.5 rounded-md transition bg-indigo-100 text-indigo-700 font-bold';
    previewFrameContainer.className = 'bg-white shadow-xl transition-all duration-300 rounded-xl overflow-hidden border border-slate-300 w-[375px] h-[550px]';
  }
}

viewportDesktop?.addEventListener('click', () => setViewport('desktop'));
viewportTablet?.addEventListener('click', () => setViewport('tablet'));
viewportMobile?.addEventListener('click', () => setViewport('mobile'));

// Copy Code Button
copyCodeBtn?.addEventListener('click', () => {
  const combined = generateCombinedDoc();
  navigator.clipboard.writeText(combined);
  copyCodeBtn.classList.add('text-emerald-600');
  setTimeout(() => copyCodeBtn.classList.remove('text-emerald-600'), 2000);
});

// Download .html File
downloadBtn?.addEventListener('click', () => {
  const combined = generateCombinedDoc();
  const blob = new Blob([combined], { type: 'text/html' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = activeFileName ? `${activeFileName.replace(/\.html?/i, '')}-edited.html` : `html-viewer-export-${Date.now()}.html`;
  a.click();
  URL.revokeObjectURL(url);
});

// Open in New Tab
newTabBtn?.addEventListener('click', () => {
  const combined = generateCombinedDoc();
  const blob = new Blob([combined], { type: 'text/html' });
  const url = URL.createObjectURL(blob);
  window.open(url, '_blank');
});

// Toggle JS Console Drawer
toggleConsoleBtn?.addEventListener('click', () => {
  showConsole = !showConsole;
  if (consoleDrawer) {
    if (showConsole) {
      consoleDrawer.classList.remove('hidden');
    } else {
      consoleDrawer.classList.add('hidden');
    }
  }
});

// Clear Console
clearConsoleBtn?.addEventListener('click', () => {
  consoleLogs = [];
  renderConsoleLogs();
});

// Render Console Logs
function renderConsoleLogs() {
  if (consoleCount) consoleCount.textContent = consoleLogs.length;
  if (consoleBadge) {
    if (consoleLogs.length > 0) {
      consoleBadge.textContent = consoleLogs.length;
      consoleBadge.classList.remove('hidden');
    } else {
      consoleBadge.classList.add('hidden');
    }
  }

  if (!consoleLogsList) return;

  if (consoleLogs.length === 0) {
    consoleLogsList.innerHTML = '<div class="text-slate-600 italic">No console logs intercepted yet.</div>';
    return;
  }

  consoleLogsList.innerHTML = consoleLogs.map(log => `
    <div class="flex items-start gap-2 ${log.type === 'error' ? 'text-red-400' : log.type === 'warn' ? 'text-amber-400' : 'text-slate-300'}">
      <span class="text-slate-600 text-[10px] shrink-0">[${log.timestamp}]</span>
      <span class="break-all">${escapeHtml(log.message)}</span>
    </div>
  `).join('');
}

function escapeHtml(str) {
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

// Window Message Listener for Console
window.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'CONSOLE_LOG') {
    consoleLogs.push({
      type: event.data.logType,
      message: event.data.message,
      timestamp: new Date().toLocaleTimeString()
    });
    if (consoleLogs.length > 50) consoleLogs.shift();
    renderConsoleLogs();
  }
});

// Fullscreen Toggle
fullscreenBtn?.addEventListener('click', () => {
  isFullscreen = !isFullscreen;
  const editorCol = document.getElementById('editor-column');
  const previewCol = document.getElementById('preview-column');

  if (editorCol && previewCol) {
    if (isFullscreen) {
      editorCol.classList.add('hidden');
      previewCol.className = 'col-span-12 h-full flex flex-col glass-card rounded-2xl border border-slate-200/80 shadow-md overflow-hidden min-h-[550px]';
    } else {
      editorCol.classList.remove('hidden');
      previewCol.className = 'lg:col-span-6 flex flex-col glass-card rounded-2xl border border-slate-200/80 shadow-md overflow-hidden min-h-[550px]';
    }
  }
});

// File Upload Logic
function handleFileSelect(file) {
  if (!file) return;
  activeFileName = file.name;
  if (activeFileNameEl) activeFileNameEl.textContent = file.name;
  if (fileIndicator) {
    fileIndicator.classList.remove('hidden');
    fileIndicator.classList.add('flex');
  }

  const reader = new FileReader();
  reader.onload = (event) => {
    const content = event.target?.result;
    if (typeof content === 'string') {
      htmlCode = content;
      cssCode = '';
      jsCode = '';
      switchTab('html');
      if (urlError) urlError.classList.add('hidden');
      renderPreview();
    }
  };
  reader.readAsText(file);
}

uploadFileBtn?.addEventListener('click', () => fileInput?.click());
editorUploadBtn?.addEventListener('click', () => fileInput?.click());
fileInput?.addEventListener('change', (e) => handleFileSelect(e.target.files?.[0]));

clearFileBtn?.addEventListener('click', () => {
  activeFileName = '';
  if (fileIndicator) {
    fileIndicator.classList.add('hidden');
    fileIndicator.classList.remove('flex');
  }
});

// Drag & Drop
workspaceContainer?.addEventListener('dragover', (e) => {
  e.preventDefault();
  if (dragDropOverlay) dragDropOverlay.classList.remove('hidden');
});

dragDropOverlay?.addEventListener('dragleave', () => {
  dragDropOverlay.classList.add('hidden');
});

dragDropOverlay?.addEventListener('drop', (e) => {
  e.preventDefault();
  dragDropOverlay.classList.add('hidden');
  const file = e.dataTransfer.files?.[0];
  if (file) handleFileSelect(file);
});

// Fetch URL Logic via Python Backend Proxy
fetchUrlForm?.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (!urlInput) return;
  const urlVal = urlInput.value.trim();
  if (!urlVal) return;

  if (urlError) urlError.classList.add('hidden');
  if (fetchUrlBtn) fetchUrlBtn.disabled = true;
  if (fetchBtnText) fetchBtnText.textContent = 'Fetching...';

  try {
    const res = await fetch(`/api/fetch-url?url=${encodeURIComponent(urlVal)}`);
    const data = await res.json();

    if (!res.ok || !data.success) {
      throw new Error(data.error || 'Failed to fetch URL HTML content');
    }

    htmlCode = data.html;
    cssCode = '/* External website HTML loaded */';
    jsCode = 'console.log("Website HTML loaded via Python proxy viewer");';
    activeFileName = `Live URL: ${urlVal}`;
    if (activeFileNameEl) activeFileNameEl.textContent = activeFileName;
    if (fileIndicator) {
      fileIndicator.classList.remove('hidden');
      fileIndicator.classList.add('flex');
    }
    switchTab('html');
    consoleLogs = [];
    renderConsoleLogs();
    renderPreview();
  } catch (err) {
    if (urlErrorText) urlErrorText.textContent = err.message;
    if (urlError) urlError.classList.remove('hidden');
  } finally {
    if (fetchUrlBtn) fetchUrlBtn.disabled = false;
    if (fetchBtnText) fetchBtnText.textContent = 'View HTML';
  }
});

// Category Dropdown Toggle
categoryDropdownBtn?.addEventListener('click', () => {
  if (!categoryDropdownMenu) return;
  const isHidden = categoryDropdownMenu.classList.contains('hidden');
  if (isHidden) {
    categoryDropdownMenu.classList.remove('hidden');
    if (categoryChevron) categoryChevron.classList.add('rotate-180');
  } else {
    categoryDropdownMenu.classList.add('hidden');
    if (categoryChevron) categoryChevron.classList.remove('rotate-180');
  }
});

// FAQ Accordion Toggle
document.querySelectorAll('.faq-toggle').forEach(btn => {
  btn.addEventListener('click', () => {
    const answer = btn.nextElementSibling;
    const chevron = btn.querySelector('.faq-chevron');
    if (!answer) return;
    const isHidden = answer.classList.contains('hidden');

    if (isHidden) {
      answer.classList.remove('hidden');
      if (chevron) chevron.classList.add('rotate-180', 'text-indigo-600');
    } else {
      answer.classList.add('hidden');
      if (chevron) chevron.classList.remove('rotate-180', 'text-indigo-600');
    }
  });
});

// Search Modal Logic
function openSearchModal() {
  if (!searchModal) return;
  searchModal.classList.remove('hidden');
  if (searchInput) searchInput.focus();
  renderSearchResults();
}

function closeSearchModal() {
  if (!searchModal) return;
  searchModal.classList.add('hidden');
  if (searchInput) searchInput.value = '';
}

searchTriggerBtn?.addEventListener('click', openSearchModal);
mobileSearchBtn?.addEventListener('click', openSearchModal);
closeSearchBtn?.addEventListener('click', closeSearchModal);

searchInput?.addEventListener('input', renderSearchResults);

function renderSearchResults() {
  const query = searchInput.value.toLowerCase().trim();
  const filtered = TOOLS_LIST.filter(t =>
    t.name.toLowerCase().includes(query) ||
    t.category.toLowerCase().includes(query) ||
    t.desc.toLowerCase().includes(query)
  );

  if (filtered.length === 0) {
    searchResultsList.innerHTML = `<div class="text-center py-8 text-slate-400">No matching tools found for "${escapeHtml(query)}"</div>`;
    return;
  }

  searchResultsList.innerHTML = filtered.map(tool => `
    <div
      onclick="closeSearchModal()"
      class="flex items-center justify-between p-3 rounded-xl cursor-pointer transition ${tool.active ? 'bg-indigo-50 border border-indigo-200/70 text-indigo-900' : 'hover:bg-slate-100/80 text-slate-700'}"
    >
      <div class="flex items-center gap-3">
        <div class="p-2 rounded-lg ${tool.active ? 'bg-indigo-600 text-white' : 'bg-slate-200 text-slate-600'}">
          <i data-lucide="code" class="w-4 h-4"></i>
        </div>
        <div>
          <div class="flex items-center gap-2">
            <span class="font-semibold text-sm">${tool.name}</span>
            ${tool.active ? '<span class="text-[10px] bg-indigo-600 text-white px-2 py-0.5 rounded-full font-bold">CURRENT</span>' : ''}
          </div>
          <p class="text-xs text-slate-500">${tool.desc}</p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <span class="text-[11px] font-medium text-slate-400 bg-slate-100 px-2 py-1 rounded-md">${tool.category}</span>
        <i data-lucide="arrow-right" class="w-4 h-4 text-slate-400"></i>
      </div>
    </div>
  `).join('');

  if (window.lucide) lucide.createIcons();
}

// Keyboard Shortcuts (Ctrl+K, Esc)
window.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
    e.preventDefault();
    if (searchModal.classList.contains('hidden')) {
      openSearchModal();
    } else {
      closeSearchModal();
    }
  }
  if (e.key === 'Escape' && !searchModal.classList.contains('hidden')) {
    closeSearchModal();
  }
});

// Initialization
function initHtmlViewer() {
  switchTab('html');
  renderPreview();
  if (window.lucide) {
    lucide.createIcons();
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initHtmlViewer);
} else {
  initHtmlViewer();
}
