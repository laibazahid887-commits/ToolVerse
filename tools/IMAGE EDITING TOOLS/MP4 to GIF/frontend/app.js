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
  const gifSizeText = document.getElementById('gifSizeText');
  const dimsText = document.getElementById('dimsText');
  const gifPreview = document.getElementById('gifPreview');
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
    if (!file.name.toLowerCase().endsWith('.mp4')) {
      alert('Please upload an MP4 video file.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      alert('File size exceeds the 5MB limit. Please select a video under 5MB.');
      return;
    }
    currentFile = file;

    const videoUrl = URL.createObjectURL(file);
    dropzone.innerHTML = `
      <input type="file" id="fileInput" accept="video/mp4" hidden />
      <div class="drop-preview-container">
        <video src="${videoUrl}" class="drop-preview-video" controls muted></video>
        <div class="drop-preview-name">Selected: ${file.name}</div>
        <div class="drop-preview-size">${(file.size / (1024 * 1024)).toFixed(2)} MB</div>
        <span class="drop-preview-change">Click or Drop to change file</span>
      </div>
    `;
    document.getElementById('fileInput').addEventListener('change', (evt) => {
      if (evt.target.files && evt.target.files[0]) handleFileSelect(evt.target.files[0]);
    });
  }

  const samplePill = document.getElementById('samplePill');
  if (samplePill) {
    samplePill.addEventListener('click', (e) => {
      e.stopPropagation();
      createSampleVideo();
    });
  }

  function createSampleVideo() {
    const canvas = document.createElement('canvas');
    canvas.width = 320;
    canvas.height = 240;
    const ctx = canvas.getContext('2d');
    const stream = canvas.captureStream(15);
    const mediaRecorder = new MediaRecorder(stream, { mimeType: 'video/webm' });
    const chunks = [];

    mediaRecorder.ondataavailable = (e) => {
      if (e.data.size > 0) chunks.push(e.data);
    };

    mediaRecorder.onstop = () => {
      const blob = new Blob(chunks, { type: 'video/mp4' });
      const sampleFile = new File([blob], 'sample_animation.mp4', { type: 'video/mp4' });
      handleFileSelect(sampleFile);
    };

    mediaRecorder.start();
    let frame = 0;
    const interval = setInterval(() => {
      ctx.fillStyle = '#0f172a';
      ctx.fillRect(0, 0, 320, 240);
      
      const x = 160 + Math.sin(frame * 0.2) * 80;
      const y = 120 + Math.cos(frame * 0.2) * 40;
      
      ctx.fillStyle = '#6366f1';
      ctx.beginPath();
      ctx.arc(x, y, 25, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 16px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('Sample MP4 Video Clip', 160, 210);

      frame++;
      if (frame >= 25) {
        clearInterval(interval);
        mediaRecorder.stop();
      }
    }, 60);
  }

  processBtn.addEventListener('click', async () => {
    if (!currentFile) {
      alert('Please select an MP4 video file first.');
      return;
    }

    spinner.classList.remove('hidden');
    processBtn.disabled = true;

    const formData = new FormData();
    formData.append('file', currentFile);
    formData.append('fps', '12');
    formData.append('width', '480');

    try {
      const response = await fetch('/api/convert', { method: 'POST', body: formData });
      const data = await response.json();
      if (!response.ok || !data.success) throw new Error(data.error || 'Conversion failed');

      gifPreview.src = data.gifBase64;
      origSizeText.textContent = `${(data.originalMp4Size / (1024 * 1024)).toFixed(2)} MB`;
      gifSizeText.textContent = `${(data.gifSize / 1024).toFixed(1)} KB`;
      dimsText.textContent = `${data.dimensions.width}x${data.dimensions.height}`;

      downloadBtn.href = data.gifBase64;
      downloadBtn.download = `${currentFile.name.replace(/\.[^/.]+$/, '')}.gif`;
      outputCard.classList.remove('hidden');
      outputCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } catch (err) {
      alert(err.message || 'MP4 to GIF conversion failed');
    } finally {
      spinner.classList.add('hidden');
      processBtn.disabled = false;
    }
  });
});
