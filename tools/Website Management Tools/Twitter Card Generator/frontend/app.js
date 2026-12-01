// Twitter Card Generator — Universal Tier C Master Blueprint Core

const API_BASE = '/tool/twitter-card-generator/api';

const DEFAULT_CARD = {
  cardType: 'summary_large_image',
  site: '@',
  creator: '',
  title: '',
  description: '',
  image: '',
  appName: '',
  appIphoneId: '',
  appIpadId: '',
  appGoogleplayId: '',
  appCountry: '',
  playerUrl: '',
  playerWidth: '',
  playerHeight: ''
};

let currentCard = { ...DEFAULT_CARD };

// DOM Elements
const cardTypeSelect = document.getElementById('card-type');
const siteHandleInput = document.getElementById('site-handle');
const primaryTitleInput = document.getElementById('primary-title');
const primaryTitleLabel = document.getElementById('primary-title-label');
const creatorHandleInput = document.getElementById('creator-handle');
const imageUrlInput = document.getElementById('image-url');
const cardDescTextarea = document.getElementById('card-description');

// Rows
const summaryFieldsRow = document.getElementById('summary-fields-row');
const appFieldsRow = document.getElementById('app-fields-row');
const appCountryRow = document.getElementById('app-country-row');
const playerFieldsRow = document.getElementById('player-fields-row');

// App Inputs
const appIphoneIdInput = document.getElementById('app-iphone-id');
const appIpadIdInput = document.getElementById('app-ipad-id');
const appGoogleplayIdInput = document.getElementById('app-googleplay-id');
const appCountryInput = document.getElementById('app-country');

// Player Inputs
const playerUrlInput = document.getElementById('player-url');
const playerWidthInput = document.getElementById('player-width');
const playerHeightInput = document.getElementById('player-height');

// Action Buttons
const btnReset = document.getElementById('btn-reset');
const btnCopy = document.getElementById('btn-copy');
const btnProcessCard = document.getElementById('btn-process-card');

// Search Modal Elements
const btnSearchTrigger = document.getElementById('btn-search-trigger');
const searchModal = document.getElementById('search-modal');
const btnCloseSearch = document.getElementById('btn-close-search');
const modalSearchInput = document.getElementById('modal-search-input');

// Output Containers
const codeOutputEl = document.getElementById('code-output');
const toastContainer = document.getElementById('toast-container');

// Toast Notification
function showToast(message) {
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.innerText = message;
  toastContainer.appendChild(toast);
  setTimeout(() => {
    toast.remove();
  }, 2500);
}

// Update UI Layout based on Card Type
function updateFormFieldsVisibility() {
  const type = currentCard.cardType;

  // Primary Title Label
  if (type === 'app') {
    primaryTitleLabel.innerText = 'App Name';
    primaryTitleInput.placeholder = 'e.g. My Awesome App';
  } else {
    primaryTitleLabel.innerText = 'Title';
    primaryTitleInput.placeholder = 'Card Title';
  }

  // Row toggles
  if (type === 'app') {
    summaryFieldsRow.classList.add('hidden');
    appFieldsRow.classList.remove('hidden');
    appCountryRow.classList.remove('hidden');
    playerFieldsRow.classList.add('hidden');
  } else if (type === 'player') {
    summaryFieldsRow.classList.remove('hidden');
    appFieldsRow.classList.add('hidden');
    appCountryRow.classList.add('hidden');
    playerFieldsRow.classList.remove('hidden');
  } else {
    summaryFieldsRow.classList.remove('hidden');
    appFieldsRow.classList.add('hidden');
    appCountryRow.classList.add('hidden');
    playerFieldsRow.classList.add('hidden');
  }
}

// Read Form Inputs to State
function syncFormToState() {
  currentCard.cardType = cardTypeSelect.value;
  currentCard.site = siteHandleInput.value;

  if (currentCard.cardType === 'app') {
    currentCard.appName = primaryTitleInput.value;
    currentCard.title = primaryTitleInput.value;
  } else {
    currentCard.title = primaryTitleInput.value;
  }

  currentCard.creator = creatorHandleInput.value;
  currentCard.image = imageUrlInput.value;
  currentCard.description = cardDescTextarea.value;

  currentCard.appIphoneId = appIphoneIdInput.value;
  currentCard.appIpadId = appIpadIdInput.value;
  currentCard.appGoogleplayId = appGoogleplayIdInput.value;
  currentCard.appCountry = appCountryInput.value;

  currentCard.playerUrl = playerUrlInput.value;
  currentCard.playerWidth = playerWidthInput.value;
  currentCard.playerHeight = playerHeightInput.value;

  renderAll();
}

// Sync State to Form Inputs
function syncStateToForm() {
  cardTypeSelect.value = currentCard.cardType || 'summary_large_image';
  siteHandleInput.value = currentCard.site || '@';

  if (currentCard.cardType === 'app') {
    primaryTitleInput.value = currentCard.appName || currentCard.title || '';
  } else {
    primaryTitleInput.value = currentCard.title || '';
  }

  creatorHandleInput.value = currentCard.creator || '';
  imageUrlInput.value = currentCard.image || '';
  cardDescTextarea.value = currentCard.description || '';

  appIphoneIdInput.value = currentCard.appIphoneId || '';
  appIpadIdInput.value = currentCard.appIpadId || '';
  appGoogleplayIdInput.value = currentCard.appGoogleplayId || '';
  appCountryInput.value = currentCard.appCountry || '';

  playerUrlInput.value = currentCard.playerUrl || '';
  playerWidthInput.value = currentCard.playerWidth || '';
  playerHeightInput.value = currentCard.playerHeight || '';

  updateFormFieldsVisibility();
  renderAll();
}

