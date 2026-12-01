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
  const binaryInput = document.getElementById('binaryInput');
  const processBtn = document.getElementById('processBtn');
  const copyBtn = document.getElementById('copyBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');
  const outputArea = document.getElementById('outputArea');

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

  // COPY TEXT BUTTON EVENT LISTENER
  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      const val = outputArea.value;
      if (!val) {
        showToast('No decoded text output to copy!', 'error');
        return;
      }

      try {
        await navigator.clipboard.writeText(val);
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('Decoded text copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy Text</span>';
        }, 2000);
      } catch (err) {
        outputArea.select();
        document.execCommand('copy');
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('Decoded text copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy Text</span>';
        }, 2000);
      }
    });
  }

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      const val = binaryInput.value;
      if (!val || !val.trim()) {
        showToast('Please enter binary code (0s and 1s) to decode.', 'error');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      try {
        const response = await fetch('/api/convert', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ inputData: val })
        });

        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success) {
          outputArea.value = data.output;
          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          showToast('Binary decoded to text successfully!', 'success');
        } else {
          showToast(data.error || 'Decoding failed.', 'error');
        }
      } catch (err) {
        showToast('Error during decoding: ' + err.message, 'error');
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
