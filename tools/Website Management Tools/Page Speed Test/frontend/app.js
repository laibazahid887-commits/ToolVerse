// Page Speed Test Pro - Vanilla JavaScript App Controller

document.addEventListener('DOMContentLoaded', () => {
  // Initialize Lucide Icons
  if (window.lucide) {
    window.lucide.createIcons();
  }

  // Application State
  let currentStrategy = 'desktop';
  let currentSpeedData = null;
  let historyData = [];

  // DOM Elements
  const form = document.getElementById('speed-test-form');
  const targetUrlInput = document.getElementById('target-url');
  const analyzeBtn = document.getElementById('analyze-btn');
  const stratDesktop = document.getElementById('strat-desktop');
  const stratMobile = document.getElementById('strat-mobile');

  const progressContainer = document.getElementById('progress-container');
  const progressStepText = document.getElementById('progress-step-text');
  const progressBarFill = document.getElementById('progress-bar-fill');

  const errorBox = document.getElementById('error-box');
  const errorMessage = document.getElementById('error-message');

  const resultsDashboard = document.getElementById('results-dashboard');
  const reportUrlDisplay = document.getElementById('report-url-display');
  const reportStrategyBadge = document.getElementById('report-strategy-badge');
  const reportDateDisplay = document.getElementById('report-date-display');
  const retestBtn = document.getElementById('retest-btn');
  const shareBtn = document.getElementById('share-btn');
  const shareBtnText = document.getElementById('share-btn-text');

  const gaugeCircle = document.getElementById('gauge-circle');
  const scoreNumber = document.getElementById('score-number');
  const scoreRatingTitle = document.getElementById('score-rating-title');
  const scoreDomainSub = document.getElementById('score-domain-sub');

  const vitalsGrid = document.getElementById('vitals-grid');
  const networkMetricsGrid = document.getElementById('network-metrics-grid');
  const domainSummaryContent = document.getElementById('domain-summary-content');
  const connectionSpeedsBody = document.getElementById('connection-speeds-body');
  const largestObjectText = document.getElementById('largest-object-text');
  const slowestObjectText = document.getElementById('slowest-object-text');

  const imagesTitle = document.getElementById('images-title');
  const imagesTableBody = document.getElementById('images-table-body');
  const cssTitle = document.getElementById('css-title');
  const cssTableBody = document.getElementById('css-table-body');
  const jsTitle = document.getElementById('js-title');
  const jsTableBody = document.getElementById('js-table-body');

  const opportunitiesList = document.getElementById('opportunities-list');
  const diagnosticsList = document.getElementById('diagnostics-list');

  const historyTableBody = document.getElementById('history-table-body');
  const refreshHistoryBtn = document.getElementById('refresh-history-btn');

  // Strategy Toggle
  stratDesktop.addEventListener('click', () => {
    currentStrategy = 'desktop';
    stratDesktop.classList.add('active');
    stratMobile.classList.remove('active');
  });

  stratMobile.addEventListener('click', () => {
    currentStrategy = 'mobile';
    stratMobile.classList.add('active');
    stratDesktop.classList.remove('active');
  });

  // Fetch Initial History
  fetchHistory();

  // Form Submit Handler
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const url = targetUrlInput.value.trim();
    if (!url) return;

    await runSpeedTest(url, currentStrategy);
  });

  if (retestBtn) {
    retestBtn.addEventListener('click', () => {
      if (currentSpeedData && currentSpeedData.url) {
        runSpeedTest(currentSpeedData.url, currentSpeedData.strategy || currentStrategy);
      }
    });
  }

  if (shareBtn) {
    shareBtn.addEventListener('click', () => {
      if (!currentSpeedData) return;
      const shareUrl = `${window.location.origin}/?testId=${currentSpeedData.id || ''}`;
      navigator.clipboard.writeText(shareUrl).then(() => {
        showToast('Report link copied to clipboard!');
      }).catch(() => {
        showToast('Link ready: ' + shareUrl);
      });
      if (shareBtnText) shareBtnText.textContent = 'COPIED LINK!';
      setTimeout(() => {
        if (shareBtnText) shareBtnText.textContent = 'SHARE REPORT';
      }, 2500);
    });
  }

  function showToast(msg) {
    const toast = document.getElementById('toast');
    const toastMsg = document.getElementById('toast-message');
    if (!toast) return;
    if (toastMsg) toastMsg.textContent = msg;
    toast.classList.add('show');
    setTimeout(() => {
      toast.classList.remove('show');
    }, 3000);
  }

  // Sample URL & Clear Buttons
  const sampleUrlBtn = document.getElementById('sample-url-btn');
  const clearUrlBtn = document.getElementById('clear-url-btn');
  const copyBtn = document.getElementById('copy-btn');
  const downloadBtn = document.getElementById('download-btn');

  if (sampleUrlBtn) {
    sampleUrlBtn.addEventListener('click', () => {
      targetUrlInput.value = 'https://google.com';
    });
  }

  if (clearUrlBtn) {
    clearUrlBtn.addEventListener('click', () => {
      targetUrlInput.value = '';
      targetUrlInput.focus();
    });
  }

  if (copyBtn) {
    copyBtn.addEventListener('click', () => {
      if (!currentSpeedData) return;
      const jsonStr = JSON.stringify(currentSpeedData, null, 2);
      navigator.clipboard.writeText(jsonStr).then(() => {
        showToast('Audit output copied to clipboard!');
      });
    });
  }

  if (downloadBtn) {
    downloadBtn.addEventListener('click', () => {
      if (!currentSpeedData) return;
      const jsonStr = JSON.stringify(currentSpeedData, null, 2);
      const blob = new Blob([jsonStr], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `pagespeed-report-${currentSpeedData.domain || 'result'}.json`;
      a.click();
      URL.revokeObjectURL(url);
      showToast('Report JSON downloaded!');
    });
  }

  if (refreshHistoryBtn) {
    refreshHistoryBtn.addEventListener('click', fetchHistory);
  }

  // Speed Test Execution
  async function runSpeedTest(url, strategy) {
    showError('');
    resultsDashboard.classList.add('hidden');
    progressContainer.classList.remove('hidden');
    analyzeBtn.disabled = true;
    analyzeBtn.classList.add('opacity-75', 'cursor-not-allowed');

    // Progress simulation steps
    const steps = [
      'Establishing HTTPS connection to target host...',
      'Measuring DNS lookup, TCP handshake & TTFB latency...',
      'Auditing Core Web Vitals (LCP, FCP, CLS, INP)...',
      'Scanning text compression (GZIP/Brotli) & caching headers...',
      'Calculating overall performance score & generating recommendations...'
    ];

    let stepIdx = 0;
    updateProgress(steps[0], 15);

    const stepInterval = setInterval(() => {
      stepIdx++;
      if (stepIdx < steps.length) {
        const percent = Math.min(92, roundPercent(15 + stepIdx * 18));
        updateProgress(steps[stepIdx], percent);
      }
    }, 1100);

    try {
      const res = await fetch('/api/speed-test', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: url, strategy: strategy })
      });

      clearInterval(stepInterval);
      updateProgress('Processing audit report...', 100);

      const json = await res.json();
      if (json && json.data) {
        currentSpeedData = json.data;
        renderReport(json.data);
        fetchHistory();
      } else {
        showError(json.error || 'Unexpected server response structure.');
      }
    } catch (err) {
      clearInterval(stepInterval);
      showError(err.message || 'Failed to connect to speed test backend API.');
    } finally {
      setTimeout(() => {
        progressContainer.classList.add('hidden');
        analyzeBtn.disabled = false;
        analyzeBtn.classList.remove('opacity-75', 'cursor-not-allowed');
      }, 400);
    }
  }

  function roundPercent(val) {
    return Math.round(val);
  }

  function updateProgress(text, percent) {
    progressStepText.querySelector('span:last-child').textContent = text;
    progressBarFill.style.width = `${percent}%`;
  }

  function showError(msg) {
    if (!msg) {
      errorBox.classList.add('hidden');
      return;
    }
    errorMessage.textContent = msg;
    errorBox.classList.remove('hidden');
  }

  // Render Full Speed Audit Report
  function renderReport(data) {
    resultsDashboard.classList.remove('hidden');

    reportUrlDisplay.textContent = data.url;
    reportStrategyBadge.textContent = (data.strategy || 'DESKTOP').toUpperCase();
    reportDateDisplay.textContent = new Date(data.testedAt || Date.now()).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    renderGauge(data.performanceScore || 85, data.domain || '');
    renderCoreWebVitals(data.coreWebVitals || {});
    renderNetworkMetrics(data.timingMetrics || {}, data.pageStats || {});
    renderDetailedTables(data.detailedTables || {});
    renderRecommendations(data.opportunities || []);
    renderDiagnostics(data.diagnostics || []);

    if (window.lucide) window.lucide.createIcons();

    // Scroll smoothly to report
    resultsDashboard.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  // Render SVG Performance Gauge
  function renderGauge(score, domain) {
    if (!gaugeCircle) return;
    const totalCircumference = 263.89; // 2 * PI * 42
    const dashOffset = totalCircumference * (1 - score / 100.0);

    gaugeCircle.style.strokeDasharray = `${totalCircumference}`;
    gaugeCircle.style.strokeDashoffset = `${dashOffset}`;

    // Animate Number Counter
    let currentScore = 0;
    const duration = 800;
    const startTime = performance.now();

    function animate(now) {
      const elapsed = now - startTime;
      const progress = Math.min(1, elapsed / duration);
      currentScore = Math.round(progress * score);
      if (scoreNumber) scoreNumber.textContent = currentScore;
      if (progress < 1) {
        requestAnimationFrame(animate);
      }
    }
    requestAnimationFrame(animate);

    if (scoreDomainSub) scoreDomainSub.textContent = domain;

    if (scoreRatingTitle) {
      if (score >= 90) {
        gaugeCircle.style.stroke = '#10b981'; // Emerald
        scoreRatingTitle.textContent = 'GOOD PERFORMANCE';
        scoreRatingTitle.className = 'text-base font-black text-emerald-600 mt-2 uppercase tracking-wide';
      } else if (score >= 50) {
        gaugeCircle.style.stroke = '#f59e0b'; // Amber
        scoreRatingTitle.textContent = 'NEEDS IMPROVEMENT';
        scoreRatingTitle.className = 'text-base font-black text-amber-600 mt-2 uppercase tracking-wide';
      } else {
        gaugeCircle.style.stroke = '#ef4444'; // Red
        scoreRatingTitle.textContent = 'POOR PERFORMANCE';
        scoreRatingTitle.className = 'text-base font-black text-red-600 mt-2 uppercase tracking-wide';
      }
    }
  }

  // Render Core Web Vitals Grid
  function renderCoreWebVitals(vitals) {
    if (!vitalsGrid) return;
    vitalsGrid.innerHTML = '';
    const keys = ['lcp', 'fcp', 'cls', 'inp', 'ttfb'];

    keys.forEach((k) => {
      const item = vitals[k];
      if (!item) return;

      const rating = item.rating || 'GOOD';
      let badgeBg = 'bg-emerald-50 text-emerald-700 border-emerald-200';
      let dotBg = 'bg-emerald-500';

      if (rating === 'NEEDS_IMPROVEMENT') {
        badgeBg = 'bg-amber-50 text-amber-700 border-amber-200';
        dotBg = 'bg-amber-500';
      } else if (rating === 'POOR') {
        badgeBg = 'bg-red-50 text-red-700 border-red-200';
        dotBg = 'bg-red-500';
      }

      const card = document.createElement('div');
      card.className = 'p-4 rounded-xl border border-slate-200/80 bg-slate-50/50 flex flex-col justify-between space-y-2';
      card.innerHTML = `
        <div class="flex items-center justify-between text-xs font-bold text-slate-500">
          <span>${item.name || k.toUpperCase()}</span>
          <span class="px-2 py-0.5 rounded-md border text-[10px] uppercase font-extrabold ${badgeBg} flex items-center">
            <span class="w-1.5 h-1.5 rounded-full ${dotBg} mr-1"></span>
            ${rating.replace('_', ' ')}
          </span>
        </div>
        <div class="text-2xl font-black text-slate-900">${item.value}</div>
      `;
      vitalsGrid.appendChild(card);
    });
  }

  // Render Network Timing Metrics Grid
  function renderNetworkMetrics(timing, stats) {
    if (!networkMetricsGrid) return;
    networkMetricsGrid.innerHTML = '';
    const list = [
      { label: 'DNS Lookup', val: timing.dnsTime || '0 ms' },
      { label: 'TCP Handshake', val: timing.tcpTime || '0 ms' },
      { label: 'TTFB Latency', val: timing.ttfb || '0 ms' },
      { label: 'Download Time', val: timing.downloadTime || '0 ms' },
      { label: 'Total Load Time', val: timing.totalTime || '0 ms' },
      { label: 'Page Size', val: `${stats.pageSizeKB || 0} KB` }
    ];

    list.forEach((m) => {
      const box = document.createElement('div');
      box.className = 'bg-slate-50 p-3 rounded-xl border border-slate-200/80 text-center';
      box.innerHTML = `
        <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400 block mb-1">${m.label}</span>
        <span class="text-base font-black text-slate-900">${m.val}</span>
      `;
      networkMetricsGrid.appendChild(box);
    });
  }

  // Render Detailed Resource Breakdown Tables (Exact Screenshot Structure)
  function renderDetailedTables(tables) {
    const ds = tables.domainSummary || {};
    const cs = tables.connectionSpeeds || [];
    const oh = tables.objectHighlights || {};
    const tot = tables.totals || {};

    // 1. Domain Row Table
    const tblDomainVal = document.getElementById('tbl-domain-val');
    if (tblDomainVal) tblDomainVal.textContent = ds.domain || 'N/A';

    // 2. Metrics Table
    const tblSizeVal = document.getElementById('tbl-size-val');
    const tblLoadVal = document.getElementById('tbl-load-val');
    const tblDlVal = document.getElementById('tbl-dl-val');
    const tblAvgVal = document.getElementById('tbl-avg-val');

    if (tblSizeVal) tblSizeVal.textContent = ds.pageSizeKB || '0.0000';
    if (tblLoadVal) tblLoadVal.textContent = ds.loadTimeSec || '0.0000';
    if (tblDlVal) tblDlVal.textContent = ds.dlSpeedKBs || '0.0000';
    if (tblAvgVal) tblAvgVal.textContent = ds.avgSpeedKBs || '0.0000';

    // 3. Connection Speeds Body
    connectionSpeedsBody.innerHTML = '';
    cs.forEach((item) => {
      const tr = document.createElement('tr');
      tr.className = 'hover:bg-slate-50 transition-colors';
      tr.innerHTML = `
        <td class="py-2.5 px-4 font-semibold text-slate-800 border-r border-slate-100">${item.label}</td>
        <td class="py-2.5 px-4 font-bold text-indigo-600">${item.downloadTime}</td>
      `;
      connectionSpeedsBody.appendChild(tr);
    });

    // 4. Object Highlights
    largestObjectText.textContent = oh.largestObject || 'N/A';
    slowestObjectText.textContent = oh.slowestObject || 'N/A';

    // 5. Totals Table
    const tblTotalTime = document.getElementById('tbl-total-time');
    const tblTotalSize = document.getElementById('tbl-total-size');
    const tblImagesCnt = document.getElementById('tbl-images-cnt');
    const tblCssCnt = document.getElementById('tbl-css-cnt');
    const tblJsCnt = document.getElementById('tbl-js-cnt');

    if (tblTotalTime) tblTotalTime.textContent = tot.totalTimeSec || ds.loadTimeSec || '0.0000';
    if (tblTotalSize) tblTotalSize.textContent = tot.totalSizeKB || ds.pageSizeKB || '0.0000';

    const imgs = tables.images || [];
    const css = tables.cssFiles || [];
    const js = tables.jsFiles || [];

    if (tblImagesCnt) tblImagesCnt.textContent = imgs.length;
    if (tblCssCnt) tblCssCnt.textContent = css.length;
    if (tblJsCnt) tblJsCnt.textContent = js.length;

    // 6. Populate Images Table
    imagesTableBody.innerHTML = '';
    if (imgs.length === 0) {
      imagesTableBody.innerHTML = `<tr><td colspan="6" class="px-3 py-3 text-center text-slate-400">No external image tags found.</td></tr>`;
    } else {
      imgs.forEach((img) => {
        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-50 transition-colors';
        tr.innerHTML = `
          <td class="py-2 px-3 text-center text-slate-400 font-bold">${img.sr}</td>
          <td class="py-2 px-3 font-medium text-slate-800 truncate max-w-md" title="${img.url}">${img.url}</td>
          <td class="py-2 px-3 text-center text-slate-500 font-semibold">${img.width}</td>
          <td class="py-2 px-3 text-center text-slate-500 font-semibold">${img.height}</td>
          <td class="py-2 px-3 text-right font-bold text-slate-900">${img.sizeBytes || img.sizeFormatted}</td>
          <td class="py-2 px-3 text-right font-semibold text-indigo-600">${img.loadTimeSec}</td>
        `;
        imagesTableBody.appendChild(tr);
      });
    }

    // 7. Populate CSS Table
    cssTableBody.innerHTML = '';
    if (css.length === 0) {
      cssTableBody.innerHTML = `<tr><td colspan="4" class="px-3 py-3 text-center text-slate-400">No external CSS stylesheets found.</td></tr>`;
    } else {
      css.forEach((c) => {
        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-50 transition-colors';
        tr.innerHTML = `
          <td class="py-2 px-3 text-center text-slate-400 font-bold">${c.sr}</td>
          <td class="py-2 px-3 font-medium text-slate-800 truncate max-w-md" title="${c.url}">${c.url}</td>
          <td class="py-2 px-3 text-right font-bold text-slate-900">${c.sizeBytes || c.sizeFormatted}</td>
          <td class="py-2 px-3 text-right font-semibold text-indigo-600">${c.loadTimeSec}</td>
        `;
        cssTableBody.appendChild(tr);
      });
    }

    // 8. Populate JS Table
    jsTableBody.innerHTML = '';
    if (js.length === 0) {
      jsTableBody.innerHTML = `<tr><td colspan="4" class="px-3 py-3 text-center text-slate-400">No external JavaScript scripts found.</td></tr>`;
    } else {
      js.forEach((j) => {
        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-50 transition-colors';
        tr.innerHTML = `
          <td class="py-2 px-3 text-center text-slate-400 font-bold">${j.sr}</td>
          <td class="py-2 px-3 font-medium text-slate-800 truncate max-w-md" title="${j.url}">${j.url}</td>
          <td class="py-2 px-3 text-right font-bold text-slate-900">${j.sizeBytes || j.sizeFormatted}</td>
          <td class="py-2 px-3 text-right font-semibold text-indigo-600">${j.loadTimeSec}</td>
        `;
        jsTableBody.appendChild(tr);
      });
    }
  }

  // Render Opportunities / Recommendations List
  function renderRecommendations(opps) {
    opportunitiesList.innerHTML = '';
    if (!opps || opps.length === 0) {
      opportunitiesList.innerHTML = `
        <div class="p-4 bg-emerald-50 border border-emerald-200 rounded-xl text-xs font-semibold text-emerald-800 flex items-center space-x-2">
          <i data-lucide="check-circle" class="w-4 h-4 text-emerald-600"></i>
          <span>No critical optimization issues found! Target site is well optimized.</span>
        </div>
      `;
      return;
    }

    opps.forEach((opp) => {
      const card = document.createElement('div');
      card.className = 'p-4 bg-slate-50 border border-slate-200/80 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs';
      card.innerHTML = `
        <div>
          <h4 class="font-bold text-slate-900 text-sm mb-0.5">${opp.title}</h4>
          <p class="text-slate-500 font-medium">${opp.description}</p>
        </div>
        <span class="px-3 py-1 bg-amber-100 text-amber-800 rounded-lg font-bold shrink-0 self-start sm:self-center">
          ${opp.displayValue || 'Potential savings'}
        </span>
      `;
      opportunitiesList.appendChild(card);
    });
  }

  // Render Diagnostics Checklist
  function renderDiagnostics(diags) {
    diagnosticsList.innerHTML = '';
    diags.forEach((d) => {
      const isPass = d.status === 'Pass';
      const badgeBg = isPass ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : 'bg-amber-50 text-amber-700 border-amber-200';
      const card = document.createElement('div');
      card.className = 'p-4 bg-slate-50 border border-slate-200/80 rounded-xl text-xs space-y-1.5';
      card.innerHTML = `
        <div class="flex items-center justify-between font-bold">
          <span class="text-slate-900">${d.title}</span>
          <span class="px-2 py-0.5 rounded text-[10px] border ${badgeBg}">${d.status}</span>
        </div>
        <p class="text-slate-500 font-medium">${d.description}</p>
      `;
      diagnosticsList.appendChild(card);
    });
  }

  // Fetch & Render Test History
  async function fetchHistory() {
    try {
      const res = await fetch('/api/history?limit=10');
      const json = await res.json();
      if (json && json.history) {
        historyData = json.history;
        renderHistoryTable(historyData);
      }
    } catch (e) {
      console.warn('History fetch notice:', e.message);
    }
  }

  function renderHistoryTable(list) {
    if (!historyTableBody) return;
    historyTableBody.innerHTML = '';
    if (!list || list.length === 0) {
      historyTableBody.innerHTML = `<tr><td colspan="5" class="px-4 py-6 text-center text-slate-400">No test history recorded yet. Run your first audit above!</td></tr>`;
      return;
    }

    list.forEach((item) => {
      const score = item.performance_score || item.performanceScore || 85;
      let scoreBadge = 'bg-emerald-100 text-emerald-800';
      if (score < 50) scoreBadge = 'bg-red-100 text-red-800';
      else if (score < 90) scoreBadge = 'bg-amber-100 text-amber-800';

      const tr = document.createElement('tr');
      tr.className = 'hover:bg-slate-50 transition-colors';
      tr.innerHTML = `
        <td class="px-4 py-3 font-bold text-slate-900 truncate max-w-xs" title="${item.url}">${item.url}</td>
        <td class="px-4 py-3 text-center uppercase font-bold text-[10px] text-slate-500">${item.strategy || 'desktop'}</td>
        <td class="px-4 py-3 text-center font-black">
          <span class="px-2.5 py-1 rounded-full text-xs ${scoreBadge}">${score}</span>
        </td>
        <td class="px-4 py-3 text-right text-slate-400 text-xs">${new Date(item.created_at || Date.now()).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</td>
        <td class="px-4 py-3 text-center">
          <button data-id="${item.id}" class="view-history-btn px-3 py-1 bg-slate-900 hover:bg-slate-800 text-white font-bold text-[11px] rounded-lg transition-all cursor-pointer">
            VIEW REPORT
          </button>
        </td>
      `;
      historyTableBody.appendChild(tr);
    });

    // Attach click listeners to "VIEW REPORT" buttons
    document.querySelectorAll('.view-history-btn').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        const id = e.currentTarget.getAttribute('data-id');
        const found = historyData.find((h) => h.id === id);
        if (found) {
          const normalized = {
            id: found.id,
            url: found.url,
            domain: found.domain,
            strategy: found.strategy || 'desktop',
            performanceScore: found.performance_score || found.performanceScore,
            coreWebVitals: found.core_web_vitals || found.coreWebVitals,
            timingMetrics: found.timing_metrics || found.timingMetrics,
            pageStats: found.page_stats || found.pageStats,
            detailedTables: found.detailed_tables || found.detailedTables,
            opportunities: found.opportunities || [],
            diagnostics: found.diagnostics || [],
            testedAt: found.created_at || new Date().toISOString()
          };
          currentSpeedData = normalized;
          renderReport(normalized);
        }
      });
    });
  }
});
