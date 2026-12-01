/**
 * Open Graph Generator - Tier C Universal Master App Engine
 * Clean, lightweight, real-time generator logic with Auto-Scroll to Result
 */

(function () {
  'use strict';

  const API_BASE = '/tool/open-graph-generator/api';

  // Application State
  const state = {
    title: '',
    siteName: '',
    siteUrl: '',
    description: '',
    ogType: 'Article',
    numImages: 1,
    imageUrls: [''],
    scraping: false
  };

  // DOM Elements
  const DOM = {
    // Search Modal
    searchModal: document.getElementById('searchModal'),
    searchTriggerBtn: document.getElementById('searchTriggerBtn'),
    globalSearchInput: document.getElementById('globalSearchInput'),

    // Scraper
    scrapeForm: document.getElementById('scrapeForm'),
    scrapeUrlInput: document.getElementById('scrapeUrlInput'),
    scrapeBtn: document.getElementById('scrapeBtn'),
    scrapeBtnText: document.getElementById('scrapeBtnText'),
    scrapeBtnIcon: document.getElementById('scrapeBtnIcon'),

    // Form Inputs
    inputTitle: document.getElementById('inputTitle'),
    inputSiteName: document.getElementById('inputSiteName'),
    inputSiteUrl: document.getElementById('inputSiteUrl'),
    inputDescription: document.getElementById('inputDescription'),
    selectOgType: document.getElementById('selectOgType'),
    selectNumImages: document.getElementById('selectNumImages'),
    imageInputsContainer: document.getElementById('imageInputsContainer'),
    resetBtn: document.getElementById('resetBtn'),
    processBtn: document.getElementById('processBtn'),

    // Result Code Exporter
    resultCodeSection: document.querySelector('.result-code-section'),
    formattedCodeContainer: document.getElementById('formattedCodeContainer'),
    copyCodeBtn: document.getElementById('copyCodeBtn'),
    copyBtnText: document.getElementById('copyBtnText')
  };

  // Smooth Auto-scroll Helper
  function scrollToResult() {
    if (DOM.resultCodeSection) {
      DOM.resultCodeSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  // Initialize App
  function init() {
    bindEvents();
    renderImageInputs();
    updateFormFromState();
    renderCodeOutput();
  }

  // Bind Form & UI Event Listeners
  function bindEvents() {
    // Inputs change handlers
    DOM.inputTitle.addEventListener('input', (e) => {
      state.title = e.target.value;
      renderCodeOutput();
    });

    DOM.inputSiteName.addEventListener('input', (e) => {
      state.siteName = e.target.value;
      renderCodeOutput();
    });

    DOM.inputSiteUrl.addEventListener('input', (e) => {
      state.siteUrl = e.target.value;
      renderCodeOutput();
    });

    DOM.inputDescription.addEventListener('input', (e) => {
      state.description = e.target.value;
      renderCodeOutput();
    });

    DOM.selectOgType.addEventListener('change', (e) => {
      state.ogType = e.target.value;
      renderCodeOutput();
    });

    DOM.selectNumImages.addEventListener('change', (e) => {
      const count = parseInt(e.target.value, 10) || 1;
      state.numImages = count;
      while (state.imageUrls.length < count) state.imageUrls.push('');
      state.imageUrls = state.imageUrls.slice(0, count);
      renderImageInputs();
      renderCodeOutput();
    });

    // Primary CTA Action Trigger -> Render and Smooth Scroll to Result
    DOM.processBtn.addEventListener('click', () => {
      renderCodeOutput();
      scrollToResult();
    });

    // Reset Button
    DOM.resetBtn.addEventListener('click', () => {
      state.title = '';
      state.siteName = '';
      state.siteUrl = '';
      state.description = '';
      state.ogType = 'Article';
      state.numImages = 1;
      state.imageUrls = [''];

      renderImageInputs();
      updateFormFromState();
      renderCodeOutput();
    });

    // Scraper Form
    DOM.scrapeForm.addEventListener('submit', handleScrape);

    // Copy Code
    DOM.copyCodeBtn.addEventListener('click', handleCopyCode);

    // Search Modal (Ctrl+K)
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        DOM.searchModal.classList.remove('hidden');
        DOM.globalSearchInput.focus();
      } else if (e.key === 'Escape') {
        DOM.searchModal.classList.add('hidden');
      }
    });

    DOM.searchTriggerBtn.addEventListener('click', () => {
      DOM.searchModal.classList.remove('hidden');
      DOM.globalSearchInput.focus();
    });

    DOM.searchModal.addEventListener('click', (e) => {
      if (e.target === DOM.searchModal) DOM.searchModal.classList.add('hidden');
    });

    // FAQ Accordion
    document.querySelectorAll('.faq-question').forEach((btn) => {
      btn.addEventListener('click', () => {
        const item = btn.parentElement;
        item.classList.toggle('open');
      });
    });
  }

  // Render Image Input Fields Dynamically
  function renderImageInputs() {
    DOM.imageInputsContainer.innerHTML = '';
    for (let i = 0; i < state.numImages; i++) {
      const group = document.createElement('div');
      group.className = 'form-group';
      group.innerHTML = `
        <label for="inputImg_${i}">Image ${i + 1} URL (og:image)</label>
        <input type="text" id="inputImg_${i}" value="${state.imageUrls[i] || ''}" placeholder="https://example.com/og-image.jpg" class="form-input-glass">
      `;
      DOM.imageInputsContainer.appendChild(group);

      const inputEl = group.querySelector('input');
      inputEl.addEventListener('input', (e) => {
        state.imageUrls[i] = e.target.value;
        renderCodeOutput();
      });
    }
  }

  function updateFormFromState() {
    DOM.inputTitle.value = state.title;
    DOM.inputSiteName.value = state.siteName;
    DOM.inputSiteUrl.value = state.siteUrl;
    DOM.inputDescription.value = state.description;
    DOM.selectOgType.value = state.ogType;
    DOM.selectNumImages.value = state.numImages;
  }

  // Render Generated Result Code (HTML Meta Tags with exact syntax highlighting)
  function renderCodeOutput() {
    DOM.formattedCodeContainer.innerHTML = generateHTMLCodeHTML();
  }

  function generateHTMLCodeHTML() {
    const tagList = [
      { property: 'og:title', content: state.title },
      { property: 'og:site_name', content: state.siteName },
      { property: 'og:url', content: state.siteUrl },
      { property: 'og:description', content: state.description },
      { property: 'og:type', content: state.ogType ? state.ogType.toLowerCase() : 'article' }
    ];

    state.imageUrls.forEach((img) => {
      tagList.push({ property: 'og:image', content: img || '' });
    });

    return tagList.map(tag => {
      return `<div><span class="syn-bracket">&lt;meta </span><span class="syn-attr">property=</span><span class="syn-val">"${escapeHTML(tag.property)}"</span><span class="syn-attr"> content=</span><span class="syn-val">"${escapeHTML(tag.content)}"</span><span class="syn-bracket">&gt;</span></div>`;
    }).join('');
  }

  function getRawCodeText() {
    const tagList = [
      { property: 'og:title', content: state.title },
      { property: 'og:site_name', content: state.siteName },
      { property: 'og:url', content: state.siteUrl },
      { property: 'og:description', content: state.description },
      { property: 'og:type', content: state.ogType ? state.ogType.toLowerCase() : 'article' }
    ];
    state.imageUrls.forEach((img) => {
      tagList.push({ property: 'og:image', content: img || '' });
    });

    return tagList.map(tag => `<meta property="${tag.property}" content="${tag.content}">`).join('\n');
  }

  function escapeHTML(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // Scraper API Integration
  async function handleScrape(e) {
    e.preventDefault();
    const targetUrl = DOM.scrapeUrlInput.value.trim();
    if (!targetUrl) return;

    state.scraping = true;
    DOM.scrapeBtn.disabled = true;
    DOM.scrapeBtnText.textContent = 'Fetching...';

    try {
      const res = await fetch(`${API_BASE}/scrape-og`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: targetUrl })
      });

      const json = await res.json();
      if (res.ok && json.success && json.data) {
        const d = json.data;
        if (d.title) state.title = d.title;
        if (d.siteName) state.siteName = d.siteName;
        if (d.canonical) state.siteUrl = d.canonical;
        if (d.description) state.description = d.description;
        if (d.type) state.ogType = d.type.charAt(0).toUpperCase() + d.type.slice(1);

        if (d.image) {
          state.numImages = 1;
          state.imageUrls = [d.image];
        }

        renderImageInputs();
        updateFormFromState();
        renderCodeOutput();
        scrollToResult();
      }
    } catch (err) {
      // Quiet fail
    } finally {
      state.scraping = false;
      DOM.scrapeBtn.disabled = false;
      DOM.scrapeBtnText.textContent = 'Import OG Tags';
    }
  }

  // Copy Code Handler
  function handleCopyCode() {
    const rawText = getRawCodeText();
    navigator.clipboard.writeText(rawText).then(() => {
      DOM.copyBtnText.textContent = 'Copied!';
      setTimeout(() => { DOM.copyBtnText.textContent = 'Copy Output'; }, 2000);
    }).catch(() => {});
  }

  // Initialize on DOM Ready
  document.addEventListener('DOMContentLoaded', init);
})();
