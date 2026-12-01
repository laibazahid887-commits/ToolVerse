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
  const svgContainer = document.getElementById('svgContainer');
  const viewCodeBtn = document.getElementById('viewCodeBtn');
  const downloadBtn = document.getElementById('downloadBtn');
  const samplePill = document.getElementById('samplePill');

  let currentFile = null;
  let currentSvgContent = '';

  // CLICK DROPZONE TO OPEN FILE PICKER
  dropzone.addEventListener('click', (e) => {
    if (e.target.id !== 'fileInput' && !e.target.closest('#samplePill')) {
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

  if (samplePill) {
    samplePill.addEventListener('click', (e) => {
      e.stopPropagation();
      fetch('https://raw.githubusercontent.com/mdn/content/main/files/js/learn/javascript/building-blocks/gallery/images/pic1.jpg')
        .then(res => res.blob())
        .then(blob => {
          const sampleFile = new File([blob], "sample.jpg", { type: "image/jpeg" });
          handleFileSelect(sampleFile);
        })
        .catch(() => alert('Could not load sample image. Please select a file from your computer.'));
    });
  }

  function handleFileSelect(file) {
    if (!file.name.match(/\.(jpg|jpeg)$/i) && !file.type.includes('jpeg')) {
      alert('Please upload a valid JPG photo file.');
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
        <input type="file" id="fileInput" accept=".jpg,.jpeg,image/jpeg" hidden />
        <div class="drop-preview-container">
          <img src="${e.target.result}" class="drop-preview-img" alt="Uploaded JPG Preview" />
          <div class="drop-preview-name">Selected: ${file.name}</div>
          <div class="drop-preview-size">${(file.size / (1024 * 1024)).toFixed(2)} MB</div>
          <span class="drop-preview-change">Click or Drop to change file</span>
        </div>
      `;
      // Re-attach input change listener
      document.getElementById('fileInput').addEventListener('change', (evt) => {
        if (evt.target.files && evt.target.files[0]) handleFileSelect(evt.target.files[0]);
      });
    };
    reader.readAsDataURL(file);
  }

  processBtn.addEventListener('click', async () => {
    if (!currentFile) {
      alert('Please select a JPG photo first.');
      return;
    }

    spinner.classList.remove('hidden');
    processBtn.disabled = true;

    const formData = new FormData();
    formData.append('file', currentFile);
    formData.append('mode', 'bw');
    formData.append('quality', 'medium');
    formData.append('threshold', '0');
    formData.append('colorCount', '8');

    try {
      const response = await fetch('/api/convert', { method: 'POST', body: formData });
      if (!response.ok) throw new Error(`Status ${response.status}`);

      currentSvgContent = await response.text();
      svgContainer.innerHTML = currentSvgContent;
      resultCard.classList.remove('hidden');
    } catch (err) {
      alert('Conversion failed. Please try another image.');
    } finally {
      spinner.classList.add('hidden');
      processBtn.disabled = false;
    }
  });

  downloadBtn.addEventListener('click', () => {
    if (!currentSvgContent) return;
    const blob = new Blob([currentSvgContent], { type: 'image/svg+xml' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${currentFile ? currentFile.name.replace(/\.[^/.]+$/, '') : 'vector'}.svg`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  });

  viewCodeBtn.addEventListener('click', () => {
    if (!currentSvgContent) return;
    const win = window.open("", "_blank");
    win.document.write(`<pre style="font-family: monospace; padding: 1rem; background: #1E1B4B; color: #818CF8;">${currentSvgContent.replace(/</g, "&lt;").replace(/>/g, "&gt;")}</pre>`);
  });
});
