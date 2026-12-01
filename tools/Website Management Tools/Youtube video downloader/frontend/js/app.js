document.addEventListener('DOMContentLoaded', () => {
  // Dynamically resolve API URL matching current origin/hostname
  const currentHost = window.location.hostname || '127.0.0.1';
  const API_BASE_URL = window.location.origin && window.location.origin !== 'null' && !window.location.origin.startsWith('file:')
    ? `${window.location.origin}/api`
    : `http://${currentHost}:8000/api`;

  console.log(`Initialized Downloader App. API Endpoint: ${API_BASE_URL}`);

  // DOM Elements
  const videoUrlInput = document.getElementById('videoUrlInput');
  const fetchFormatsBtn = document.getElementById('fetchFormatsBtn');
  const btnText = document.getElementById('btnText');
  const btnSpinner = document.getElementById('btnSpinner');
  const pasteBtn = document.getElementById('pasteBtn');
  const clearBtn = document.getElementById('clearBtn');
  const statusAlert = document.getElementById('statusAlert');
  
  // Output Elements
  const outputPanel = document.getElementById('outputPanel');
  const previewThumbnail = document.getElementById('previewThumbnail');
  const previewDuration = document.getElementById('previewDuration');
  const previewTitle = document.getElementById('previewTitle');
  const previewAuthor = document.getElementById('previewAuthor');
  const previewPlatform = document.getElementById('previewPlatform');
  const formatTableBody = document.getElementById('formatTableBody');

  // Theme & Modal Elements
  const themeToggleBtn = document.getElementById('themeToggleBtn');
  const searchTrigger = document.getElementById('searchTrigger');
  const searchModalOverlay = document.getElementById('searchModalOverlay');
  const modalSearchInput = document.getElementById('modalSearchInput');

  let currentVideoUrl = '';

  // Input Field Change Handler
  videoUrlInput.addEventListener('input', () => {
    if (videoUrlInput.value.trim().length > 0) {
      clearBtn.style.display = 'inline-flex';
    } else {
      clearBtn.style.display = 'none';
    }
  });

  // Clear Input Button
  clearBtn.addEventListener('click', () => {
    videoUrlInput.value = '';
    clearBtn.style.display = 'none';
    outputPanel.style.display = 'none';
    hideStatus();
    videoUrlInput.focus();
  });

  // Paste Button
  pasteBtn.addEventListener('click', async () => {
    try {
      const text = await navigator.clipboard.readText();
      if (text) {
        videoUrlInput.value = text.trim();
        clearBtn.style.display = 'inline-flex';
        triggerFetch();
      }
    } catch (err) {
      showStatus('Unable to access clipboard automatically. Please right-click & paste.', 'error');
    }
  });



  // Fetch Button Trigger
  fetchFormatsBtn.addEventListener('click', triggerFetch);

  // Trigger Fetch Action
  async function triggerFetch() {
    const url = videoUrlInput.value.trim();
    if (!url) {
      showStatus('<i class="fa-solid fa-triangle-exclamation" style="margin-right: 8px;"></i> Please enter or paste a valid YouTube URL.', 'error');
      return;
    }

    const lowerUrl = url.toLowerCase();
    if (!lowerUrl.includes('youtube.com/') && !lowerUrl.includes('youtu.be/')) {
      showStatus('<i class="fa-solid fa-triangle-exclamation" style="margin-right: 8px;"></i> <strong>YouTube Only:</strong> Only YouTube video and Shorts links are supported. Please paste a valid YouTube URL.', 'error');
      return;
    }

    currentVideoUrl = url;
    hideStatus();
    setLoading(true);
    outputPanel.style.display = 'none';

    try {
      const response = await fetch(`${API_BASE_URL}/info`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        body: JSON.stringify({ url })
      });

      const data = await response.json();

      if (!response.ok || data.status === 'error') {
        throw new Error(data.detail || data.message || 'Failed to fetch video formats.');
      }

      renderVideoResults(data);
      showStatus('<i class="fa-solid fa-circle-check" style="margin-right: 8px;"></i> <strong>Formats loaded successfully!</strong> Select your preferred quality below to download.', 'success');

    } catch (err) {
      console.error('Fetch error:', err);
      showStatus('<i class="fa-solid fa-triangle-exclamation" style="margin-right: 8px;"></i> ' + (err.message || 'Error connecting to backend server at ' + API_BASE_URL), 'error');
    } finally {
      setLoading(false);
    }
  }

  // Render Video Preview & Formats Table
  function renderVideoResults(data) {
    previewThumbnail.src = data.thumbnail || 'https://via.placeholder.com/640x360?text=No+Thumbnail';
    previewDuration.textContent = data.duration || 'N/A';
    previewTitle.textContent = data.title || 'Untitled Video';
    previewAuthor.innerHTML = `<i class="fa-solid fa-user-gear"></i> ${data.uploader || 'Creator'}`;
    previewPlatform.textContent = data.platform || 'Video';

    // Populate Format Rows
    formatTableBody.innerHTML = '';

    if (!data.formats || data.formats.length === 0) {
      formatTableBody.innerHTML = `<tr><td colspan="4" style="padding: 20px; text-align: center;">No formats found for this link.</td></tr>`;
    } else {
      data.formats.forEach(fmt => {
        const tr = document.createElement('tr');
        tr.className = 'format-row';

        const iconClass = fmt.is_audio ? 'fa-solid fa-music' : 'fa-solid fa-file-video';
        const btnBadge = fmt.badge || fmt.quality_label;

        tr.innerHTML = `
          <td class="format-cell">
            <div class="format-quality">
              <i class="${iconClass}" style="color: var(--accent-primary);"></i>
              <span>${fmt.quality_label}</span>
              <span class="format-badge">${btnBadge}</span>
            </div>
          </td>
          <td class="format-cell">
            <span style="font-size: 0.85rem; color: var(--text-muted);">${fmt.resolution || ''}</span>
          </td>
          <td class="format-cell">
            <span style="font-size: 0.85rem; font-weight: 600; color: var(--text-sub);">${fmt.filesize}</span>
          </td>
          <td class="format-cell" style="text-align: right;">
            <button class="btn-primary btn-download-format" 
                    data-spec="${encodeURIComponent(fmt.id)}" 
                    data-isaudio="${fmt.is_audio}" 
                    data-filename="${encodeURIComponent(data.title + '.' + fmt.ext)}">
              <i class="fa-solid fa-download"></i> Download
            </button>
          </td>
        `;

        formatTableBody.appendChild(tr);
      });
    }

    // Attach Click Handlers to Download Buttons
    document.querySelectorAll('.btn-download-format').forEach(btn => {
      btn.addEventListener('click', () => {
        const formatSpec = decodeURIComponent(btn.getAttribute('data-spec'));
        const isAudio = btn.getAttribute('data-isaudio') === 'true';
        const filename = decodeURIComponent(btn.getAttribute('data-filename'));
        
        initiateDownload(currentVideoUrl, formatSpec, isAudio, filename, btn);
      });
    });

    outputPanel.style.display = 'block';
    outputPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  // Initiate Download Handler
  function initiateDownload(videoUrl, formatSpec, isAudio, filename, btnElement) {
    if (!videoUrl) {
      showStatus('<i class="fa-solid fa-triangle-exclamation" style="margin-right: 8px;"></i> No video URL specified.', 'error');
      return;
    }
    
    const originalText = btnElement.innerHTML;
    btnElement.innerHTML = `<span class="spinner" style="width: 14px; height: 14px; border-width: 2px;"></span> Merging & Downloading...`;
    btnElement.disabled = true;

    showStatus('<i class="fa-solid fa-arrows-rotate fa-spin" style="margin-right: 8px;"></i> <strong>Processing & Merging Video...</strong> Your file download will start automatically in a few seconds.', 'success');

    // Clean filename for URL safety
    const safeName = (filename || 'youtube_video').replace(/[^\w\s\.-]/g, '_');
    const downloadApiUrl = `${API_BASE_URL}/download_stream?url=${encodeURIComponent(videoUrl)}&format_spec=${encodeURIComponent(formatSpec)}&is_audio=${isAudio}&filename=${encodeURIComponent(safeName)}`;
    
    // Trigger direct browser attachment download
    window.location.href = downloadApiUrl;

    setTimeout(() => {
      btnElement.innerHTML = originalText;
      btnElement.disabled = false;
      showStatus('<i class="fa-solid fa-circle-check" style="margin-right: 8px;"></i> <strong>Download initiated!</strong> Your video/audio file is saving to your device.', 'success');
    }, 6000);
  }

  // Loading State Indicator
  function setLoading(isLoading) {
    if (isLoading) {
      btnSpinner.style.display = 'inline-block';
      btnText.textContent = 'Processing Link...';
      fetchFormatsBtn.disabled = true;
    } else {
      btnSpinner.style.display = 'none';
      btnText.textContent = 'Fetch Video Formats';
      fetchFormatsBtn.disabled = false;
    }
  }

  // Status Alert Handler
  function showStatus(message, type) {
    statusAlert.innerHTML = message;
    statusAlert.className = `status-alert ${type}`;
    statusAlert.style.display = 'block';
  }

  function hideStatus() {
    statusAlert.style.display = 'none';
  }

  // FAQ Accordion Toggle
  document.querySelectorAll('.faq-question').forEach(q => {
    q.addEventListener('click', () => {
      const item = q.parentElement;
      const isActive = item.classList.contains('active');

      document.querySelectorAll('.faq-item').forEach(i => i.classList.remove('active'));

      if (!isActive) {
        item.classList.add('active');
      }
    });
  });

  // Search Modal (Ctrl+K)
  searchTrigger.addEventListener('click', openSearchModal);
  
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
      e.preventDefault();
      openSearchModal();
    }
    if (e.key === 'Escape' && searchModalOverlay.style.display === 'flex') {
      closeSearchModal();
    }
  });

  searchModalOverlay.addEventListener('click', (e) => {
    if (e.target === searchModalOverlay) {
      closeSearchModal();
    }
  });

  function openSearchModal() {
    searchModalOverlay.style.display = 'flex';
    modalSearchInput.value = '';
    modalSearchInput.focus();
  }

  function closeSearchModal() {
    searchModalOverlay.style.display = 'none';
  }

  // Theme Switcher Toggle
  themeToggleBtn.addEventListener('click', () => {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    themeToggleBtn.querySelector('i').className = isDark ? 'fa-solid fa-sun' : 'fa-solid fa-moon';
  });

});
