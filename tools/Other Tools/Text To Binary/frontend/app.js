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
  const textInput = document.getElementById('textInput');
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

  // COPY BINARY BUTTON EVENT LISTENER
  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      const val = outputArea.value;
      if (!val) {
        showToast('No binary output code to copy!', 'error');
        return;
      }

      try {
        await navigator.clipboard.writeText(val);
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('Binary code copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy Binary</span>';
        }, 2000);
      } catch (err) {
        // Fallback for older browsers
        outputArea.select();
        document.execCommand('copy');
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('Binary code copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy Binary</span>';
        }, 2000);
      }
    });
  }

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      const val = textInput.value;
      if (!val || !val.trim()) {
        showToast('Please enter text to convert into binary.', 'error');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      try {
        const response = await fetch('/api/convert', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            direction: 'text-to-binary',
            inputData: val,
            delimiter: 'space',
            bits: 8
          })
        });

        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success) {
          outputArea.value = data.output;
          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          showToast('Text converted to binary successfully!', 'success');
        } else {
          showToast(data.error || 'Conversion failed.', 'error');
        }
      } catch (err) {
        showToast('Error during conversion: ' + err.message, 'error');
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
