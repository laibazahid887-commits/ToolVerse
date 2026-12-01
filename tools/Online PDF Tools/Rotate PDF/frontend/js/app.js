/**
 * ToolVerse Document Rotator - Core Application Controller
 * Real-time client-side page orientation management and backend integration.
 */

document.addEventListener('DOMContentLoaded', () => {
    // State management
    let activeFile = null;
    let pages = []; // Array of { pageIndex, pageNumber, rotation, thumbUrl }
    let currentResultBlob = null;
    let currentResultUrl = null;
    let currentResultFilename = 'rotated_document.pdf';

    // DOM Elements
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeIcon');
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const rotationStudio = document.getElementById('rotationStudio');
    const pagesGridContainer = document.getElementById('pagesGridContainer');
    const docNameEl = document.getElementById('docName');
    const docMetaEl = document.getElementById('docMeta');
    const filterSelect = document.getElementById('filterSelect');
    const rotateAllLeftBtn = document.getElementById('rotateAllLeftBtn');
    const rotateAllRightBtn = document.getElementById('rotateAllRightBtn');
    const resetAllBtn = document.getElementById('resetAllBtn');
    const clearDocBtn = document.getElementById('clearDocBtn');
    const outputFilenameInput = document.getElementById('outputFilename');
    const applyRotateBtn = document.getElementById('applyRotateBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');
    const outputPanel = document.getElementById('outputPanel');
    const downloadRotatedBtn = document.getElementById('downloadRotatedBtn');
    const previewRotatedBtn = document.getElementById('previewRotatedBtn');
    const resetStudioBtn = document.getElementById('resetStudioBtn');
    const resultTotalPagesEl = document.getElementById('resultTotalPages');
    const resultRotatedCountEl = document.getElementById('resultRotatedCount');
    const resultOutputSizeEl = document.getElementById('resultOutputSize');
    const toastContainer = document.getElementById('toastContainer');

    // ==========================================
    // 1. Theme Engine & State Persistence
    // ==========================================
    const initTheme = () => {
        // Inherit global theme initialized by tool_master_layout
        const savedTheme = localStorage.getItem('toolverse_theme') || localStorage.getItem('tv_theme') || localStorage.getItem('tv_admin_theme');
        if (savedTheme === 'dark') {
            document.documentElement.classList.add('dark');
            document.documentElement.classList.remove('light');
        } else if (savedTheme === 'light') {
            document.documentElement.classList.remove('dark');
            document.documentElement.classList.add('light');
        }
    };

    const toggleTheme = () => {
        const isDark = document.documentElement.classList.toggle('dark');
        localStorage.setItem('tv_theme', isDark ? 'dark' : 'light');
        if (themeIcon) themeIcon.textContent = isDark ? 'light_mode' : 'dark_mode';
    };

    // Theme toggling handled globally by ToolVerse platform navbar
    initTheme();

    // ==========================================
    // 2. Toast Notifications Utility
    // ==========================================
    const showToast = (message, icon = 'info') => {
        if (!toastContainer) return;
        const toast = document.createElement('div');
        toast.className = 'toast';
        toast.innerHTML = `
            <span class="material-symbols-outlined" style="color: var(--accent-indigo); font-size: 1.25rem;">${icon}</span>
            <span>${message}</span>
        `;
        toastContainer.appendChild(toast);
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(10px)';
            toast.style.transition = 'all 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, 3200);
    };

    // Helper: format bytes
    const formatBytes = (bytes, decimals = 1) => {
        if (!+bytes) return '0 B';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return `${parseFloat((bytes / Math.pow(k, i)).toFixed(dm))} ${sizes[i]}`;
    };

    // ==========================================
    // 3. Dropzone & PDF Ingestion
    // ==========================================
    const handleFile = async (file) => {
        if (!file || !file.name.toLowerCase().endsWith('.pdf')) {
            showToast('Please select a valid PDF document.', 'warning');
            return;
        }

        activeFile = file;
        const baseName = file.name.replace(/\.[^/.]+$/, '');
        if (outputFilenameInput) {
            outputFilenameInput.value = `${baseName}_rotated.pdf`;
        }

        // Hide output panel if currently active
        if (outputPanel) outputPanel.classList.remove('active');

        // Loading feedback in dropzone
        const origDropContent = dropzone.innerHTML;
        dropzone.innerHTML = `
            <div class="dropzone-content">
                <div class="dropzone-icon animate-spin" style="animation: spin 1.2s linear infinite;">
                    <span class="material-symbols-outlined">sync</span>
                </div>
                <h2 class="dropzone-title">Inspecting & Rendering Document Pages...</h2>
                <p class="dropzone-desc">Reading page structure and generating high-resolution previews</p>
            </div>
        `;

        const formData = new FormData();
        formData.append('file', file);

        try {
            const res = await fetch('/api/upload-and-render', {
                method: 'POST',
                body: formData
            });

            if (!res.ok) {
                let errMsg = 'Failed to inspect document';
                try {
                    const errData = await res.json();
                    errMsg = errData.error || errMsg;
                } catch (_) {}
                throw new Error(errMsg);
            }

            const data = await res.json();
            pages = (data.pages || []).map(p => ({
                pageIndex: p.page_index,
                pageNumber: p.page_number,
                rotation: p.original_rotation || 0,
                thumbUrl: p.thumbnail_url
            }));

            // Reset dropzone HTML
            dropzone.innerHTML = origDropContent;
            rebindDropzone();

            // Populate toolbar info
            if (docNameEl) docNameEl.textContent = data.filename;
            if (docMetaEl) docMetaEl.textContent = `${data.page_count} ${data.page_count === 1 ? 'page' : 'pages'} • ${formatBytes(data.size_bytes)}`;

            renderPagesGrid();
            rotationStudio.classList.add('active');
            rotationStudio.scrollIntoView({ behavior: 'smooth', block: 'start' });
            showToast(`Loaded ${data.page_count} page${data.page_count === 1 ? '' : 's'} successfully.`, 'check_circle');

        } catch (err) {
            dropzone.innerHTML = origDropContent;
            rebindDropzone();
            showToast(err.message || 'Error occurred while loading document.', 'error');
        }
    };

    const rebindDropzone = () => {
        const newDropzone = document.getElementById('dropzone');
        const newFileInput = document.getElementById('fileInput');
        if (newDropzone) {
            ['dragenter', 'dragover'].forEach(eventName => {
                newDropzone.addEventListener(eventName, (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    newDropzone.classList.add('dragover');
                });
            });

            ['dragleave', 'drop'].forEach(eventName => {
                newDropzone.addEventListener(eventName, (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    newDropzone.classList.remove('dragover');
                });
            });

            newDropzone.addEventListener('drop', (e) => {
                if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]) {
                    handleFile(e.dataTransfer.files[0]);
                }
            });

            newDropzone.addEventListener('click', () => {
                const fi = document.getElementById('fileInput');
                if (fi) fi.click();
            });
        }

        if (newFileInput) {
            newFileInput.addEventListener('change', (e) => {
                if (e.target.files && e.target.files[0]) {
                    handleFile(e.target.files[0]);
                    e.target.value = '';
                }
            });
        }

        const samplePdfBtn = document.getElementById('samplePdfBtn');
        if (samplePdfBtn) {
            samplePdfBtn.addEventListener('click', async (e) => {
                e.stopPropagation();
                try {
                    showToast('Loading sample document...', 'info');
                    const res = await fetch('/assets/sample_rotate.pdf');
                    if (!res.ok) throw new Error('Could not load sample file.');
                    const blob = await res.blob();
                    const file = new File([blob], 'Sample_Orientation_Document.pdf', { type: 'application/pdf' });
                    handleFile(file);
                } catch (err) {
                    showToast('Unable to load sample PDF: ' + err.message, 'warning');
                }
            });
        }
    };

    rebindDropzone();

    // ==========================================
    // 4. Page Grid Rendering & Rotation Engine
    // ==========================================
    window.rotatePage = (pageIndex, delta) => {
        const page = pages.find(p => p.pageIndex === pageIndex);
        if (!page) return;
        page.rotation = (page.rotation + delta + 360) % 360;
        updateCardVisuals(pageIndex);
    };

    const updateCardVisuals = (pageIndex) => {
        const page = pages.find(p => p.pageIndex === pageIndex);
        if (!page) return;

        const card = document.querySelector(`.page-card[data-index="${pageIndex}"]`);
        if (!card) return;

        // Update degree badge
        const badge = card.querySelector('.rotation-badge');
        if (badge) {
            badge.textContent = `${page.rotation}°`;
            if (page.rotation !== 0) {
                badge.classList.add('rotated');
            } else {
                badge.classList.remove('rotated');
            }
        }

        // Update real-time CSS transform
        const previewElement = card.querySelector('.page-thumb-img') || card.querySelector('.page-mockup');
        if (previewElement) {
            previewElement.style.transform = `rotate(${page.rotation}deg)`;
        }
    };

    const renderPagesGrid = () => {
        if (!pagesGridContainer) return;
        pagesGridContainer.innerHTML = '';

        pages.forEach((page) => {
            const card = document.createElement('div');
            card.className = 'page-card';
            card.dataset.index = page.pageIndex;

            const isRotated = page.rotation !== 0;

            const thumbnailContent = page.thumbUrl ? `
                <img src="${page.thumbUrl}" 
                     class="page-thumb-img" 
                     alt="Page ${page.pageNumber}" 
                     style="transform: rotate(${page.rotation}deg);">
            ` : `
                <div class="page-mockup" style="transform: rotate(${page.rotation}deg);">
                    <div class="mockup-line"></div>
                    <div class="mockup-line"></div>
                    <div class="mockup-line short"></div>
                    <div class="mockup-line" style="margin-top: auto;"></div>
                </div>
            `;

            card.innerHTML = `
                <div class="page-card-header">
                    <span class="page-number-pill">Page ${page.pageNumber}</span>
                    <span class="rotation-badge ${isRotated ? 'rotated' : ''}">${page.rotation}°</span>
                </div>

                <div class="page-thumb-stage">
                    ${thumbnailContent}
                </div>

                <div class="page-card-footer">
                    <button type="button" class="btn-rotate" title="Rotate Left (-90°)" onclick="rotatePage(${page.pageIndex}, -90)">
                        <span class="material-symbols-outlined" style="font-size: 1.1rem;">rotate_left</span>
                        <span>-90°</span>
                    </button>
                    <button type="button" class="btn-rotate" title="Rotate Right (+90°)" onclick="rotatePage(${page.pageIndex}, 90)">
                        <span class="material-symbols-outlined" style="font-size: 1.1rem;">rotate_right</span>
                        <span>+90°</span>
                    </button>
                </div>
            `;

            pagesGridContainer.appendChild(card);
        });
    };

    // ==========================================
    // 5. Bulk Rotation Actions
    // ==========================================
    const applyBulkRotation = (delta) => {
        const filterMode = filterSelect ? filterSelect.value : 'all';
        let affected = 0;

        pages.forEach((page) => {
            let shouldRotate = true;
            if (filterMode === 'odd') shouldRotate = (page.pageNumber % 2 !== 0);
            if (filterMode === 'even') shouldRotate = (page.pageNumber % 2 === 0);

            if (shouldRotate) {
                page.rotation = (page.rotation + delta + 360) % 360;
                updateCardVisuals(page.pageIndex);
                affected++;
            }
        });

        showToast(`Rotated ${affected} page${affected === 1 ? '' : 's'}.`, 'sync');
    };

    if (rotateAllRightBtn) {
        rotateAllRightBtn.addEventListener('click', () => applyBulkRotation(90));
    }

    if (rotateAllLeftBtn) {
        rotateAllLeftBtn.addEventListener('click', () => applyBulkRotation(-90));
    }

    if (resetAllBtn) {
        resetAllBtn.addEventListener('click', () => {
            pages.forEach((page) => {
                page.rotation = 0;
                updateCardVisuals(page.pageIndex);
            });
            showToast('All page rotations reset to 0°.', 'restart_alt');
        });
    }

    if (clearDocBtn) {
        clearDocBtn.addEventListener('click', () => {
            activeFile = null;
            pages = [];
            rotationStudio.classList.remove('active');
            if (outputPanel) outputPanel.classList.remove('active');
            showToast('Document cleared.', 'delete_sweep');
        });
    }

    // ==========================================
    // 6. Rotate & Download Execution
    // ==========================================
    if (applyRotateBtn) {
        applyRotateBtn.addEventListener('click', async () => {
            if (!activeFile || pages.length === 0) {
                showToast('Please upload a PDF document first.', 'warning');
                return;
            }

            if (outputPanel) outputPanel.classList.remove('active');

            applyRotateBtn.disabled = true;
            progressContainer.classList.add('active');
            progressBarFill.style.width = '25%';
            progressStatusText.innerHTML = '<span class="material-symbols-outlined animate-spin" style="font-size: 1.1rem;">sync</span> Processing orientation coordinates...';

            const rotationsMap = {};
            let rotatedCount = 0;
            pages.forEach(p => {
                if (p.rotation !== 0) {
                    rotationsMap[String(p.pageIndex)] = p.rotation;
                    rotatedCount++;
                }
            });

            let customName = (outputFilenameInput && outputFilenameInput.value.trim()) || 'rotated_document.pdf';
            if (!customName.toLowerCase().endsWith('.pdf')) {
                customName += '.pdf';
            }
            currentResultFilename = customName;

            const metadata = {
                page_rotations: rotationsMap,
                output_filename: customName
            };

            const formData = new FormData();
            formData.append('file', activeFile);
            formData.append('metadata', JSON.stringify(metadata));

            setTimeout(() => {
                progressBarFill.style.width = '70%';
                progressStatusText.innerHTML = '<span class="material-symbols-outlined" style="font-size: 1.1rem;">screen_rotation</span> Applying lossless page transformations...';
            }, 500);

            try {
                const response = await fetch('/api/rotate', {
                    method: 'POST',
                    body: formData
                });

                if (!response.ok) {
                    let errMsg = 'Failed to rotate document';
                    try {
                        const errData = await response.json();
                        errMsg = errData.error || errMsg;
                    } catch (_) {}
                    throw new Error(errMsg);
                }

                progressBarFill.style.width = '95%';
                progressStatusText.innerHTML = '<span class="material-symbols-outlined" style="font-size: 1.1rem;">download_done</span> Assembling final document...';

                const totalPages = response.headers.get('X-Total-Pages') || pages.length;
                const rotatedPages = response.headers.get('X-Rotated-Pages') || rotatedCount;
                const outputBytes = response.headers.get('X-Output-Bytes');

                const blob = await response.blob();
                currentResultBlob = blob;
                if (currentResultUrl) {
                    URL.revokeObjectURL(currentResultUrl);
                }
                currentResultUrl = URL.createObjectURL(blob);

                progressBarFill.style.width = '100%';
                setTimeout(() => {
                    progressContainer.classList.remove('active');
                    applyRotateBtn.disabled = false;

                    if (resultTotalPagesEl) resultTotalPagesEl.textContent = totalPages;
                    if (resultRotatedCountEl) resultRotatedCountEl.textContent = `${rotatedPages} Pages`;
                    if (resultOutputSizeEl) resultOutputSizeEl.textContent = outputBytes ? formatBytes(outputBytes) : formatBytes(blob.size);

                    if (outputPanel) {
                        outputPanel.classList.add('active');
                        outputPanel.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    }
                    showToast('PDF document rotated successfully!', 'check_circle');
                }, 400);

            } catch (err) {
                progressContainer.classList.remove('active');
                applyRotateBtn.disabled = false;
                showToast(err.message || 'Error occurred while saving document.', 'error');
            }
        });
    }

    // ==========================================
    // 7. Output Result Actions
    // ==========================================
    if (downloadRotatedBtn) {
        downloadRotatedBtn.addEventListener('click', () => {
            if (!currentResultUrl) return;
            const a = document.createElement('a');
            a.href = currentResultUrl;
            a.download = currentResultFilename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            showToast('Download initiated!', 'file_download');
        });
    }

    if (previewRotatedBtn) {
        previewRotatedBtn.addEventListener('click', () => {
            if (!currentResultUrl) return;
            window.open(currentResultUrl, '_blank');
        });
    }

    if (resetStudioBtn) {
        resetStudioBtn.addEventListener('click', () => {
            activeFile = null;
            pages = [];
            rotationStudio.classList.remove('active');
            if (outputPanel) outputPanel.classList.remove('active');
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // ==========================================
    // 8. FAQ Accordion Interaction
    // ==========================================
    const faqItems = document.querySelectorAll('.faq-item');
    faqItems.forEach(item => {
        const btn = item.querySelector('.faq-question-btn');
        if (btn) {
            btn.addEventListener('click', () => {
                const isActive = item.classList.contains('active');
                faqItems.forEach(other => other.classList.remove('active'));
                if (!isActive) {
                    item.classList.add('active');
                }
            });
        }
    });
});
