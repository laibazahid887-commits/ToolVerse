// In-page Popup Modal Notification (Replaces native browser alert "localhost says")
function showModalAlert(message, title = 'Notification', type = 'error') {
  let modal = document.getElementById('custom-popup-modal');
  if (!modal) {
    modal = document.createElement('div');
    modal.id = 'custom-popup-modal';
    modal.innerHTML = `
      <div class="custom-modal-overlay">
        <div class="custom-modal-box">
          <div class="custom-modal-icon">
            <span id="custom-modal-emoji">⚠️</span>
          </div>
          <div class="custom-modal-content">
            <h3 id="custom-modal-title" class="custom-modal-heading">Notification</h3>
            <p id="custom-modal-text" class="custom-modal-msg"></p>
          </div>
          <div class="custom-modal-actions">
            <button id="custom-modal-close-btn" class="custom-modal-btn">Got It</button>
          </div>
        </div>
      </div>
    `;
    document.body.appendChild(modal);
    document.getElementById('custom-modal-close-btn').addEventListener('click', () => {
      modal.classList.remove('active');
    });
    modal.querySelector('.custom-modal-overlay').addEventListener('click', (e) => {
      if (e.target.classList.contains('custom-modal-overlay')) {
        modal.classList.remove('active');
      }
    });
  }

  document.getElementById('custom-modal-title').textContent = title;
  document.getElementById('custom-modal-text').textContent = message;
  document.getElementById('custom-modal-emoji').textContent = type === 'success' ? '✅' : (type === 'warning' ? '⚠️' : '❌');
  modal.classList.add('active');
}

