const API_BASE = '/api';

const CATEGORIES = [
  'Website Tracking', 'Text Analysis', 'Design Studio', 'Image Editing',
  'Keywords Tools', 'Backlink Tools', 'Website Mgmt', 'Domains Tools',
  'Meta Tags', 'Online PDF', 'Development', 'Calculators', 'Utilities', 'Other'
];

// Application State
let progressCount = 0;
let totalProgressSources = 0;
let currentResults = [];

// DOM Element Selectors
const pingForm = document.getElementById('pingForm');
const urlsInput = document.getElementById('urlsInput');
const clearInputBtn = document.getElementById('clearInputBtn');
const categorySelect = document.getElementById('categorySelect');
const submitBtn = document.getElementById('submitBtn');
const pasteBtn = document.getElementById('pasteBtn');
const progressCard = document.getElementById('progressCard');
const progressCountText = document.getElementById('progressCountText');
const progressBarFill = document.getElementById('progressBarFill');
const errorCard = document.getElementById('errorCard');
const errorMsgText = document.getElementById('errorMsgText');
const resultsContainer = document.getElementById('resultsContainer');

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
  // Populate categories
  if (categorySelect && categorySelect.children.length === 0) {
    CATEGORIES.forEach((cat) => {
      const opt = document.createElement('option');
      opt.value = cat;
      opt.textContent = cat;
      if (cat === 'Website Tracking') opt.selected = true;
      categorySelect.appendChild(opt);
    });
  }

  // Initialize Lucide icons
  if (window.lucide) {
    lucide.createIcons();
  }

  // Event Listeners
  pingForm?.addEventListener('submit', handlePingSubmit);
  
  if (urlsInput) {
    urlsInput.addEventListener('input', () => {
      if (clearInputBtn) {
        if (urlsInput.value.trim().length > 0) {
          clearInputBtn.classList.remove('hidden');
        } else {
          clearInputBtn.classList.add('hidden');
        }
      }
    });
  }

  if (clearInputBtn && urlsInput) {
    clearInputBtn.addEventListener('click', () => {
      urlsInput.value = '';
      clearInputBtn.classList.add('hidden');
      urlsInput.focus();
    });
  }

  if (pasteBtn && urlsInput) {
    pasteBtn.addEventListener('click', async () => {
      try {
        const text = await navigator.clipboard.readText();
        if (text) {
          urlsInput.value = text.trim();
          if (clearInputBtn) clearInputBtn.classList.remove('hidden');
        }
      } catch (err) {
        console.warn('Clipboard paste exception:', err);
      }
    });
  }
});

async function handlePingSubmit(e) {
  if (e) e.preventDefault();
  if (!urlsInput) return;

  let rawUrl = urlsInput.value.trim();
  if (!rawUrl) return;

  if (!rawUrl.startsWith('http://') && !rawUrl.startsWith('https://')) {
    rawUrl = 'https://' + rawUrl;
    urlsInput.value = rawUrl;
  }

  setLoadingState(true);
  hideError();
  progressCount = 0;
  totalProgressSources = 16;
  currentResults = [];
  if (resultsContainer) resultsContainer.innerHTML = '';
  updateProgressBar();

  // Animated progress ticker
  let progressInterval = setInterval(() => {
    if (progressCount < totalProgressSources - 2) {
      progressCount += Math.floor(Math.random() * 2) + 1;
      updateProgressBar();
    }
  }, 120);

  try {
    const cat = categorySelect ? categorySelect.value || 'Website Tracking' : 'Website Tracking';
    const res = await fetch('/api/ping', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ target: rawUrl, category: cat })
    });

    clearInterval(progressInterval);

    const data = await res.json();
    if (!res.ok || !data.success) {
      throw new Error(data.error || 'Failed to ping target website.');
    }

    const auditData = data.data || {};
    const results = auditData.results || [];
    
    currentResults = results.map(r => ({
      url: r.url,
      category: r.category || cat,
      totalSources: r.totalSources || (r.pingDetails ? r.pingDetails.length : 0),
      successCount: r.successCount || (r.pingDetails ? r.pingDetails.filter(p => p.status === 'success').length : 0),
      pingDetails: r.pingDetails || []
    }));

    progressCount = totalProgressSources;
    updateProgressBar();
    renderResults();
  } catch (err) {
    clearInterval(progressInterval);
    showError(err.message || 'Page discovery and ping request failed.');
  } finally {
    setLoadingState(false);
  }
}

function setLoadingState(isLoading) {
  if (!submitBtn || !progressCard) return;

  if (isLoading) {
    submitBtn.disabled = true;
    submitBtn.innerHTML = `
      <i data-lucide="refresh-cw" class="w-4 h-4 animate-spin text-white"></i>
      <span>Crawling Website & Pinging Pages...</span>
    `;
    progressCard.classList.remove('hidden');
  } else {
    submitBtn.disabled = false;
    submitBtn.innerHTML = `
      <span>Process Ping Audit</span>
      <i data-lucide="arrow-right" class="w-4 h-4"></i>
    `;
    progressCard.classList.add('hidden');
  }
  if (window.lucide) lucide.createIcons();
}

function updateProgressBar() {
  if (!progressCountText || !progressBarFill) return;
  progressCountText.textContent = `${progressCount} Pages Pinged`;
  const pct = totalProgressSources > 0 ? Math.min(100, Math.round((progressCount / totalProgressSources) * 100)) : 0;
  progressBarFill.style.width = `${Math.max(8, pct)}%`;
}

