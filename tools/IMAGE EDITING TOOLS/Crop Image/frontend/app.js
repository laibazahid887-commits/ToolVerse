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
  const cropWorkspace = document.getElementById('cropWorkspace');
  const cropTargetImg = document.getElementById('cropTargetImg');
  const cropStage = document.getElementById('cropStage');
  const cropBox = document.getElementById('cropBox');
  const cropBoxBadge = document.getElementById('cropBoxBadge');
  const changeImgBtn = document.getElementById('changeImgBtn');

  const processBtn = document.getElementById('processBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');
  const convertedImg = document.getElementById('convertedImg');
  const downloadBtn = document.getElementById('downloadBtn');
  const copyBase64Btn = document.getElementById('copyBase64Btn');
  const samplePill = document.getElementById('samplePill');
  const origDimsText = document.getElementById('origDimsText');
  const croppedDimsText = document.getElementById('croppedDimsText');
  const croppedSizeText = document.getElementById('croppedSizeText');
  const ratioBtns = document.querySelectorAll('.ratio-btn');

  let currentFile = null;
  let currentBase64 = '';
  let selectedRatio = 'free';

  // Crop Box State
  let isDragging = false;
  let isResizing = false;
  let activeHandle = null;
  let startX = 0, startY = 0;
  let startLeft = 0, startTop = 0, startWidth = 0, startHeight = 0;

  function formatSize(bytes) {
    if (!bytes) return '0 KB';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }

  // ASPECT RATIO SELECTION
  ratioBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      ratioBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      selectedRatio = btn.getAttribute('data-ratio') || 'free';
      applyRatioToCropBox();
    });
  });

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
      createSampleImageFile();
    });
  }

  if (changeImgBtn) {
    changeImgBtn.addEventListener('click', () => {
      fileInput.click();
    });
  }

  if (copyBase64Btn) {
    copyBase64Btn.addEventListener('click', () => {
      if (currentBase64) {
        navigator.clipboard.writeText(currentBase64);
        const originalText = copyBase64Btn.innerText;
        copyBase64Btn.innerText = '✅ Copied!';
        setTimeout(() => { copyBase64Btn.innerText = originalText; }, 2000);
      }
    });
  }

  function handleFileSelect(file) {
    if (!file.type.startsWith('image/')) {
      alert('Please upload a valid image file.');
      return;
    }
    currentFile = file;
    const reader = new FileReader();
    reader.onload = (e) => {
      loadImageToStage(e.target.result);
    };
    reader.readAsDataURL(file);
  }

  function createSampleImageFile() {
    const canvas = document.createElement('canvas');
    canvas.width = 1600;
    canvas.height = 1000;
    const ctx = canvas.getContext('2d');
    
    const gradient = ctx.createLinearGradient(0, 0, 1600, 1000);
    gradient.addColorStop(0, '#6366F1');
    gradient.addColorStop(1, '#8B5CF6');
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, 1600, 1000);

    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 54px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Sample Interactive Crop Canvas', 800, 480);
    
    ctx.font = '500 28px system-ui, sans-serif';
    ctx.fillText('Drag corners or box anywhere to custom crop!', 800, 550);

    canvas.toBlob((blob) => {
      const sampleFile = new File([blob], 'sample_crop_image.jpg', { type: 'image/jpeg' });
      currentFile = sampleFile;
      loadImageToStage(canvas.toDataURL('image/jpeg'));
    }, 'image/jpeg', 0.95);
  }

  function loadImageToStage(dataUrl) {
    cropTargetImg.src = dataUrl;
    dropzone.classList.add('hidden');
    cropWorkspace.classList.remove('hidden');

    cropTargetImg.onload = () => {
      initCropBox();
    };
  }

  function initCropBox() {
    const stageWidth = cropStage.clientWidth;
    const stageHeight = cropStage.clientHeight;

    const initialWidth = Math.round(stageWidth * 0.7);
    const initialHeight = Math.round(stageHeight * 0.7);
    const initialLeft = Math.round((stageWidth - initialWidth) / 2);
    const initialTop = Math.round((stageHeight - initialHeight) / 2);

    cropBox.style.left = `${initialLeft}px`;
    cropBox.style.top = `${initialTop}px`;
    cropBox.style.width = `${initialWidth}px`;
    cropBox.style.height = `${initialHeight}px`;

    applyRatioToCropBox();
    updateBoxBadge();
  }

  function applyRatioToCropBox() {
    if (!cropTargetImg.naturalWidth) return;
    const stageWidth = cropStage.clientWidth;
    const stageHeight = cropStage.clientHeight;
    let currW = cropBox.offsetWidth || Math.round(stageWidth * 0.7);
    let currH = cropBox.offsetHeight || Math.round(stageHeight * 0.7);

    let targetRatio = null;
    if (selectedRatio === '1:1') targetRatio = 1.0;
    else if (selectedRatio === '16:9') targetRatio = 16.0 / 9.0;
    else if (selectedRatio === '9:16') targetRatio = 9.0 / 16.0;
    else if (selectedRatio === '4:3') targetRatio = 4.0 / 3.0;
    else if (selectedRatio === '3:4') targetRatio = 3.0 / 4.0;

    if (targetRatio) {
      currH = Math.round(currW / targetRatio);
      if (currH > stageHeight) {
        currH = Math.round(stageHeight * 0.8);
        currW = Math.round(currH * targetRatio);
      }
      if (currW > stageWidth) {
        currW = Math.round(stageWidth * 0.8);
        currH = Math.round(currW / targetRatio);
      }
      cropBox.style.width = `${currW}px`;
      cropBox.style.height = `${currH}px`;
    }
    updateBoxBadge();
  }

  function updateBoxBadge() {
    if (!cropTargetImg.naturalWidth) return;
    const scaleX = cropTargetImg.naturalWidth / cropStage.clientWidth;
    const scaleY = cropTargetImg.naturalHeight / cropStage.clientHeight;

    const realW = Math.round(cropBox.offsetWidth * scaleX);
    const realH = Math.round(cropBox.offsetHeight * scaleY);
    cropBoxBadge.textContent = `${realW} × ${realH} px`;
  }

  // MOUSE & TOUCH INTERACTIVE DRAG & RESIZE LOGIC
  cropBox.addEventListener('mousedown', (e) => {
    e.preventDefault();
    const handleEl = e.target.closest('.crop-handle');
    if (handleEl) {
      isResizing = true;
      activeHandle = handleEl.getAttribute('data-handle');
    } else {
      isDragging = true;
    }
    startX = e.clientX;
    startY = e.clientY;
    startLeft = cropBox.offsetLeft;
    startTop = cropBox.offsetTop;
    startWidth = cropBox.offsetWidth;
    startHeight = cropBox.offsetHeight;

    document.addEventListener('mousemove', onMouseMove);
    document.addEventListener('mouseup', onMouseUp);
  });

  function onMouseMove(e) {
    const dx = e.clientX - startX;
    const dy = e.clientY - startY;

    const maxW = cropStage.clientWidth;
    const maxH = cropStage.clientHeight;

    if (isDragging) {
      let newLeft = Math.max(0, Math.min(maxW - cropBox.offsetWidth, startLeft + dx));
      let newTop = Math.max(0, Math.min(maxH - cropBox.offsetHeight, startTop + dy));
      cropBox.style.left = `${newLeft}px`;
      cropBox.style.top = `${newTop}px`;
    } else if (isResizing && activeHandle) {
      let newW = startWidth;
      let newH = startHeight;
      let newL = startLeft;
      let newT = startTop;

      if (activeHandle.includes('e')) newW = Math.max(30, Math.min(maxW - startLeft, startWidth + dx));
      if (activeHandle.includes('s')) newH = Math.max(30, Math.min(maxH - startTop, startHeight + dy));
      if (activeHandle.includes('w')) {
        const potentialW = Math.max(30, startWidth - dx);
        newL = startLeft + (startWidth - potentialW);
        if (newL >= 0) newW = potentialW;
      }
      if (activeHandle.includes('n')) {
        const potentialH = Math.max(30, startHeight - dy);
        newT = startTop + (startHeight - potentialH);
        if (newT >= 0) newH = potentialH;
      }

      cropBox.style.width = `${newW}px`;
      cropBox.style.height = `${newH}px`;
      cropBox.style.left = `${newL}px`;
      cropBox.style.top = `${newT}px`;
    }
    updateBoxBadge();
  }

  function onMouseUp() {
    isDragging = false;
    isResizing = false;
    activeHandle = null;
    document.removeEventListener('mousemove', onMouseMove);
    document.removeEventListener('mouseup', onMouseUp);
  }

  // PROCESS CROP BUTTON CLICK
  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      if (!currentFile) {
        alert('Please select an image first.');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      // Calculate exact pixel selection coordinates on original image
      const scaleX = cropTargetImg.naturalWidth / cropStage.clientWidth;
      const scaleY = cropTargetImg.naturalHeight / cropStage.clientHeight;

      const cropLeft = Math.round(cropBox.offsetLeft * scaleX);
      const cropTop = Math.round(cropBox.offsetTop * scaleY);
      const cropRight = Math.round((cropBox.offsetLeft + cropBox.offsetWidth) * scaleX);
      const cropBottom = Math.round((cropBox.offsetTop + cropBox.offsetHeight) * scaleY);

      const formData = new FormData();
      formData.append('file', currentFile);
      formData.append('options', JSON.stringify({
        left: cropLeft,
        top: cropTop,
        right: cropRight,
        bottom: cropBottom,
        ratio: selectedRatio
      }));

      try {
        const response = await fetch('/api/convert', { method: 'POST', body: formData });
        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success && data.croppedBase64) {
          currentBase64 = data.croppedBase64;
          convertedImg.src = data.croppedBase64;
          downloadBtn.href = data.croppedBase64;
          downloadBtn.download = currentFile.name.replace(/\.[^/.]+$/, "") + '_cropped.jpg';

          origDimsText.textContent = data.origDimensions ? `${data.origDimensions.width} × ${data.origDimensions.height} px` : 'N/A';
          croppedDimsText.textContent = data.croppedDimensions ? `${data.croppedDimensions.width} × ${data.croppedDimensions.height} px` : 'N/A';
          croppedSizeText.textContent = formatSize(data.croppedSize);

          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        } else {
          alert(data.error || 'Crop Image operation failed.');
        }
      } catch (err) {
        alert('Error during crop operation: ' + err.message);
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