// Override native window.alert so all error messages appear in modern custom popup
window.alert = function(msg) {
  showModalAlert(msg, 'Action Alert', 'error');
};
document.addEventListener('DOMContentLoaded', () => {
  const tabBasic = document.getElementById('tabBasic');
  const tabAdvanced = document.getElementById('tabAdvanced');
  const tabCustom = document.getElementById('tabCustom');

  const autoInputsPanel = document.getElementById('autoInputsPanel');
  const customInputsPanel = document.getElementById('customInputsPanel');

  const brandInput = document.getElementById('brandInput');
  const countInput = document.getElementById('countInput');

  const customBrandInput = document.getElementById('customBrandInput');
  const customCardTypeInput = document.getElementById('customCardTypeInput');
  const customBankInput = document.getElementById('customBankInput');
  const customCardNumInput = document.getElementById('customCardNumInput');
  const customNameInput = document.getElementById('customNameInput');
  const customExpMonth = document.getElementById('customExpMonth');
  const customExpYear = document.getElementById('customExpYear');
  const customCvvInput = document.getElementById('customCvvInput');
  const customPinInput = document.getElementById('customPinInput');
  const customCurrencyInput = document.getElementById('customCurrencyInput');
  const customBalanceInput = document.getElementById('customBalanceInput');
  const customAddressInput = document.getElementById('customAddressInput');

  const processBtn = document.getElementById('processBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');

  const modeBadge = document.getElementById('modeBadge');
  const visualCreditCard = document.getElementById('visualCreditCard');
  const visualBrandText = document.getElementById('visualBrandText');
  const visualNumberText = document.getElementById('visualNumberText');
  const visualHolderText = document.getElementById('visualHolderText');
  const visualExpText = document.getElementById('visualExpText');
  const visualCvvText = document.getElementById('visualCvvText');

  const rawNumberText = document.getElementById('rawNumberText');
  const expText = document.getElementById('expText');
  const cvvText = document.getElementById('cvvText');
  const luhnStatusText = document.getElementById('luhnStatusText');

  const advancedDetailsPanel = document.getElementById('advancedDetailsPanel');
  const bankText = document.getElementById('bankText');
  const cardTypeText = document.getElementById('cardTypeText');
  const pinText = document.getElementById('pinText');
  const otpText = document.getElementById('otpText');
  const addressText = document.getElementById('addressText');
  const balanceText = document.getElementById('balanceText');
  const limitText = document.getElementById('limitText');

  const batchContainer = document.getElementById('batchContainer');
  const batchCardsGrid = document.getElementById('batchCardsGrid');

  let activeMode = 'basic';

  function setMode(mode) {
    activeMode = mode;
    [tabBasic, tabAdvanced, tabCustom].forEach(tab => {
      if (tab) tab.classList.remove('active');
    });

    if (mode === 'basic') {
      tabBasic.classList.add('active');
      autoInputsPanel.classList.remove('hidden');
      customInputsPanel.classList.add('hidden');
      showToast('Switched to Basic Card Mode', 'success');
    } else if (mode === 'advanced') {
      tabAdvanced.classList.add('active');
      autoInputsPanel.classList.remove('hidden');
      customInputsPanel.classList.add('hidden');
      showToast('Switched to Advanced Card Mode', 'success');
    } else if (mode === 'custom') {
      tabCustom.classList.add('active');
      autoInputsPanel.classList.add('hidden');
      customInputsPanel.classList.remove('hidden');
      showToast('Switched to Custom Mode - Select custom options below', 'success');
    }
  }

  if (tabBasic) tabBasic.addEventListener('click', () => setMode('basic'));
  if (tabAdvanced) tabAdvanced.addEventListener('click', () => setMode('advanced'));
  if (tabCustom) tabCustom.addEventListener('click', () => setMode('custom'));

  function showToast(message, type = 'error') {
    let toast = document.getElementById('customToast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'customToast';
      toast.className = 'custom-toast';
      document.body.appendChild(toast);
    }
    const icon = type === 'error' ? '⚠️' : '✅';
    toast.innerHTML = `<span>${icon}</span> <span>${message}</span>`;
    toast.className = `custom-toast show ${type}`;

    clearTimeout(toast.timeoutId);
    toast.timeoutId = setTimeout(() => {
      toast.classList.remove('show');
    }, 4000);
  }

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      const modeVal = activeMode;
      const brandVal = brandInput.value || 'visa';
      const countVal = countInput.value || 1;

      let payload = { mode: modeVal, brand: brandVal, count: countVal };

      if (modeVal === 'custom') {
        payload.customData = {
          brand: customBrandInput.value,
          cardType: customCardTypeInput.value,
          bankName: customBankInput.value,
          cardNumber: customCardNumInput.value,
          cardholder: customNameInput.value,
          expMonth: customExpMonth.value,
          expYear: customExpYear.value,
          cvv: customCvvInput.value,
          pin: customPinInput.value,
          currency: customCurrencyInput.value,
          balance: customBalanceInput.value,
          billingAddress: customAddressInput.value
        };
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      try {
        const response = await fetch('/api/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });

        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success) {
          visualBrandText.textContent = (data.brand || 'VISA').replace('💳', '').trim().toUpperCase();
          visualNumberText.textContent = data.formattedNumber;
          visualHolderText.textContent = data.cardholder;
          visualExpText.textContent = data.expDate;
          visualCvvText.textContent = data.cvv;

          rawNumberText.textContent = data.cardNumber;
          expText.textContent = data.expDate;
          cvvText.textContent = data.cvv;

          if (data.isLuhnValid) {
            luhnStatusText.textContent = 'Valid ✓';
            luhnStatusText.style.color = '#10B981';
          } else {
            luhnStatusText.textContent = 'Invalid ✗';
            luhnStatusText.style.color = '#EF4444';
          }

          if (data.mode === 'advanced') {
            modeBadge.textContent = '⚡ ADVANCED MODE';
            modeBadge.style.background = '#F3E8FF';
            modeBadge.style.color = '#6B21A8';
            modeBadge.style.borderColor = '#E9D5FF';
            visualCreditCard.style.background = 'linear-gradient(135deg, #0F172A 0%, #1E1B4B 50%, #4338CA 100%)';

            bankText.textContent = data.bankName || '-';
            cardTypeText.textContent = data.cardType || '-';
            pinText.textContent = data.pin || '-';
            otpText.textContent = data.otp || '-';
            addressText.textContent = data.billingAddress || '-';
            balanceText.textContent = data.balance || '-';
            limitText.textContent = data.creditLimit || '-';
            advancedDetailsPanel.classList.remove('hidden');
          } else if (data.mode === 'custom') {
            modeBadge.textContent = '🛠️ CUSTOM MODE';
            modeBadge.style.background = '#FEF3C7';
            modeBadge.style.color = '#92400E';
            modeBadge.style.borderColor = '#FDE68A';
            visualCreditCard.style.background = 'linear-gradient(135deg, #065F46 0%, #047857 50%, #10B981 100%)';

            bankText.textContent = data.bankName || '-';
            cardTypeText.textContent = data.cardType || 'Custom Card';
            pinText.textContent = data.pin || '-';
            otpText.textContent = data.otp || '-';
            addressText.textContent = data.billingAddress || '-';
            balanceText.textContent = data.balance || '-';
            limitText.textContent = data.creditLimit || '-';
            advancedDetailsPanel.classList.remove('hidden');
          } else {
            modeBadge.textContent = '🔹 BASIC MODE';
            modeBadge.style.background = '#EEF2FF';
            modeBadge.style.color = '#4F46E5';
            modeBadge.style.borderColor = '#C7D2FE';
            visualCreditCard.style.background = 'linear-gradient(135deg, #1E1B4B 0%, #4338CA 50%, #6366F1 100%)';
            advancedDetailsPanel.classList.add('hidden');
          }

          // Render additional test cards if count > 1
          if (data.cards && data.cards.length > 1) {
            batchCardsGrid.innerHTML = '';
            data.cards.slice(1).forEach((item, index) => {
              const cardBox = document.createElement('div');
              cardBox.className = 'stat-box';
              cardBox.style.padding = '1rem';
              let extraDetails = '';
              if (item.mode === 'advanced') {
                extraDetails = `<div style="font-size: 0.78rem; color: #4338CA; margin-top: 0.25rem;">Bank: ${item.bankName} | PIN: ${item.pin} | Balance: ${item.balance}</div>`;
              }
              cardBox.innerHTML = `
                <span class="stat-label">Test Card #${index + 2} (${item.brand.replace('💳', '').trim()})</span>
                <span class="stat-val" style="font-size: 1.05rem; font-family: monospace;">${item.formattedNumber}</span>
                <div style="font-size: 0.78rem; color: #64748B; margin-top: 0.35rem;">
                  Exp: ${item.expDate} | CVV: ${item.cvv} | Name: ${item.cardholder}
                </div>
                ${extraDetails}
              `;
              batchCardsGrid.appendChild(cardBox);
            });
            batchContainer.classList.remove('hidden');
          } else {
            batchContainer.classList.add('hidden');
          }

          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          showToast(`${data.mode.toUpperCase()} test credit card generated!`, 'success');
        } else {
          showToast(data.error || 'Card generation failed.', 'error');
        }
      } catch (err) {
        showToast('Error during generation: ' + err.message, 'error');
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