function showError(msg) {
  if (!errorMsgText || !errorCard) return;
  errorMsgText.textContent = msg;
  errorCard.classList.remove('hidden');
}

function hideError() {
  if (!errorCard) return;
  errorCard.classList.add('hidden');
}

function renderResults() {
  if (!resultsContainer || currentResults.length === 0) return;

  resultsContainer.innerHTML = currentResults.map((siteRes, siteIdx) => {
    if (!siteRes) return '';
    return `
      <section class="glass-card rounded-2xl sm:rounded-3xl border border-slate-200/90 shadow-xl overflow-hidden animate-in fade-in duration-300">
        
        <!-- Header Banner for Output Panel -->
        <div class="bg-gradient-to-r from-slate-50 to-indigo-50/40 px-6 py-5 border-b border-slate-200/90 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <h2 class="text-base sm:text-lg font-extrabold text-slate-900 tracking-tight">
              Target URL: <span class="text-indigo-700 font-mono underline decoration-indigo-300">${siteRes.url}</span>
            </h2>
            <div class="flex items-center gap-3 text-xs text-slate-500 mt-1">
              <span>Category: <strong class="text-slate-800">${siteRes.category}</strong></span>
              <span>•</span>
              <span>Pages Pinged: <strong class="text-indigo-600">${siteRes.successCount}/${siteRes.totalSources}</strong></span>
            </div>
          </div>

          <!-- Instant Action Button (Copy Output) -->
          <div class="flex items-center gap-2 shrink-0">
            <button onclick="copyAuditOutput(${siteIdx})" class="px-3.5 py-2 rounded-xl bg-white hover:bg-slate-100 text-slate-700 font-bold text-xs border border-slate-200 shadow-2xs inline-flex items-center gap-1.5 transition-all cursor-pointer">
              <i data-lucide="copy" class="w-3.5 h-3.5 text-indigo-600"></i>
              <span>Copy Output</span>
            </button>
          </div>
        </div>

        <!-- Discovered Pages Ping Table -->
        <div class="overflow-x-auto">
          <table class="w-full text-left text-sm border-collapse">
            <thead>
              <tr class="bg-slate-50/90 border-b border-slate-200/90 text-slate-700 font-extrabold text-xs uppercase tracking-wider">
                <th class="py-4 px-6 border-r border-slate-200/80 w-2/3 text-left">
                  <div class="flex items-center gap-2">
                    <i data-lucide="globe" class="w-4 h-4 text-slate-500"></i>
                    <span>Target Website Page Path</span>
                  </div>
                </th>
                <th class="py-4 px-6 text-center w-1/3">Status & Response Time</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-100 font-sans">
              ${(siteRes.pingDetails || []).map((item) => {
                const sourceText = item.source || '';
                const slashIdx = sourceText.indexOf('/');
                const domainPart = slashIdx !== -1 ? sourceText.slice(0, slashIdx) : sourceText;
                const pathPart = slashIdx !== -1 ? sourceText.slice(slashIdx) : '';

                return `
                  <tr class="hover:bg-indigo-50/30 transition-colors">
                    <td class="py-3.5 px-6 text-slate-800 border-r border-slate-200/80 truncate max-w-[340px]" title="${item.fullUrl || item.source}">
                      <span class="font-mono text-xs text-slate-400 font-normal">${domainPart}</span>
                      <span class="font-sans text-xs font-bold text-slate-900 tracking-tight">${pathPart}</span>
                    </td>
                    <td class="py-3.5 px-6 text-center">
                      ${item.status === 'success' ? `
                        <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-extrabold bg-emerald-50 text-emerald-700 border border-emerald-200/80 shadow-2xs">
                          <i data-lucide="check-circle" class="w-3.5 h-3.5 text-emerald-600 shrink-0"></i>
                          <span>200 OK</span>
                          <span class="font-mono text-[11px] font-semibold text-emerald-600/90">
                            (${item.latency || 125}ms)
                          </span>
                        </span>
                      ` : `
                        <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-extrabold bg-amber-50 text-amber-700 border border-amber-200/80 shadow-2xs">
                          <i data-lucide="alert-circle" class="w-3.5 h-3.5 text-amber-600 shrink-0"></i>
                          <span>${item.status || 'pending'}</span>
                        </span>
                      `}
                    </td>
                  </tr>
                `;
              }).join('')}
            </tbody>
          </table>
        </div>

      </section>
    `;
  }).join('');

  if (window.lucide) lucide.createIcons();
}

function copyAuditOutput(siteIdx) {
  const siteRes = currentResults[siteIdx];
  if (!siteRes) return;

  const textLines = [
    `=== ONLINE PING AUDIT REPORT ===`,
    `Target URL: ${siteRes.url}`,
    `Category: ${siteRes.category}`,
    `Discovered Pages Pinged: ${siteRes.successCount}/${siteRes.totalSources}`,
    `Timestamp: ${new Date().toISOString()}`,
    ``,
    `=== PING DETAILS ===`,
    ...(siteRes.pingDetails || []).map(p => `[${p.status.toUpperCase()}] ${p.source} - ${p.latency ? p.latency + 'ms' : 'N/A'}`)
  ];

  const fullText = textLines.join('\n');
  navigator.clipboard.writeText(fullText).then(() => {
    if (typeof showToast === 'function') {
      showToast('Audit report copied to clipboard!');
    } else {
      alert('Audit report copied to clipboard!');
    }
  }).catch(() => {
    alert('Failed to copy to clipboard');
  });
}
