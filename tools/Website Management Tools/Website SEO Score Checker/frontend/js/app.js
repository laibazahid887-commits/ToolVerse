// Website SEO Score Checker - Vanilla JS Application Logic

document.addEventListener('DOMContentLoaded', () => {
  // Elements
  const searchForm = document.getElementById('searchForm');
  const urlInput = document.getElementById('urlInput');
  const keywordInput = document.getElementById('keywordInput');
  const btnAnalyze = document.getElementById('btnAnalyze');
  const btnAnalyzeText = document.getElementById('btnAnalyzeText');
  const errorBanner = document.getElementById('errorBanner');
  const errorMessageText = document.getElementById('errorMessageText');

  const resultsDashboard = document.getElementById('resultsDashboard');
  const featuresSection = document.getElementById('featuresSection');

  const scoreGaugeSvg = document.getElementById('scoreGaugeSvg');
  const scoreValueText = document.getElementById('scoreValueText');
  const scoreBadgeText = document.getElementById('scoreBadgeText');
  const domainText = document.getElementById('domainText');
  const fullUrlLink = document.getElementById('fullUrlLink');
  const targetKeywordTag = document.getElementById('targetKeywordTag');

  const passedCountText = document.getElementById('passedCountText');
  const warningsCountText = document.getElementById('warningsCountText');
  const errorsCountText = document.getElementById('errorsCountText');
  const speedCountText = document.getElementById('speedCountText');

  const textToHtmlRatioText = document.getElementById('textToHtmlRatioText');
  const gzipStatusText = document.getElementById('gzipStatusText');
  const schemaStatusText = document.getElementById('schemaStatusText');
  const httpsStatusText = document.getElementById('httpsStatusText');

  const keywordAuditSection = document.getElementById('keywordAuditSection');
  const topKeywordsSection = document.getElementById('topKeywordsSection');
  const topKeywordsTableBody = document.getElementById('topKeywordsTableBody');

  const categoriesContainer = document.getElementById('categoriesContainer');

  // History Sidebar Elements
  const btnToggleHistory = document.getElementById('btnToggleHistory');
  const historyCountBadge = document.getElementById('historyCountBadge');
  const historyOverlay = document.getElementById('historyOverlay');
  const btnCloseDrawer = document.getElementById('btnCloseDrawer');
  const historyItemsContainer = document.getElementById('historyItemsContainer');

  const btnPrintReport = document.getElementById('btnPrintReport');

  // State
  let currentAuditResult = null;
  let activeFilter = 'all';
  let auditHistory = [];
  const expandedRecommendations = {};

  const API_BASE = window.location.protocol.startsWith('http')
    ? '/api'
    : 'http://127.0.0.1:5000/api';

  // --- 1. AUDIT ANALYSIS SUBMISSION ---
  searchForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const url = urlInput.value.trim();
    const keyword = keywordInput.value.trim();

    if (!url) {
      showError('Please enter a valid website URL (e.g. wikipedia.org)');
      return;
    }

    runAnalysis(url, keyword);
  });

  async function runAnalysis(urlToScan, kwToScan) {
    hideError();
    setLoading(true);

    try {
      const response = await fetch(`${API_BASE}/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: urlToScan, targetKeyword: kwToScan })
      });

      const data = await response.json();

      if (!response.ok || data.error) {
        showError(data.error || 'Failed to scan website. Please check the URL and try again.');
        if (data.tests) {
          currentAuditResult = data;
          renderAuditResults(data);
        }
      } else {
        currentAuditResult = data;
        urlInput.value = data.url || urlToScan;
        renderAuditResults(data);
        fetchHistory();
      }
    } catch (err) {
      console.error('API Fetch Error:', err);
      showError(err.message || 'Unable to connect to SEO analyzer backend service. Ensure backend is running.');
    } finally {
      setLoading(false);
    }
  }

  // --- 2. PRESET CLICK HANDLERS ---
  window.handlePreset = function(presetUrl, presetKw) {
    urlInput.value = presetUrl;
    keywordInput.value = presetKw;
    runAnalysis(presetUrl, presetKw);
  };

  // --- 3. RENDER RESULTS DASHBOARD ---
  function renderAuditResults(data) {
    if (featuresSection) featuresSection.style.display = 'none';
    if (resultsDashboard) {
      resultsDashboard.style.display = 'flex';
      resultsDashboard.classList.add('animate-fadeIn');
    }

    // Score & Header
    const score = data.score ?? 0;
    if (scoreValueText) scoreValueText.textContent = score;

    // Gauge Circle Calculation
    const radius = 54;
    const circumference = 2 * Math.PI * radius;
    const strokeDashoffset = circumference - (score / 100) * circumference;

    let strokeColor = '#10b981';
    let badgeClass = 'good';
    let badgeLabel = 'Good SEO';

    if (score < 50) {
      strokeColor = '#ef4444';
      badgeClass = 'poor';
      badgeLabel = 'Poor SEO';
    } else if (score < 80) {
      strokeColor = '#f59e0b';
      badgeClass = 'needs-work';
      badgeLabel = 'Needs Work';
    }

    if (scoreBadgeText) {
      scoreBadgeText.textContent = badgeLabel;
      scoreBadgeText.className = `score-badge ${badgeClass}`;
    }

    if (scoreGaugeSvg) {
      scoreGaugeSvg.innerHTML = `
        <circle cx="60" cy="60" r="${radius}" class="gauge-bg" />
        <circle cx="60" cy="60" r="${radius}" class="gauge-progress"
          stroke="${strokeColor}"
          stroke-dasharray="${circumference}"
          stroke-dashoffset="${strokeDashoffset}" />
      `;
    }

    if (domainText) domainText.textContent = data.details?.title || data.domain || data.url;
    if (fullUrlLink) {
      fullUrlLink.href = data.url;
      const span = fullUrlLink.querySelector('span');
      if (span) span.textContent = data.url;
    }

    if (targetKeywordTag) {
      if (data.targetKeyword) {
        targetKeywordTag.style.display = 'inline-block';
        targetKeywordTag.textContent = `Target: "${data.targetKeyword}"`;
      } else {
        targetKeywordTag.style.display = 'none';
      }
    }

    // Summary Metric Cards
    if (passedCountText) passedCountText.textContent = data.summary?.passed ?? 0;
    if (warningsCountText) warningsCountText.textContent = data.summary?.warnings ?? 0;
    if (errorsCountText) errorsCountText.textContent = data.summary?.errors ?? 0;
    if (speedCountText) speedCountText.textContent = `${data.summary?.responseTimeMs ?? 0} ms`;

    // Advanced Badges
    if (textToHtmlRatioText) textToHtmlRatioText.textContent = `${data.details?.textToHtmlRatio ?? 0}%`;

    if (gzipStatusText) {
      gzipStatusText.textContent = data.details?.isCompressed ? 'Active' : 'Disabled';
      gzipStatusText.className = `tech-tag-val ${data.details?.isCompressed ? 'text-emerald' : 'text-amber'}`;
    }

    if (schemaStatusText) {
      schemaStatusText.textContent = data.details?.hasJsonLd ? 'Detected' : 'Missing';
      schemaStatusText.className = `tech-tag-val ${data.details?.hasJsonLd ? 'text-emerald' : ''}`;
    }

    if (httpsStatusText) {
      httpsStatusText.textContent = data.details?.isHttps ? 'Active' : 'Insecure';
      httpsStatusText.className = `tech-tag-val ${data.details?.isHttps ? 'text-emerald' : 'text-rose'}`;
    }

    // Target Keyword Audit Box
    if (keywordAuditSection) {
      if (data.details?.keywordAudit) {
        const kw = data.details.keywordAudit;
        keywordAuditSection.style.display = 'flex';
        keywordAuditSection.innerHTML = `
          <div class="keyword-box-header">
            <div class="keyword-box-title">
              <svg class="w-5 h-5 text-accent-blue" width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>
              <span>Target Keyword Analysis: <strong class="text-accent-blue">"${kw.keyword}"</strong></span>
            </div>
            <span class="keyword-pill">Density: ${kw.density} (${kw.occurrences} matches)</span>
          </div>
          <div class="keyword-checks-grid">
            <div class="kw-check-card">
              <span>In Title Tag:</span>
              <span class="${kw.inTitle ? 'text-emerald' : 'text-rose'} font-bold">${kw.inTitle ? '✓ Yes' : '✗ No'}</span>
            </div>
            <div class="kw-check-card">
              <span>In Meta Description:</span>
              <span class="${kw.inMetaDescription ? 'text-emerald' : 'text-rose'} font-bold">${kw.inMetaDescription ? '✓ Yes' : '✗ No'}</span>
            </div>
            <div class="kw-check-card">
              <span>In H1 Heading:</span>
              <span class="${kw.inH1 ? 'text-emerald' : 'text-rose'} font-bold">${kw.inH1 ? '✓ Yes' : '✗ No'}</span>
            </div>
            <div class="kw-check-card">
              <span>In URL Slug:</span>
              <span class="${kw.inUrl ? 'text-emerald' : 'text-amber'} font-bold">${kw.inUrl ? '✓ Yes' : '⚠️ No'}</span>
            </div>
          </div>
        `;
      } else {
        keywordAuditSection.style.display = 'none';
      }
    }

    // Top Extracted Keywords Table
    if (topKeywordsSection && topKeywordsTableBody) {
      if (data.details?.topKeywords && data.details.topKeywords.length > 0) {
        topKeywordsSection.style.display = 'block';
        topKeywordsTableBody.innerHTML = data.details.topKeywords.map(item => `
          <tr>
            <td style="font-weight: 700; text-transform: capitalize;">${item.word}</td>
            <td style="font-family: var(--font-mono); color: #475569;">${item.count} matches</td>
            <td><span class="keyword-pill">${item.density}</span></td>
          </tr>
        `).join('');
      } else {
        topKeywordsSection.style.display = 'none';
      }
    }

    // Render Categories & Filter
    renderCategories();
  }

  // --- 4. RENDER CATEGORY CHECKS & FILTERING ---
  function renderCategories() {
    if (!currentAuditResult || !currentAuditResult.tests) return;

    // Filter tests
    const filteredTests = currentAuditResult.tests.filter(test => {
      if (activeFilter === 'all') return true;
      return test.status === activeFilter;
    });

    // Group tests by category
    const categoriesMap = {};
    filteredTests.forEach(test => {
      if (!categoriesMap[test.category]) categoriesMap[test.category] = [];
      categoriesMap[test.category].push(test);
    });

    if (Object.keys(categoriesMap).length === 0) {
      categoriesContainer.innerHTML = `
        <div class="category-card" style="padding: 2rem; text-align: center; color: var(--text-muted); font-size: 0.875rem;">
          No audit checks match the selected filter criteria.
        </div>
      `;
      return;
    }

    categoriesContainer.innerHTML = Object.entries(categoriesMap).map(([catName, tests]) => {
      const passed = tests.filter(t => t.status === 'passed').length;
      const warnings = tests.filter(t => t.status === 'warning').length;
      const errors = tests.filter(t => t.status === 'error').length;

      return `
        <div class="category-card">
          <div class="category-header">
            <div class="category-title-box">
              <h3 class="category-title">${catName}</h3>
              <span class="count-pill">${tests.length} checks</span>
            </div>
            <div class="category-counts">
              ${passed > 0 ? `<span class="count-badge passed">✓ ${passed} Passed</span>` : ''}
              ${warnings > 0 ? `<span class="count-badge warning">⚠️ ${warnings} Warnings</span>` : ''}
              ${errors > 0 ? `<span class="count-badge error">✗ ${errors} Errors</span>` : ''}
            </div>
          </div>
          <div class="test-list">
            ${tests.map(test => {
              const isExpanded = !!expandedRecommendations[test.id];
              let iconSvg = '';
              if (test.status === 'passed') {
                iconSvg = `<svg width="18" height="18" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"/></svg>`;
              } else if (test.status === 'warning') {
                iconSvg = `<svg width="18" height="18" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/></svg>`;
              } else {
                iconSvg = `<svg width="18" height="18" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M6 18L18 6M6 6l12 12"/></svg>`;
              }

              return `
                <div class="test-item">
                  <div class="test-main">
                    <div class="status-icon-wrapper ${test.status}">
                      ${iconSvg}
                    </div>
                    <div class="test-content">
                      <h4 class="test-title">${test.title}</h4>
                      <p class="test-desc">${test.description}</p>
                      ${test.recommendation ? `
                        <div class="recommendation-toggle">
                          <button type="button" class="btn-rec-toggle" onclick="toggleRecommendation('${test.id}')">
                            <svg width="14" height="14" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/></svg>
                            <span>${isExpanded ? 'Hide Fix Recommendation' : 'How to Fix Recommendation'}</span>
                          </button>
                          ${isExpanded ? `
                            <div class="rec-accordion-body">
                              <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24" style="flex-shrink:0; margin-top:2px;"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
                              <div>
                                <strong style="display:block; margin-bottom:2px; text-transform:uppercase; font-size:10px;">Fix Recommendation</strong>
                                ${test.recommendation}
                              </div>
                            </div>
                          ` : ''}
                        </div>
                      ` : ''}
                    </div>
                  </div>
                  <span class="weight-badge">W: ${test.scoreWeight}</span>
                </div>
              `;
            }).join('')}
          </div>
        </div>
      `;
    }).join('');
  }

  window.toggleRecommendation = function(testId) {
    expandedRecommendations[testId] = !expandedRecommendations[testId];
    renderCategories();
  };

  // --- 5. FILTER TABS HANDLERS ---
  window.setFilter = function(filterName) {
    activeFilter = filterName;
    document.querySelectorAll('.tab-btn').forEach(btn => {
      if (btn.dataset.filter === filterName) {
        btn.classList.add('active');
      } else {
        btn.classList.remove('active');
      }
    });
    renderCategories();
  };

  // --- 6. AUDIT HISTORY DRAWER ---
  if (btnToggleHistory && historyOverlay) {
    btnToggleHistory.addEventListener('click', () => {
      historyOverlay.classList.add('active');
    });
  }

  if (btnCloseDrawer && historyOverlay) {
    btnCloseDrawer.addEventListener('click', () => {
      historyOverlay.classList.remove('active');
    });
  }

  if (historyOverlay) {
    historyOverlay.addEventListener('click', (e) => {
      if (e.target === historyOverlay) {
        historyOverlay.classList.remove('active');
      }
    });
  }

  async function fetchHistory() {
    try {
      const res = await fetch(`${API_BASE}/history`);
      if (res.ok) {
        const data = await res.json();
        if (data.history) {
          auditHistory = data.history;
          if (historyCountBadge) historyCountBadge.textContent = auditHistory.length;
          renderHistoryDrawer();
        }
      }
    } catch (e) {
      console.warn('Could not fetch history:', e);
    }
  }

  function renderHistoryDrawer() {
    if (!historyItemsContainer) return;
    if (auditHistory.length === 0) {
      historyItemsContainer.innerHTML = `
        <div style="text-align: center; padding: 3rem 1rem; border: 2px dashed #e2e8f0; border-radius: 1rem;">
          <svg class="w-10 h-10 text-slate-300" style="margin: 0 auto 0.5rem;" width="36" height="36" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6l4 2"/></svg>
          <p style="font-size: 0.875rem; font-weight: 600;">No Recent Audits</p>
          <p style="font-size: 0.75rem; color: var(--text-muted); margin-top: 0.25rem;">Run a scan to build audit history.</p>
        </div>
      `;
      return;
    }

    historyItemsContainer.innerHTML = auditHistory.map(item => {
      let badgeClass = 'good';
      if (item.score < 50) badgeClass = 'poor';
      else if (item.score < 80) badgeClass = 'needs-work';

      const dateStr = item.created_at
        ? new Date(item.created_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
        : 'Recent';

      return `
        <div class="history-item-card" onclick="selectHistoryItem('${item.url}')">
          <div class="history-item-top">
            <div>
              <div class="history-domain">
                <svg width="14" height="14" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2 12h20M12 2a15.3 15.3 0 014 10 15.3 15.3 0 01-4 10 15.3 15.3 0 01-4-10 15.3 15.3 0 014-10z"/></svg>
                <span>${item.domain || item.url}</span>
              </div>
              <div class="history-time">${dateStr}</div>
            </div>
            <span class="history-score-pill score-badge ${badgeClass}">${item.score} / 100</span>
          </div>
          <div class="history-item-bottom">
            <span class="text-emerald">${item.passed_count ?? 0} Passed</span>
            <span class="text-amber">${item.warnings_count ?? 0} Warnings</span>
            <span class="text-rose">${item.errors_count ?? 0} Errors</span>
          </div>
        </div>
      `;
    }).join('');
  }

  window.selectHistoryItem = function(targetUrl) {
    if (historyOverlay) historyOverlay.classList.remove('active');
    urlInput.value = targetUrl;
    runAnalysis(targetUrl, '');
  };

  // --- 7. EXPORT / PRINT REPORT ---
  if (btnPrintReport) {
    btnPrintReport.addEventListener('click', () => {
      window.print();
    });
  }


  // Helpers
  function setLoading(isLoading) {
    btnAnalyze.disabled = isLoading;
    if (isLoading) {
      btnAnalyzeText.innerHTML = `
        <svg class="w-4 h-4 animate-spin" width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24" style="animation: spin 1s linear infinite;"><circle cx="12" cy="12" r="10" stroke-opacity="0.25" stroke-width="4"/><path fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
        <span>Scanning Website & Keyword...</span>
      `;
    } else {
      btnAnalyzeText.innerHTML = `
        <span>Analyze Website & Target Keyword</span>
        <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3"/></svg>
      `;
    }
  }

  function showError(msg) {
    errorMessageText.textContent = msg;
    errorBanner.style.display = 'flex';
  }

  function hideError() {
    errorBanner.style.display = 'none';
  }

  // Initial History Load
  fetchHistory();
});

// Inline Spin Animation CSS
const style = document.createElement('style');
style.textContent = `@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }`;
document.head.appendChild(style);

// --- TIER C BLUEPRINT HELPER FUNCTIONS ---
window.toggleFaq = function(buttonEl) {
  const item = buttonEl.closest('.faq-item');
  if (item) {
    item.classList.toggle('open');
  }
};

window.copyAuditSummary = function() {
  const domain = document.getElementById('domainText')?.textContent || 'Website';
  const score = document.getElementById('scoreValueText')?.textContent || '0';
  const passed = document.getElementById('passedCountText')?.textContent || '0';
  const warnings = document.getElementById('warningsCountText')?.textContent || '0';
  const errors = document.getElementById('errorsCountText')?.textContent || '0';
  const speed = document.getElementById('speedCountText')?.textContent || '0';

  const text = `SEO Audit Summary for ${domain}:\n- Overall Score: ${score}/100\n- Passed Checks: ${passed}\n- Warnings: ${warnings}\n- Errors: ${errors}\n- Response Speed: ${speed}\nScanned with ToolVerse Website SEO Score Checker.`;

  navigator.clipboard.writeText(text).then(() => {
    alert('Audit summary copied to clipboard!');
  }).catch(err => {
    console.error('Copy failed', err);
  });
};

window.shareAuditReport = function() {
  if (navigator.share) {
    navigator.share({
      title: 'Website SEO Audit Report',
      text: `Check out the SEO Audit results for ${document.getElementById('domainText')?.textContent || 'my website'}: Score ${document.getElementById('scoreValueText')?.textContent || '0'}/100.`,
      url: window.location.href
    }).catch(err => console.log('Share error', err));
  } else {
    window.copyAuditSummary();
  }
};

window.triggerSearchModal = function() {
  const urlInput = document.getElementById('urlInput');
  if (urlInput) {
    urlInput.focus();
    urlInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }
};

window.clearFormInputs = function() {
  const urlInput = document.getElementById('urlInput');
  const keywordInput = document.getElementById('keywordInput');
  const errorBanner = document.getElementById('errorBanner');
  if (urlInput) urlInput.value = '';
  if (keywordInput) keywordInput.value = '';
  if (errorBanner) errorBanner.style.display = 'none';
};

window.toggleOptionChip = function(labelEl) {
  const checkbox = labelEl.querySelector('input[type="checkbox"]');
  if (checkbox) {
    checkbox.checked = !checkbox.checked;
    labelEl.classList.toggle('active', checkbox.checked);
  }
};

window.toggleTheme = function() {
  document.body.classList.toggle('theme-glow');
};

document.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
    e.preventDefault();
    window.triggerSearchModal();
  }
});


