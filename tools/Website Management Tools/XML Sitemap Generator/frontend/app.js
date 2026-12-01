/**
 * XML Sitemap Generator - Tier C Universal Master Blueprint JavaScript Engine
 */

(function () {
  'use strict';

  // Constants
  const API_BASE_URL = window.location.origin.includes('localhost')
    ? window.location.origin
    : '';

  // State Management
  let isCrawling = false;
  let eventSource = null;
  let urls = [];
  let currentBaseUrl = '';
  let crawledCount = 0;

  // DOM Elements
  const crawlForm = document.getElementById('crawlForm');
  const urlInput = document.getElementById('urlInput');
  const submitBtn = document.getElementById('submitBtn');
  const stopBtn = document.getElementById('stopBtn');
  const stopCounter = document.getElementById('stopCounter');

  const toggleOptionsBtn = document.getElementById('toggleOptionsBtn');
  const optionsBtnText = document.getElementById('optionsBtnText');
  const optionsAccordion = document.getElementById('optionsAccordion');

  const modifiedDateSelect = document.getElementById('modifiedDateSelect');
  const maxPagesSelect = document.getElementById('maxPagesSelect');
  const changeFreqSelect = document.getElementById('changeFreqSelect');
  const prioritySelect = document.getElementById('prioritySelect');

  const errorAlert = document.getElementById('errorAlert');

  const xmlViewerSection = document.getElementById('xmlViewerSection');
  const crawlingBadge = document.getElementById('crawlingBadge');
  const liveCount = document.getElementById('liveCount');
  const includedUrlsCount = document.getElementById('includedUrlsCount');
  const xmlValidBadge = document.getElementById('xmlValidBadge');
  const targetUrlSub = document.getElementById('targetUrlSub');
  const xmlTableBody = document.getElementById('xmlTableBody');

  const copyXmlBtn = document.getElementById('copyXmlBtn');
  const copyBtnText = document.getElementById('copyBtnText');

  const currentYearSpan = document.getElementById('currentYear');
  const carouselTrackWrapper = document.querySelector('.carousel-track-wrapper');
  const carouselPrevBtn = document.getElementById('carouselPrevBtn');
  const carouselNextBtn = document.getElementById('carouselNextBtn');
  const searchTriggerBtn = document.getElementById('searchTriggerBtn');

  // Initialize
  document.addEventListener('DOMContentLoaded', () => {
    if (currentYearSpan) {
      currentYearSpan.textContent = new Date().getFullYear();
    }
    attachEventListeners();
  });

  // Event Listeners
  function attachEventListeners() {
    // Form Submit
    crawlForm.addEventListener('submit', (e) => {
      e.preventDefault();
      startCrawling();
    });

    // Stop Crawl
    stopBtn.addEventListener('click', cancelCrawling);

    // Toggle Options Accordion
    toggleOptionsBtn.addEventListener('click', () => {
      const isHidden = optionsAccordion.classList.contains('hidden');
      if (isHidden) {
        optionsAccordion.classList.remove('hidden');
        optionsBtnText.textContent = 'Hide Options';
      } else {
        optionsAccordion.classList.add('hidden');
        optionsBtnText.textContent = 'Crawl Options';
      }
    });

    // Option Changes -> Re-render XML preview in real time if urls exist
    [modifiedDateSelect, changeFreqSelect, prioritySelect].forEach((selectEl) => {
      if (selectEl) {
        selectEl.addEventListener('change', () => {
          if (urls.length > 0) renderXmlViewer();
        });
      }
    });

    // Copy XML
    copyXmlBtn.addEventListener('click', copyXmlToClipboard);

    // Carousel Navigation
    if (carouselPrevBtn && carouselTrackWrapper) {
      carouselPrevBtn.addEventListener('click', () => {
        carouselTrackWrapper.scrollBy({ left: -280, behavior: 'smooth' });
      });
    }

    if (carouselNextBtn && carouselTrackWrapper) {
      carouselNextBtn.addEventListener('click', () => {
        carouselTrackWrapper.scrollBy({ left: 280, behavior: 'smooth' });
      });
    }

    // Ctrl+K Search Shortcut
    window.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        urlInput.focus();
      }
    });

    if (searchTriggerBtn) {
      searchTriggerBtn.addEventListener('click', () => {
        urlInput.focus();
      });
    }
  }

  // Priority Calculation Logic
  function calculatePriority(url, depth) {
    try {
      const parsed = new URL(url);
      const path = parsed.pathname.replace(/\/$/, '');
      if (path === '' || path === '/') return 1.0;

      const segments = path.split('/').filter(Boolean);
      if (segments.length === 1) return 0.8;
      if (segments.length === 2) return 0.6;
      return 0.5;
    } catch {
      return Math.max(0.2, 1.0 - depth * 0.2);
    }
  }

  // XML Escaping
  function escapeXml(unsafe) {
    return String(unsafe).replace(/[<>&'"]/g, (c) => {
      switch (c) {
        case '<': return '&lt;';
        case '>': return '&gt;';
        case '&': return '&amp;';
        case "'": return '&apos;';
        case '"': return '&quot;';
        default: return c;
      }
    });
  }

  // Generate XML String according to selected options
  function generateSitemapXml(urlsList) {
    const valid = urlsList.filter((u) => !u.statusCode || (u.statusCode >= 200 && u.statusCode < 400));
    const nowStr = new Date().toISOString();

    const modDateMode = modifiedDateSelect ? modifiedDateSelect.value : 'none';
    const freqMode = changeFreqSelect ? changeFreqSelect.value : 'none';
    const prioMode = prioritySelect ? prioritySelect.value : 'none';

    const elements = valid.map((item) => {
      let tagLines = [];
      tagLines.push(`    <loc>${escapeXml(item.loc)}</loc>`);

      // Modified Date Tag
      if (modDateMode === 'server') {
        const lastmod = item.lastmod || nowStr;
        tagLines.push(`    <lastmod>${escapeXml(lastmod)}</lastmod>`);
      } else if (modDateMode === 'current') {
        tagLines.push(`    <lastmod>${escapeXml(nowStr)}</lastmod>`);
      }

      // Change Frequency Tag
      if (freqMode !== 'none') {
        tagLines.push(`    <changefreq>${escapeXml(freqMode)}</changefreq>`);
      }

      // Priority Tag
      if (prioMode === 'auto') {
        const pVal = item.priority !== undefined ? item.priority : calculatePriority(item.loc, item.depth);
        tagLines.push(`    <priority>${pVal.toFixed(1)}</priority>`);
      } else if (prioMode !== 'none') {
        const pVal = parseFloat(prioMode) || 0.8;
        tagLines.push(`    <priority>${pVal.toFixed(1)}</priority>`);
      }

      return `  <url>\n${tagLines.join('\n')}\n  </url>`;
    }).join('\n');

    return `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${elements}
</urlset>`;
  }

  // Highlight XML Line
  function highlightXmlLine(line) {
    if (line.startsWith('<?xml')) {
      return `<span class="xml-meta">${escapeXml(line)}</span>`;
    }

    const parts = line.split(/(<[^>]+>)/g);
    return parts.map((part) => {
      if (part.startsWith('<') && part.endsWith('>')) {
        return `<span class="xml-tag">${escapeXml(part)}</span>`;
      }
      if (part.startsWith('http://') || part.startsWith('https://')) {
        return `<span class="xml-url">${escapeXml(part)}</span>`;
      }
      return `<span class="xml-val">${escapeXml(part)}</span>`;
    }).join('');
  }

  // Start Crawling via SSE
  function startCrawling() {
    let rawUrl = urlInput.value.trim();
    if (!rawUrl) return;

    if (!/^https?:\/\//i.test(rawUrl)) {
      rawUrl = 'https://' + rawUrl;
    }

    if (eventSource) {
      eventSource.close();
      eventSource = null;
    }

    isCrawling = true;
    urls = [];
    crawledCount = 0;
    currentBaseUrl = rawUrl;

    // UI State Updates
    errorAlert.classList.add('hidden');
    errorAlert.textContent = '';
    submitBtn.classList.add('hidden');
    stopBtn.classList.remove('hidden');
    stopCounter.textContent = '0';
    urlInput.disabled = true;

    xmlViewerSection.classList.remove('hidden');
    crawlingBadge.classList.remove('hidden');
    liveCount.textContent = '0';
    targetUrlSub.textContent = rawUrl;

    renderXmlViewer();

    // Set robust defaults behind the scenes
    const queryParams = new URLSearchParams({
      url: rawUrl,
      maxPages: maxPagesSelect ? maxPagesSelect.value : '50',
      maxDepth: '5',
      ignoreQuery: 'true',
      subdomains: 'false',
    });

    const sseUrl = `${API_BASE_URL}/api/crawl?${queryParams.toString()}`;
    eventSource = new EventSource(sseUrl);

    eventSource.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data);

        if (data.type === 'crawled') {
          crawledCount = data.stats.crawledCount;
          stopCounter.textContent = String(crawledCount);
          liveCount.textContent = String(crawledCount);

          const existingIdx = urls.findIndex((u) => u.loc === data.entry.loc);
          if (existingIdx >= 0) {
            urls[existingIdx] = { ...urls[existingIdx], ...data.entry };
          } else {
            urls.push(data.entry);
          }

          renderXmlViewer();
        } else if (data.type === 'complete') {
          stopCrawlingState();
        } else if (data.type === 'error') {
          showError(data.message || 'An error occurred during crawling.');
          stopCrawlingState();
        }
      } catch (err) {
        console.error('SSE parse error:', err);
      }
    };

    eventSource.onerror = () => {
      stopCrawlingState();
    };
  }

  // Cancel Crawling
  function cancelCrawling() {
    stopCrawlingState();
  }

  function stopCrawlingState() {
    if (eventSource) {
      eventSource.close();
      eventSource = null;
    }
    isCrawling = false;

    submitBtn.classList.remove('hidden');
    stopBtn.classList.add('hidden');
    crawlingBadge.classList.add('hidden');
    urlInput.disabled = false;
  }

  // Render XML Table Lines
  function renderXmlViewer() {
    const validCount = urls.filter((u) => !u.statusCode || (u.statusCode >= 200 && u.statusCode < 400)).length;
    includedUrlsCount.textContent = `${validCount} URLs included in sitemap`;
    xmlValidBadge.textContent = `${validCount} URLs included`;

    const xmlText = generateSitemapXml(urls);
    const lines = xmlText.split('\n');

    xmlTableBody.innerHTML = lines.map((line, idx) => {
      return `<tr>
        <td class="line-num">${idx + 1}</td>
        <td class="line-content">${highlightXmlLine(line)}</td>
      </tr>`;
    }).join('');
  }

  // Copy Output
  async function copyXmlToClipboard() {
    const xmlText = generateSitemapXml(urls);
    try {
      await navigator.clipboard.writeText(xmlText);
      copyBtnText.textContent = 'Copied Output!';
      setTimeout(() => {
        copyBtnText.textContent = 'Copy Output';
      }, 2000);
    } catch {
      alert('Failed to copy to clipboard.');
    }
  }

  function showError(msg) {
    errorAlert.textContent = msg;
    errorAlert.classList.remove('hidden');
  }

})();
