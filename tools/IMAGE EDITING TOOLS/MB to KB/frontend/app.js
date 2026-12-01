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
  const outputCard = document.getElementById('outputCard');
  const origSizeText = document.getElementById('origSizeText');
  const compSizeText = document.getElementById('compSizeText');
  const reductionText = document.getElementById('reductionText');
  const compressedPreview = document.getElementById('compressedPreview');
  const downloadBtn = document.getElementById('downloadBtn');

  let currentFile = null;

  dropzone.addEventListener('click', (e) => {
    if (e.target.id !== 'fileInput') {
      document.getElementById('fileInput').click();
    }
  });

  dropzone.addEventListener('dragover', (e) => { e.preventDefault(); dropzone.classList.add('dragover'); });
  dropzone.addEventListener('dragleave', () => { dropzone.classList.remove('dragover'); });

  dropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropzone.classList.remove('dragover');
    if (e.dataTransfer.files && e.dataTransfer.files[0]) handleFileSelect(e.dataTransfer.files[0]);
  });

  fileInput.addEventListener('change', (e) => {
    if (e.target.files && e.target.files[0]) handleFileSelect(e.target.files[0]);
  });

  function handleFileSelect(file) {
    if (!file.type.startsWith('image/')) {
      alert('Please upload a valid image file.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      alert('File size exceeds the 5MB limit. Please select an image under 5MB.');
      return;
    }
    currentFile = file;

    const reader = new FileReader();
    reader.onload = (e) => {
      dropzone.innerHTML = `
        <input type="file" id="fileInput" accept="image/*" hidden />
        <div class="drop-preview-container">
          <img src="${e.target.result}" class="drop-preview-img" alt="Uploaded Image Preview" />
          <div class="drop-preview-name">Selected: ${file.name}</div>
          <div class="drop-preview-size">${(file.size / (1024 * 1024)).toFixed(2)} MB</div>
          <span class="drop-preview-change">Click or Drop to change file</span>
        </div>
      `;
      document.getElementById('fileInput').addEventListener('change', (evt) => {
        if (evt.target.files && evt.target.files[0]) handleFileSelect(evt.target.files[0]);
      });
    };
    reader.readAsDataURL(file);
  }

  processBtn.addEventListener('click', async () => {
    if (!currentFile) {
      alert('Please select an image file first.');
      return;
    }

    spinner.classList.remove('hidden');
    processBtn.disabled = true;

    const formData = new FormData();
    formData.append('file', currentFile);
    formData.append('targetKb', '200');
    formData.append('format', 'jpg');

    try {
      const response = await fetch('/api/convert', { method: 'POST', body: formData });
      const data = await response.json();
      if (!response.ok || !data.success) throw new Error(data.error || 'Compression failed');

      compressedPreview.src = data.imageBase64;
      origSizeText.textContent = data.originalSizeMb;
      compSizeText.textContent = data.compressedSizeKb;
      reductionText.textContent = `-${data.reductionPercent}%`;

      downloadBtn.href = data.imageBase64;
      downloadBtn.download = `compressed_${currentFile.name.replace(/\.[^/.]+$/, '')}.${data.format || 'jpg'}`;
      outputCard.classList.remove('hidden');
    } catch (err) {
      alert(err.message || 'Compression failed');
    } finally {
      spinner.classList.add('hidden');
      processBtn.disabled = false;
    }
  });
});
