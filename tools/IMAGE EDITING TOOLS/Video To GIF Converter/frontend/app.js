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
  const gifSizeText = document.getElementById('gifSizeText');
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
      createSampleVideoFile();
    });
  }

  function createSampleVideoFile() {
    const canvas = document.createElement('canvas');
    canvas.width = 480;
    canvas.height = 320;
    const ctx = canvas.getContext('2d');

    const stream = canvas.captureStream(30);
    let mediaRecorder;
    try {
      mediaRecorder = new MediaRecorder(stream, { mimeType: 'video/webm' });
    } catch (err) {
      mediaRecorder = new MediaRecorder(stream);
    }
    
    const chunks = [];
    mediaRecorder.ondataavailable = (e) => {
      if (e.data && e.data.size > 0) chunks.push(e.data);
    };

    mediaRecorder.onstop = () => {
      const blob = new Blob(chunks, { type: 'video/webm' });
      const sampleFile = new File([blob], 'sample_animation.webm', { type: 'video/webm' });
      handleFileSelect(sampleFile);
    };

    mediaRecorder.start();

    let frame = 0;
    const interval = setInterval(() => {
      ctx.fillStyle = '#6366F1';
      ctx.fillRect(0, 0, 480, 320);

      ctx.fillStyle = '#8B5CF6';
      ctx.fillRect(20, 20, 440, 280);

      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.arc(240 + Math.sin(frame * 0.15) * 120, 160 + Math.cos(frame * 0.15) * 40, 35, 0, Math.PI * 2);
      ctx.fill();

      ctx.font = 'bold 26px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('ToolVerse Sample Video', 240, 70);

      frame++;
      if (frame >= 45) {
        clearInterval(interval);
        mediaRecorder.stop();
      }
    }, 33);
  }

  function showToast(message, type = 'info') {
    let toast = document.getElementById('customToast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'customToast';
      document.body.appendChild(toast);
    }
    toast.className = `toast-notification ${type}`;
    const icon = type === 'error' ? '⚠️' : type === 'success' ? '✅' : '✨';
    toast.innerHTML = `<span>${icon}</span> <span>${message}</span>`;
    toast.style.display = 'flex';

    setTimeout(() => {
      toast.style.display = 'none';
    }, 4000);
  }

  function handleFileSelect(file) {
    if (!file.type.startsWith('video/') && !file.name.match(/\.(mp4|webm|avi|mov)$/i)) {
      showToast('Please upload a valid video file (MP4, WebM, AVI, MOV).', 'error');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      showToast('Video file size exceeds the 5MB limit. Please select a clip under 5MB.', 'error');
      return;
    }
    currentFile = file;
    const previewUrl = URL.createObjectURL(file);

    dropzone.innerHTML = `
      <input type="file" id="fileInput" accept="video/mp4,video/webm,video/avi,video/*" hidden />
      <div class="drop-preview-container">
        <div class="drop-preview-thumb-box"><video src="${previewUrl}" class="drop-preview-img" autoplay muted loop playsinline style="width:100%; height:100%; object-fit:cover; border-radius:12px;"></video></div>
        <div class="drop-preview-name">Selected: ${file.name}</div>
        <div class="drop-preview-size">${formatSize(file.size)}</div>
        <span class="drop-preview-change">Click or Drop to change video file</span>
      </div>
    `;

    // Re-attach input listener to dynamic fileInput element
    document.getElementById('fileInput').addEventListener('change', (evt) => {
      if (evt.target.files && evt.target.files[0]) handleFileSelect(evt.target.files[0]);
    });
  }

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      if (!currentFile) {
        showToast('Please select a video file first.', 'info');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      const formData = new FormData();
      formData.append('file', currentFile);
      formData.append('fps', '12');
      formData.append('width', '480');

      try {
        const response = await fetch('/api/convert', { method: 'POST', body: formData });
        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success && data.gifBase64) {
          convertedImg.src = data.gifBase64;
          downloadBtn.href = data.gifBase64;
          downloadBtn.download = currentFile.name.replace(/\.[^/.]+$/, '') + '.gif';

          origSizeText.textContent = formatSize(data.originalMp4Size || currentFile.size);
          gifSizeText.textContent = formatSize(data.gifSize);
          dimensionsText.textContent = data.dimensions ? `${data.dimensions.width} × ${data.dimensions.height} px` : 'N/A';

          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          showToast('Video successfully converted to GIF!', 'success');
        } else {
          showToast(data.error || 'Video to GIF conversion failed.', 'error');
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
