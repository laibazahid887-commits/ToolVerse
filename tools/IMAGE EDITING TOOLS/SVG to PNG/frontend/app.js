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

// High-Fidelity SVG to PNG Rasterizer Engine
function rasterizeSvgToPng(svgText, scale = 2) {
  return new Promise((resolve, reject) => {
    try {
      const parser = new DOMParser();
      const doc = parser.parseFromString(svgText, 'image/svg+xml');
      const parserError = doc.querySelector('parsererror');
      if (parserError) {
        return reject(new Error('Invalid SVG file format'));
      }

      const svgEl = doc.querySelector('svg');
      if (!svgEl) {
        return reject(new Error('No SVG element found in file'));
      }

      // Extract width and height
      let width = parseFloat(svgEl.getAttribute('width'));
      let height = parseFloat(svgEl.getAttribute('height'));

      // Check viewBox if width or height missing
      if (!width || !height || isNaN(width) || isNaN(height)) {
        const viewBox = svgEl.getAttribute('viewBox') || svgEl.getAttribute('viewbox');
        if (viewBox) {
          const parts = viewBox.trim().split(/[\s,]+/).map(Number);
          if (parts.length === 4 && parts[2] > 0 && parts[3] > 0) {
            width = parts[2];
            height = parts[3];
          }
        }
      }

      if (!width || isNaN(width) || width <= 0) width = 800;
      if (!height || isNaN(height) || height <= 0) height = 600;

      // Ensure explicit width & height on SVG for Image loader
      svgEl.setAttribute('width', width);
      svgEl.setAttribute('height', height);
      const serializer = new XMLSerializer();
      const cleanSvgText = serializer.serializeToString(doc);

      const blob = new Blob([cleanSvgText], { type: 'image/svg+xml;charset=utf-8' });
      const blobUrl = URL.createObjectURL(blob);
      const img = new Image();

      img.onload = () => {
        try {
          const renderWidth = Math.round(width * scale);
          const renderHeight = Math.round(height * scale);

          const canvas = document.createElement('canvas');
          canvas.width = renderWidth;
          canvas.height = renderHeight;
          const ctx = canvas.getContext('2d');

          // High quality image smoothing
          ctx.imageSmoothingEnabled = true;
          ctx.imageSmoothingQuality = 'high';
          ctx.clearRect(0, 0, renderWidth, renderHeight);
          ctx.drawImage(img, 0, 0, renderWidth, renderHeight);

          URL.revokeObjectURL(blobUrl);

          canvas.toBlob((pngBlob) => {
            if (!pngBlob) {
              return reject(new Error('Failed to generate PNG blob'));
            }
            const pngReader = new FileReader();
            pngReader.onload = () => {
              resolve({
                success: true,
                pngBase64: pngReader.result,
                pngSize: pngBlob.size,
                dimensions: { width: renderWidth, height: renderHeight }
              });
            };
            pngReader.readAsDataURL(pngBlob);
          }, 'image/png');
        } catch (err) {
          URL.revokeObjectURL(blobUrl);
          reject(err);
        }
      };

      img.onerror = () => {
        URL.revokeObjectURL(blobUrl);
        reject(new Error('Browser could not render this SVG graphic'));
      };

      img.src = blobUrl;
    } catch (err) {
      reject(err);
    }
  });
}

document.addEventListener('DOMContentLoaded', () => {
  const dropzone = document.getElementById('dropzone');
  const fileInput = document.getElementById('fileInput');
  const processBtn = document.getElementById('processBtn');
  const spinner = document.getElementById('spinner');
  const outputCard = document.getElementById('outputCard');
  const origSizeText = document.getElementById('origSizeText');
  const pngSizeText = document.getElementById('pngSizeText');
  const dimsText = document.getElementById('dimsText');
  const pngPreview = document.getElementById('pngPreview');
  const downloadBtn = document.getElementById('downloadBtn');

  let currentFile = null;
  let currentSvgText = '';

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
    if (!file.name.toLowerCase().endsWith('.svg') && file.type !== 'image/svg+xml') {
      alert('Please upload an SVG file.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      alert('File size exceeds the 5MB limit. Please select an SVG under 5MB.');
      return;
    }
    currentFile = file;

    const reader = new FileReader();
    reader.onload = (e) => {
      currentSvgText = e.target.result;
      const previewDataUrl = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(currentSvgText);
      dropzone.innerHTML = `
        <input type="file" id="fileInput" accept=".svg,image/svg+xml" hidden />
        <div class="drop-preview-container">
          <img src="${previewDataUrl}" class="drop-preview-img" alt="Uploaded SVG Preview" />
          <div class="drop-preview-name">Selected: ${file.name}</div>
          <div class="drop-preview-size">${(file.size / 1024).toFixed(1)} KB</div>
          <span class="drop-preview-change">Click or Drop to change file</span>
        </div>
      `;
      document.getElementById('fileInput').addEventListener('change', (evt) => {
        if (evt.target.files && evt.target.files[0]) handleFileSelect(evt.target.files[0]);
      });
    };
    reader.readAsText(file);
  }

  processBtn.addEventListener('click', async () => {
    if (!currentFile || !currentSvgText) {
      alert('Please select an SVG file first.');
      return;
    }

    spinner.classList.remove('hidden');
    processBtn.disabled = true;

    try {
      // 1. High-fidelity rendering
      const result = await rasterizeSvgToPng(currentSvgText, 2);

      pngPreview.src = result.pngBase64;
      origSizeText.textContent = `${(currentFile.size / 1024).toFixed(1)} KB`;
      pngSizeText.textContent = `${(result.pngSize / 1024).toFixed(1)} KB`;
      dimsText.textContent = `${result.dimensions.width} × ${result.dimensions.height} px`;

      downloadBtn.href = result.pngBase64;
      downloadBtn.download = `${currentFile.name.replace(/\.[^/.]+$/, '')}.png`;
      outputCard.classList.remove('hidden');

      // Smooth scroll to output
      outputCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } catch (err) {
      console.error('SVG Conversion error:', err);
      alert(err.message || 'SVG to PNG conversion failed. Please verify the SVG format.');
    } finally {
      spinner.classList.add('hidden');
      processBtn.disabled = false;
    }
  });
});
