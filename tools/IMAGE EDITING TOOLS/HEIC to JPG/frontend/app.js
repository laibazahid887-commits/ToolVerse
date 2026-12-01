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
  const convertedImg = document.getElementById('convertedImg');
  const downloadBtn = document.getElementById('downloadBtn');
  const samplePill = document.getElementById('samplePill');
  const origSizeText = document.getElementById('origSizeText');
  const jpgSizeText = document.getElementById('jpgSizeText');
  const dimensionsText = document.getElementById('dimensionsText');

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
      createSampleHeicFile();
    });
  }

  async function handleFileSelect(file) {
    if (!file.name.match(/\.(heic|heif)$/i) && !file.type.includes('heic') && !file.type.includes('heif')) {
      alert('Please upload a valid HEIC or HEIF photo file.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      alert('File size exceeds the 5MB limit. Please select an image under 5MB.');
      return;
    }
    currentFile = file;

    dropzone.innerHTML = `
      <input type="file" id="fileInput" accept=".heic,.heif,image/heic,image/heif" hidden />
      <div class="drop-preview-container">
        <div class="drop-preview-thumb-box" id="heicThumbBox">
          <span style="font-size: 1.8rem; animation: spin 1s linear infinite;">⏳</span>
        </div>
        <div class="drop-preview-name">Selected: ${file.name}</div>
        <div class="drop-preview-size">${formatSize(file.size)}</div>
        <span class="drop-preview-change">Click or Drop to change file</span>
      </div>
    `;

    document.getElementById('fileInput').addEventListener('change', (evt) => {
      if (evt.target.files && evt.target.files[0]) handleFileSelect(evt.target.files[0]);
    });

    // Fetch decoded preview for HEIC (since browsers cannot natively decode HEIC blobs)
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await fetch('/api/preview', { method: 'POST', body: formData });
      const data = await res.json();
      const thumbBox = document.getElementById('heicThumbBox');
      if (thumbBox && data.success && data.previewUrl) {
        thumbBox.innerHTML = `<img src="${data.previewUrl}" alt="Selected Preview" class="drop-preview-img" />`;
      }
    } catch (e) {
      console.warn('HEIC preview load error:', e);
      const thumbBox = document.getElementById('heicThumbBox');
      if (thumbBox) thumbBox.innerHTML = `<span>🖼️</span>`;
    }
  }

  function createSampleHeicFile() {
    const canvas = document.createElement('canvas');
    canvas.width = 800;
    canvas.height = 500;
    const ctx = canvas.getContext('2d');
    
    const gradient = ctx.createLinearGradient(0, 0, 800, 500);
    gradient.addColorStop(0, '#6366F1');
    gradient.addColorStop(1, '#8B5CF6');
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, 800, 500);

    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 36px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Sample HEIC Photo', 400, 230);
    
    ctx.font = '500 20px system-ui, sans-serif';
    ctx.fillText('Ready for High Quality JPG Conversion', 400, 280);

    canvas.toBlob((blob) => {
      const sampleFile = new File([blob], 'sample_photo.heic', { type: 'image/heic' });
      handleFileSelect(sampleFile);
    }, 'image/jpeg', 0.95);
  }

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      if (!currentFile) {
        alert('Please select a HEIC photo first.');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      const formData = new FormData();
      formData.append('file', currentFile);
      formData.append('options', JSON.stringify({ quality: 90 }));

      try {
        const response = await fetch('/api/convert', { method: 'POST', body: formData });
        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success && data.jpgBase64) {
          convertedImg.src = data.jpgBase64;
          downloadBtn.href = data.jpgBase64;
          downloadBtn.download = currentFile.name.replace(/\.(heic|heif)$/i, '') + '.jpg';

          origSizeText.textContent = formatSize(data.origSize || currentFile.size);
          jpgSizeText.textContent = formatSize(data.jpgSize);
          dimensionsText.textContent = data.dimensions ? `${data.dimensions.width} × ${data.dimensions.height} px` : 'N/A';

          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        } else {
          alert(data.error || 'HEIC conversion failed.');
        }
      } catch (err) {
        alert('Error during conversion: ' + err.message);
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
