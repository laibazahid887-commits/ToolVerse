/**
 * Website Page Snooper Engine
 */

document.addEventListener('DOMContentLoaded', () => {
    // State
    let currentSnoopData = null;
    let viewMode = 'formatted'; // 'formatted' | 'raw'
    let tagFilter = 'all'; // 'all' | 'body' | 'scripts' | 'styles' | 'meta'
    let wordWrap = true;
    let searchTerm = '';

    // DOM Elements
    const snoopForm = document.getElementById('snoop-form');
    const urlInput = document.getElementById('url-input');
    const pasteBtn = document.getElementById('paste-btn');
    const clearBtn = document.getElementById('clear-btn');
    const submitBtn = document.getElementById('submit-btn');
    const alertBanner = document.getElementById('alert-banner');
    const alertMessage = document.getElementById('alert-message');
    const resultsWrapper = document.getElementById('results-wrapper');

    // Overview Stats Elements
    const resPageTitle = document.getElementById('res-page-title');
    const badgeStatus = document.getElementById('badge-status');
    const badgeTime = document.getElementById('badge-time');
    const badgeSize = document.getElementById('badge-size');
    const statScripts = document.getElementById('stat-scripts');
    const statStyles = document.getElementById('stat-styles');
    const statImages = document.getElementById('stat-images');
    const statLinks = document.getElementById('stat-links');

    // Code Toolbar Controls
    const btnModeFormatted = document.getElementById('btn-mode-formatted');
    const btnModeRaw = document.getElementById('btn-mode-raw');
    const tagFilterSelect = document.getElementById('tag-filter-select');
    const wordWrapBtn = document.getElementById('word-wrap-btn');
    const codeSearchInput = document.getElementById('code-search-input');
    const searchMatchCount = document.getElementById('search-match-count');
    const copyCodeBtn = document.getElementById('copy-code-btn');
    const codeTableBody = document.getElementById('code-table-body');
    const codeLinesBadge = document.getElementById('code-lines-badge');

    // Initialize Lucide Icons
    if (window.lucide) {
        lucide.createIcons();
    }

    // Input handlers
    urlInput?.addEventListener('input', () => {
        const val = urlInput.value.trim();
        if (clearBtn) {
            clearBtn.style.display = val.length > 0 ? 'inline-flex' : 'none';
        }
        hideAlert();
    });

    pasteBtn?.addEventListener('click', async () => {
        try {
            const text = await navigator.clipboard.readText();
            if (text && urlInput) {
                urlInput.value = text.trim();
                if (clearBtn) clearBtn.style.display = 'inline-flex';
                hideAlert();
            }
        } catch (err) {
            console.warn('Paste failed:', err);
        }
    });

    clearBtn?.addEventListener('click', () => {
        if (urlInput) {
            urlInput.value = '';
            clearBtn.style.display = 'none';
            urlInput.focus();
            hideAlert();
        }
    });

    function showAlert(msg) {
        if (!alertBanner || !alertMessage) return;
        alertMessage.textContent = msg;
        alertBanner.classList.remove('hidden');
    }

    function hideAlert() {
        if (alertBanner) alertBanner.classList.add('hidden');
    }

    // Form Submit
    snoopForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        hideAlert();

        let rawUrl = urlInput.value.trim();
        if (!rawUrl) {
            showAlert('Please enter a website URL.');
            return;
        }

        if (!rawUrl.startsWith('http://') && !rawUrl.startsWith('https://')) {
            rawUrl = 'https://' + rawUrl;
            urlInput.value = rawUrl;
        }

        // Set Loading state
        setLoading(true);

        try {
            const response = await fetch('/tool/website-page-snooper/api/snoop', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: rawUrl, tool_slug: 'website-page-snooper' })
            });

            const json = await response.json();

            if (response.ok && json.success && json.data) {
                currentSnoopData = json.data;
                renderSnoopResults(json.data);
                resultsWrapper?.classList.remove('hidden');
                if (window.lucide) lucide.createIcons();
            } else {
                showAlert(json.detail || json.error || 'Failed to snoop webpage HTML source.');
            }
        } catch (err) {
            console.error('Snoop fetch error:', err);
            showAlert('Unable to connect to backend server. Please verify the URL and try again.');
        } finally {
            setLoading(false);
        }
    });

    function setLoading(isLoading) {
        if (!submitBtn) return;
        if (isLoading) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = `
                <i data-lucide="refresh-cw" class="w-4 h-4 animate-spin"></i>
                <span>Fetching HTML Source...</span>
            `;
        } else {
            submitBtn.disabled = false;
            submitBtn.innerHTML = `
                <i data-lucide="scan-line" class="w-4 h-4"></i>
                <span>Snoop Website HTML</span>
            `;
        }
        if (window.lucide) lucide.createIcons();
    }

    // Render Results
    function renderSnoopResults(data) {
        if (resPageTitle) resPageTitle.textContent = data.title || data.url;
        if (badgeStatus) {
            badgeStatus.textContent = `${data.statusCode} ${data.statusText || 'OK'}`;
            if (data.statusCode >= 400) {
                badgeStatus.className = 'px-3 py-1 rounded-full text-xs font-bold font-mono bg-rose-100 text-rose-800 border border-rose-200';
            } else {
                badgeStatus.className = 'px-3 py-1 rounded-full text-xs font-bold font-mono bg-emerald-100 text-emerald-800 border border-emerald-200';
            }
        }
        if (badgeTime) badgeTime.textContent = `${data.responseTime || 0} ms`;
        if (badgeSize) badgeSize.textContent = data.pageSize || '0 KB';

        const assets = data.assets || {};
        if (statScripts) statScripts.textContent = assets.scriptsCount ?? (assets.scripts?.length || 0);
        if (statStyles) statStyles.textContent = assets.stylesCount ?? (assets.styles?.length || 0);
        if (statImages) statImages.textContent = assets.imagesCount ?? (assets.images?.length || 0);
        if (statLinks) statLinks.textContent = assets.linksCount ?? (assets.links?.length || 0);

        renderCodeTable();
    }

    // Code Toolbar Handlers
    btnModeFormatted?.addEventListener('click', () => {
        viewMode = 'formatted';
        btnModeFormatted.className = 'px-2.5 py-1 rounded-lg text-white font-bold bg-indigo-600 shadow cursor-pointer transition';
        btnModeRaw.className = 'px-2.5 py-1 rounded-lg text-slate-400 hover:text-white font-semibold cursor-pointer transition';
        renderCodeTable();
    });

    btnModeRaw?.addEventListener('click', () => {
        viewMode = 'raw';
        btnModeRaw.className = 'px-2.5 py-1 rounded-lg text-white font-bold bg-indigo-600 shadow cursor-pointer transition';
        btnModeFormatted.className = 'px-2.5 py-1 rounded-lg text-slate-400 hover:text-white font-semibold cursor-pointer transition';
        renderCodeTable();
    });

    tagFilterSelect?.addEventListener('change', (e) => {
        tagFilter = e.target.value;
        renderCodeTable();
    });

    wordWrapBtn?.addEventListener('click', () => {
        wordWrap = !wordWrap;
        if (wordWrap) {
            wordWrapBtn.className = 'px-2.5 py-1.5 rounded-xl bg-indigo-600 text-white border border-indigo-500 font-bold cursor-pointer';
        } else {
            wordWrapBtn.className = 'px-2.5 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 font-bold cursor-pointer';
        }
        renderCodeTable();
    });

    codeSearchInput?.addEventListener('input', (e) => {
        searchTerm = e.target.value;
        renderCodeTable();
    });

    function getProcessedCode() {
        if (!currentSnoopData) return '';
        let code = viewMode === 'formatted' ? (currentSnoopData.formattedHtml || currentSnoopData.rawHtml) : currentSnoopData.rawHtml;
        if (!code) return '';

        if (tagFilter === 'scripts') {
            const matches = code.match(/<script[\s\S]*?<\/script>/gi);
            code = matches ? matches.join('\n\n') : '<!-- No <script> tags found -->';
        } else if (tagFilter === 'styles') {
            const matches = code.match(/<style[\s\S]*?<\/style>|<link[^>]*rel=["']stylesheet["'][^>]*>/gi);
            code = matches ? matches.join('\n\n') : '<!-- No <style> or CSS <link> tags found -->';
        } else if (tagFilter === 'meta') {
            const matches = code.match(/<meta[^>]*>/gi);
            code = matches ? matches.join('\n') : '<!-- No <meta> tags found -->';
        } else if (tagFilter === 'body') {
            const match = code.match(/<body[\s\S]*?<\/body>/i);
            code = match ? match[0] : code;
        }

        return code;
    }

    function renderCodeTable() {
        if (!codeTableBody) return;
        const code = getProcessedCode();
        const lines = code ? code.split('\n') : [];
        if (codeLinesBadge) {
            codeLinesBadge.textContent = `${lines.length.toLocaleString()} lines`;
        }

        let matchCount = 0;
        const searchRegex = searchTerm.trim() ? new RegExp(escapeRegex(searchTerm), 'gi') : null;

        let html = '';
        lines.forEach((line, idx) => {
            let isMatch = false;
            if (searchRegex && searchRegex.test(line)) {
                isMatch = true;
                const matches = line.match(searchRegex);
                matchCount += matches ? matches.length : 0;
            }

            const trClass = isMatch ? 'class="highlight-match"' : '';
            const codeClass = wordWrap ? 'line-code' : 'line-code no-wrap';

            html += `
                <tr ${trClass}>
                    <td class="line-num">${idx + 1}</td>
                    <td class="${codeClass}">${escapeHtml(line)}</td>
                </tr>
            `;
        });

        codeTableBody.innerHTML = html;

        if (searchTerm.trim() && searchMatchCount) {
            searchMatchCount.textContent = `${matchCount} match${matchCount === 1 ? '' : 'es'}`;
            searchMatchCount.classList.remove('hidden');
        } else if (searchMatchCount) {
            searchMatchCount.classList.add('hidden');
        }
    }

    // Copy Code Button
    copyCodeBtn?.addEventListener('click', () => {
        const code = getProcessedCode();
        if (!code) return;
        navigator.clipboard.writeText(code).then(() => {
            copyCodeBtn.innerHTML = `
                <i data-lucide="check" class="w-3.5 h-3.5 text-emerald-400"></i>
                <span class="text-emerald-400">Copied!</span>
            `;
            if (window.lucide) lucide.createIcons();
            setTimeout(() => {
                copyCodeBtn.innerHTML = `
                    <i data-lucide="copy" class="w-3.5 h-3.5"></i>
                    <span>Copy HTML</span>
                `;
                if (window.lucide) lucide.createIcons();
            }, 2000);
        });
    });

    // Helper Utility Functions
    function escapeHtml(str) {
        if (typeof str !== 'string') return '';
        return str
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
    }

    function escapeRegex(str) {
        return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    }
});
