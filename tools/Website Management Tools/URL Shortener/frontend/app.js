document.addEventListener('DOMContentLoaded', () => {
  // DOM Elements
  const urlForm = document.getElementById('url-shorten-form');
  const urlInput = document.getElementById('long-url-input');
  const pasteBtn = document.getElementById('paste-btn');
  const clearBtn = document.getElementById('clear-btn');
  const charCounter = document.getElementById('char-counter');
  const errorBanner = document.getElementById('error-banner');
  const errorMessage = document.getElementById('error-message');
  const submitBtn = document.getElementById('submit-btn');

  const outputContainer = document.getElementById('output-container');
  const shortUrlText = document.getElementById('short-url-text');
  const clicksBadge = document.getElementById('clicks-badge');
  const targetUrlText = document.getElementById('target-url-text');
  const copyBtn = document.getElementById('copy-btn');
  const testLink = document.getElementById('test-link');

  let currentShortRecord = null;

  // Initialize Lucide Icons
  if (window.lucide) {
    lucide.createIcons();
  }

  // URL Input Counter & Clear Button
  urlInput?.addEventListener('input', updateInputState);

  function updateInputState() {
    if (!urlInput || !charCounter) return;
    const val = urlInput.value.trim();
    charCounter.textContent = `${val.length} chars`;
    if (clearBtn) {
      if (val.length > 0) {
        clearBtn.style.display = 'inline-flex';
      } else {
        clearBtn.style.display = 'none';
      }
    }
    hideError();
  }

  pasteBtn?.addEventListener('click', async () => {
    try {
      const text = await navigator.clipboard.readText();
      if (text && urlInput) {
        urlInput.value = text.trim();
        updateInputState();
      }
    } catch (err) {
      console.warn('Paste exception:', err);
    }
  });

  clearBtn?.addEventListener('click', () => {
    if (!urlInput) return;
    urlInput.value = '';
    updateInputState();
    urlInput.focus();
  });

  function showError(msg) {
    if (!errorMessage || !errorBanner) return;
    errorMessage.textContent = msg;
    errorBanner.classList.remove('hidden');
  }

  function hideError() {
    if (!errorBanner) return;
    errorBanner.classList.add('hidden');
  }

  function isValidUrl(str) {
    try {
      const target = str.trim();
      if (!target) return false;
      const formatted = /^https?:\/\//i.test(target) ? target : `https://${target}`;
      const parsed = new URL(formatted);
      return parsed.hostname.length > 0;
    } catch {
      return false;
    }
  }

  // Form Submit Handler
  urlForm?.addEventListener('submit', async (e) => {
    e.preventDefault();
    hideError();

    let rawUrl = urlInput.value.trim();
    if (!rawUrl) {
      showError('Please enter a destination long URL to shorten.');
      return;
    }

    if (!isValidUrl(rawUrl)) {
      showError('Please enter a valid website URL (e.g. https://google.com or https://youtube.com)');
      return;
    }

    if (!rawUrl.startsWith('http://') && !rawUrl.startsWith('https://')) {
      rawUrl = 'https://' + rawUrl;
      urlInput.value = rawUrl;
    }

    // Set Loading state
    submitBtn.disabled = true;
    submitBtn.innerHTML = `
      <i data-lucide="refresh-cw" class="w-4 h-4 animate-spin"></i>
      <span>Processing Short URL...</span>
    `;
    if (window.lucide) lucide.createIcons();

    try {
      const res = await fetch('/api/shorten', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ originalUrl: rawUrl })
      });

      const data = await res.json();

      if (res.ok && data.success) {
        currentShortRecord = data.data;
        renderOutput(data.data);
      } else {
        showError(data.detail || data.error || 'Failed to create short link.');
      }
    } catch (err) {
      console.error('Shorten error:', err);
      showError('Unable to connect to backend server.');
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = `
        <i data-lucide="sparkles" class="w-4 h-4"></i>
        <span>Process URL Shortener</span>
      `;
      if (window.lucide) lucide.createIcons();
    }
  });

  function renderOutput(data) {
    if (!outputContainer) return;
    const finalShortUrl = `${window.location.origin}/s/${data.short_code}`;
    
    if (shortUrlText) shortUrlText.textContent = finalShortUrl;
    if (clicksBadge) clicksBadge.textContent = `${data.click_count || 0} Clicks`;
    if (targetUrlText) targetUrlText.textContent = `Target: ${data.original_url}`;
    if (testLink) testLink.href = finalShortUrl;
    
    outputContainer.classList.remove('hidden');
    if (window.lucide) lucide.createIcons();
  }

  // Copy Button Handler
  copyBtn?.addEventListener('click', () => {
    if (!currentShortRecord) return;
    const urlToCopy = `${window.location.origin}/s/${currentShortRecord.short_code}`;
    navigator.clipboard.writeText(urlToCopy).then(() => {
      copyBtn.innerHTML = `
        <i data-lucide="check" class="w-3.5 h-3.5 text-emerald-600"></i>
        <span class="text-emerald-600">Copied!</span>
      `;
      if (window.lucide) lucide.createIcons();
      setTimeout(() => {
        copyBtn.innerHTML = `
          <i data-lucide="copy" class="w-3.5 h-3.5 text-indigo-600"></i>
          <span>Copy Output</span>
        `;
        if (window.lucide) lucide.createIcons();
      }, 2000);
    });
  });
});