// Generate Meta Tags HTML
function generateMetaTagsCode(cardObj = currentCard) {
  const type = cardObj.cardType || 'summary_large_image';
  const site = cardObj.site || '@';
  const title = cardObj.title || cardObj.appName || '';
  const desc = cardObj.description || '';
  const creator = cardObj.creator || '';
  const image = cardObj.image || '';

  const tags = [];
  tags.push(`<meta name="twitter:card" content="${type}">`);
  tags.push(`<meta name="twitter:site" content="${site.startsWith('@') ? site : '@' + site}">`);

  if (type !== 'app' && title) {
    tags.push(`<meta name="twitter:title" content="${title.replace(/"/g, '&quot;')}">`);
  }

  if (desc) {
    tags.push(`<meta name="twitter:description" content="${desc.replace(/"/g, '&quot;')}">`);
  }

  if (type === 'app') {
    if (cardObj.appName || title) tags.push(`<meta name="twitter:app:name:iphone" content="${cardObj.appName || title}">`);
    if (cardObj.appIphoneId) tags.push(`<meta name="twitter:app:id:iphone" content="${cardObj.appIphoneId}">`);
    if (cardObj.appName || title) tags.push(`<meta name="twitter:app:name:ipad" content="${cardObj.appName || title}">`);
    if (cardObj.appIpadId) tags.push(`<meta name="twitter:app:id:ipad" content="${cardObj.appIpadId}">`);
    if (cardObj.appName || title) tags.push(`<meta name="twitter:app:name:googleplay" content="${cardObj.appName || title}">`);
    if (cardObj.appGoogleplayId) tags.push(`<meta name="twitter:app:id:googleplay" content="${cardObj.appGoogleplayId}">`);
    if (cardObj.appCountry) tags.push(`<meta name="twitter:app:country" content="${cardObj.appCountry}">`);
  } else if (type === 'player') {
    if (cardObj.playerUrl) tags.push(`<meta name="twitter:player" content="${cardObj.playerUrl}">`);
    if (cardObj.playerWidth) tags.push(`<meta name="twitter:player:width" content="${cardObj.playerWidth}">`);
    if (cardObj.playerHeight) tags.push(`<meta name="twitter:player:height" content="${cardObj.playerHeight}">`);
    if (image) tags.push(`<meta name="twitter:image" content="${image}">`);
  } else {
    if (creator) tags.push(`<meta name="twitter:creator" content="${creator.startsWith('@') ? creator : '@' + creator}">`);
    if (image) tags.push(`<meta name="twitter:image" content="${image}">`);
  }

  return tags.join('\n');
}

// Render Code Output Box
function renderCodeOutput() {
  if (codeOutputEl) {
    codeOutputEl.innerText = generateMetaTagsCode();
  }
}

// Full Render
function renderAll() {
  updateFormFieldsVisibility();
  renderCodeOutput();
}

// Search Modal Handlers
function toggleSearchModal(show) {
  if (!searchModal) return;
  if (show) {
    searchModal.classList.remove('hidden');
    if (modalSearchInput) modalSearchInput.focus();
  } else {
    searchModal.classList.add('hidden');
  }
}

// Event Listeners Initialization
function initEventListeners() {
  // Input fields realtime listeners
  const formInputs = [
    cardTypeSelect, siteHandleInput, primaryTitleInput,
    creatorHandleInput, imageUrlInput, cardDescTextarea,
    appIphoneIdInput, appIpadIdInput, appGoogleplayIdInput, appCountryInput,
    playerUrlInput, playerWidthInput, playerHeightInput
  ];

  formInputs.forEach(input => {
    if (input) {
      input.addEventListener('input', syncFormToState);
      input.addEventListener('change', syncFormToState);
    }
  });

  if (cardTypeSelect) {
    cardTypeSelect.addEventListener('change', () => {
      updateFormFieldsVisibility();
      syncFormToState();
    });
  }

  // Reset Button
  if (btnReset) {
    btnReset.addEventListener('click', () => {
      currentCard = { ...DEFAULT_CARD };
      syncStateToForm();
      showToast('Form reset.');
    });
  }

  // Process Button
  if (btnProcessCard) {
    btnProcessCard.addEventListener('click', () => {
      renderAll();
      showToast('Meta tags generated!');
      const codeSection = document.querySelector('.code-result-card');
      if (codeSection) codeSection.scrollIntoView({ behavior: 'smooth' });
    });
  }

  // Copy Code Button
  if (btnCopy) {
    btnCopy.addEventListener('click', () => {
      const codeText = codeOutputEl.innerText;
      navigator.clipboard.writeText(codeText).then(() => {
        document.getElementById('copy-text').innerText = 'Copied!';
        showToast('Meta tags copied to clipboard!');
        setTimeout(() => {
          document.getElementById('copy-text').innerText = 'Copy Output';
        }, 2000);
      });
    });
  }

  // Search Modal Trigger & Listeners
  if (btnSearchTrigger) btnSearchTrigger.addEventListener('click', () => toggleSearchModal(true));
  if (btnCloseSearch) btnCloseSearch.addEventListener('click', () => toggleSearchModal(false));
  if (searchModal) {
    searchModal.addEventListener('click', (e) => {
      if (e.target === searchModal) toggleSearchModal(false);
    });
  }

  // Global Ctrl+K Shortcut
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      toggleSearchModal(true);
    }
    if (e.key === 'Escape') {
      toggleSearchModal(false);
    }
  });
}

// Initial Boot
document.addEventListener('DOMContentLoaded', () => {
  initEventListeners();
  syncStateToForm();
});
