// Open Graph Checker - Exact Result Format JavaScript

const API_BASE = '/api';

document.addEventListener('DOMContentLoaded', () => {
  initFormHandler();
  initKeyboardShortcuts();
});

function focusSearch() {
  alert('Search trigger activated!');
}

function initKeyboardShortcuts() {
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      focusSearch();
    }
  });
}

// Form Submission & Audit Request
function initFormHandler() {
  const form = document.getElementById('og-form');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const urlInput = document.getElementById('url-input');
    const uaSelect = document.getElementById('user-agent-select');

    const targetUrl = urlInput.value.trim();
    const userAgent = uaSelect ? uaSelect.value : 'browser';

    if (!targetUrl) return;

    showLoading(true);
    hideError();
    hideResults();

    try {
      const response = await fetch(`${API_BASE}/check-og`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: targetUrl, userAgent })
      });

      const data = await response.json();

      if (!response.ok || !data.success) {
        showError(
          'Website Audit Failed',
          data.error || 'Could not fetch website metadata or parse HTML. Check the URL.'
        );
        showLoading(false);
        return;
      }

      renderResults(data);

    } catch (err) {
      showError('Connection Error', `Failed to communicate with API backend: ${err.message}`);
    } finally {
      showLoading(false);
    }
  });
}

function showLoading(isLoading) {
  const loader = document.getElementById('loading-state');
  const submitBtn = document.getElementById('submit-btn');
  
  if (isLoading) {
    if (loader) loader.classList.remove('hidden');
    if (submitBtn) submitBtn.innerHTML = '<span>Processing Open Graph Check...</span>';
  } else {
    if (loader) loader.classList.add('hidden');
    if (submitBtn) submitBtn.innerHTML = '<span>Process Open Graph Check</span>';
  }
}

function showError(title, message) {
  const box = document.getElementById('error-alert');
  if (box) {
    document.getElementById('error-title').textContent = title;
    document.getElementById('error-message').textContent = message;
    box.classList.remove('hidden');
  }
}

function hideError() {
  const box = document.getElementById('error-alert');
  if (box) box.classList.add('hidden');
}

function hideResults() {
  const box = document.getElementById('results-container');
  if (box) box.classList.add('hidden');
}

// Render Results Matching User Screenshots
function renderResults(data) {
  const { ogMeta = {}, twitterMeta = {}, standardMeta = {}, url, finalUrl } = data;
  
  // Set URL in top table
  const displayUrl = finalUrl || url;
  const resUrlEl = document.getElementById('res-url');
  if (resUrlEl) resUrlEl.textContent = displayUrl;

  const tbody = document.getElementById('meta-result-tbody');
  tbody.innerHTML = '';

  // Order & gather tags
  const metaList = [];

  // Helper to add tag
  const addTag = (name, val) => {
    if (val && !metaList.some(item => item.name === name)) {
      metaList.push({ name, val });
    }
  };

  // Priority OG Tags (matches screenshot 1 order)
  addTag('og:title', ogMeta['og:title'] || twitterMeta['twitter:title'] || standardMeta.title);
  addTag('og:description', ogMeta['og:description'] || twitterMeta['twitter:description'] || standardMeta.description);
  addTag('og:url', ogMeta['og:url'] || displayUrl);
  addTag('og:image', ogMeta['og:image'] || twitterMeta['twitter:image']);
  addTag('og:image:width', ogMeta['og:image:width']);
  addTag('og:image:height', ogMeta['og:image:height']);
  addTag('og:image:alt', ogMeta['og:image:alt'] || twitterMeta['twitter:image:alt']);
  addTag('og:type', ogMeta['og:type'] || 'website');
  addTag('og:site_name', ogMeta['og:site_name']);

  // Add any remaining OG tags
  Object.entries(ogMeta).forEach(([key, val]) => {
    addTag(key, val);
  });

  // Add Twitter tags if present
  Object.entries(twitterMeta).forEach(([key, val]) => {
    addTag(key, val);
  });

  // Populate Table Rows
  metaList.forEach((item, index) => {
    const tr = document.createElement('tr');

    const srTd = document.createElement('td');
    srTd.className = 'sr-cell';
    srTd.textContent = index + 1;

    const tagTd = document.createElement('td');
    tagTd.className = 'tag-cell';
    tagTd.textContent = item.name;

    const valTd = document.createElement('td');
    valTd.className = 'val-cell';

    // If tag is og:image or twitter:image, display URL + image preview box underneath (screenshot 1)
    if ((item.name === 'og:image' || item.name === 'twitter:image') && item.val) {
      valTd.innerHTML = `
        <div>${escapeHtml(item.val)}</div>
        <div class="image-preview-container">
          <img src="${escapeHtml(item.val)}" alt="Meta Image Preview" onerror="this.parentElement.style.display='none';">
        </div>
      `;
    } else {
      valTd.textContent = item.val;
    }

    tr.appendChild(srTd);
    tr.appendChild(tagTd);
    tr.appendChild(valTd);
    tbody.appendChild(tr);
  });

  // Show Results Container
  const resultsBox = document.getElementById('results-container');
  resultsBox.classList.remove('hidden');
  resultsBox.scrollIntoView({ behavior: 'smooth' });
}

function escapeHtml(str) {
  if (typeof str !== 'string') return str;
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
