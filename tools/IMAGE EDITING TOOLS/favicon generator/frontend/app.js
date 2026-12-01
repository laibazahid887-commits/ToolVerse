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
  const dropzone = document.getElementById('dropzone');
  const fileInput = document.getElementById('fileInput');
  const processBtn = document.getElementById('processBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');
  const downloadZipBtn = document.getElementById('downloadZipBtn');
  const samplePill = document.getElementById('samplePill');
  const origSizeText = document.getElementById('origSizeText');
  const zipSizeText = document.getElementById('zipSizeText');
  const totalIconsText = document.getElementById('totalIconsText');
  const itemsGrid = document.getElementById('itemsGrid');
  const copyCodeBtn = document.getElementById('copyCodeBtn');
  const codeSnippet = document.getElementById('codeSnippet');

  let currentFile = null;

  function formatSize(bytes) {
    if (!bytes) return '0 KB';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }

  // CLICK DROPZONE TO OPEN FILE PICKER
  if (dropzone) {
    dropzone.addEventListener('click', (e) => {
      if (e.target.id !== 'fileInput' && !e.target.closest('#samplePill')) {
        fileInput.click();
      }
    });

    dropzone.addEventListener('dragover', (e) => { e.preventDefault(); dropzone.classList.add('dragover'); });
    dropzone.addEventListener('dragleave', () => { dropzone.classList.remove('dragover'); });

    dropzone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropzone.classList.remove('dragover');
      if (e.dataTransfer.files && e.dataTransfer.files[0]) handleFileSelect(e.dataTransfer.files[0]);
    });
  }

  if (fileInput) {
    fileInput.addEventListener('change', (e) => {
      if (e.target.files && e.target.files[0]) handleFileSelect(e.target.files[0]);
    });
  }

  if (samplePill) {
    samplePill.addEventListener('click', (e) => {
      e.stopPropagation();
      createSampleLogoFile();
    });
  }



  function handleFileSelect(file) {
    if (!file.type.startsWith('image/')) {
      alert('Please upload a valid image file (PNG, JPG, WEBP).');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      alert('File size exceeds the 5MB limit. Please select an image under 5MB.');
      return;
    }
    currentFile = file;
    const previewUrl = URL.createObjectURL(file);

    dropzone.innerHTML = `
      <input type="file" id="fileInput" accept="image/*" hidden />
      <div class="drop-preview-container">
        <div class="drop-preview-thumb-box"><img src="${previewUrl}" alt="Selected Preview" class="drop-preview-img" /></div>
        <div class="drop-preview-name">Selected: ${file.name}</div>
        <div class="drop-preview-size">${formatSize(file.size)}</div>
        <span class="drop-preview-change">Click or Drop to change file</span>
      </div>
    `;

    document.getElementById('fileInput').addEventListener('change', (evt) => {
      if (evt.target.files && evt.target.files[0]) handleFileSelect(evt.target.files[0]);
    });
  }

  function createSampleLogoFile() {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 512;
    const ctx = canvas.getContext('2d');
    
    // Draw round logo circle
    ctx.fillStyle = '#6366F1';
    ctx.beginPath();
    ctx.arc(256, 256, 240, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 220px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('V', 256, 270);

    canvas.toBlob((blob) => {
      const sampleFile = new File([blob], 'sample_logo.png', { type: 'image/png' });
      handleFileSelect(sampleFile);
    }, 'image/png', 0.95);
  }

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      if (!currentFile) {
        alert('Please select a logo or image first.');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      const formData = new FormData();
      formData.append('file', currentFile);

      try {
        const response = await fetch('/api/convert', { method: 'POST', body: formData });
        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success && data.zipBase64) {
          downloadZipBtn.href = data.zipBase64;
          downloadZipBtn.download = 'favicon-package.zip';

          origSizeText.textContent = formatSize(data.origSize || currentFile.size);
          zipSizeText.textContent = formatSize(data.zipSize);
          totalIconsText.textContent = `${data.totalIcons || 7} Icon Sizes`;

          // Render individual item cards grid
          itemsGrid.innerHTML = '';
          if (data.items && Array.isArray(data.items)) {
            data.items.forEach(item => {
              const card = document.createElement('div');
              card.className = 'item-card';
              card.innerHTML = `
                <div class="item-preview">
                  <img src="${item.base64}" alt="${item.name}" />
                </div>
                <div class="item-title">${item.label}</div>
                <div class="item-subtitle">${item.name} (${item.dimensions})</div>
                <a class="item-btn" href="${item.base64}" download="${item.name}">Download ${item.name}</a>
              `;
              itemsGrid.appendChild(card);
            });
          }

          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        } else {
          alert(data.error || 'Favicon package generation failed.');
        }
      } catch (err) {
        alert('Error during favicon generation: ' + err.message);
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
