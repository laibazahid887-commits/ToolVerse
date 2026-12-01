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
  const siteTitle = document.getElementById('siteTitle');
  const siteUrl = document.getElementById('siteUrl');
  const metaDesc = document.getElementById('metaDesc');
  const metaKeywords = document.getElementById('metaKeywords');
  const ogImage = document.getElementById('ogImage');

  const titleCounter = document.getElementById('titleCounter');
  const descCounter = document.getElementById('descCounter');

  const previewTitle = document.getElementById('previewTitle');
  const previewUrl = document.getElementById('previewUrl');
  const previewDesc = document.getElementById('previewDesc');

  const processBtn = document.getElementById('processBtn');
  const copyBtn = document.getElementById('copyBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');
  const outputArea = document.getElementById('outputArea');

  function updateLivePreview() {
    const t = siteTitle.value.trim() || 'ToolVerse - Free Online Developer & SEO Tools';
    const u = siteUrl.value.trim() || 'https://mywebsite.com';
    const d = metaDesc.value.trim() || 'High performance online file converters and developer tools for instant productivity.';

    previewTitle.textContent = t;
    previewUrl.textContent = u;
    previewDesc.textContent = d;

    titleCounter.textContent = `${siteTitle.value.length} / 60`;
    descCounter.textContent = `${metaDesc.value.length} / 160`;

    if (siteTitle.value.length > 60) {
      titleCounter.style.color = '#EF4444';
    } else {
      titleCounter.style.color = '#6366F1';
    }

    if (metaDesc.value.length > 160) {
      descCounter.style.color = '#EF4444';
    } else {
      descCounter.style.color = '#6366F1';
    }
  }

  siteTitle.addEventListener('input', updateLivePreview);
  siteUrl.addEventListener('input', updateLivePreview);
  metaDesc.addEventListener('input', updateLivePreview);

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

  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      const val = outputArea.value;
      if (!val) {
        showToast('No generated meta tags to copy!', 'error');
        return;
      }

      try {
        await navigator.clipboard.writeText(val);
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('Meta tags HTML code copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy Meta Tags</span>';
        }, 2000);
      } catch (err) {
        outputArea.select();
        document.execCommand('copy');
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('Meta tags HTML code copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy Meta Tags</span>';
        }, 2000);
      }
    });
  }

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      const titleVal = siteTitle.value;
      if (!titleVal || !titleVal.trim()) {
        showToast('Please enter a Site Title to generate meta tags.', 'error');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      try {
        const response = await fetch('/api/convert', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            siteTitle: titleVal,
            siteUrl: siteUrl.value,
            metaDesc: metaDesc.value,
            metaKeywords: metaKeywords.value,
            ogImage: ogImage.value
          })
        });

        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success) {
          outputArea.value = data.generatedTags;
          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          showToast('Meta tags HTML code generated successfully!', 'success');
        } else {
          showToast(data.error || 'Generation failed.', 'error');
        }
      } catch (err) {
        showToast('Error during meta tag generation: ' + err.message, 'error');
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
