/**
 * Universal Document Merger - Core Application Controller
 * High-performance, client-side queue management and server integration.
 */

document.addEventListener('DOMContentLoaded', () => {
    // State management
    let queue = [];
    let draggedIndex = null;
    let currentResultBlob = null;
    let currentResultUrl = null;
    let currentResultFilename = 'merged_document.pdf';

    // DOM Elements
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeIcon');
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const queueSection = document.getElementById('queueSection');
    const fileListContainer = document.getElementById('fileListContainer');
    const totalFilesCountEl = document.getElementById('totalFilesCount');
    const totalSizeEl = document.getElementById('totalSize');
    const clearAllBtn = document.getElementById('clearAllBtn');
    const addMoreBtn = document.getElementById('addMoreBtn');
    const sortSelect = document.getElementById('sortSelect');
    const outputFilenameInput = document.getElementById('outputFilename');
    const blankPageToggle = document.getElementById('blankPageToggle');
    const mergeBtn = document.getElementById('mergeBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');
    const outputPanel = document.getElementById('outputPanel');
    const downloadMergedBtn = document.getElementById('downloadMergedBtn');
    const previewMergedBtn = document.getElementById('previewMergedBtn');
    const resetMergeBtn = document.getElementById('resetMergeBtn');
    const resultTotalPagesEl = document.getElementById('resultTotalPages');
    const resultOutputSizeEl = document.getElementById('resultOutputSize');
    const resultFilesMergedEl = document.getElementById('resultFilesMerged');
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

    // Helper: format bytes into clean human readable string
    const formatBytes = (bytes, decimals = 1) => {
        if (!+bytes) return '0 B';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return `${parseFloat((bytes / Math.pow(k, i)).toFixed(dm))} ${sizes[i]}`;
    };

    // ==========================================
    // 3. Dropzone & File Ingestion
    // ==========================================
    const handleFiles = async (filesList) => {
        const incoming = Array.from(filesList).filter(f => f.name.toLowerCase().endsWith('.pdf'));
        
        if (incoming.length === 0) {
            showToast('Please select valid PDF documents.', 'warning');
            return;
        }

        const formData = new FormData();
        incoming.forEach(f => formData.append('files', f));

        // Optimistically add files to queue
        const startIndex = queue.length;
        incoming.forEach((file, idx) => {
            queue.push({
                id: 'doc_' + Date.now() + '_' + Math.random().toString(36).substr(2, 5),
                file: file,
                name: file.name,
                size: file.size,
                pageCount: '...',
                range: ''
            });
        });

        renderQueue();
        showToast(`Added ${incoming.length} document${incoming.length > 1 ? 's' : ''} to queue.`, 'check_circle');

        // Asynchronously inspect document metadata
        try {
            const res = await fetch('/api/inspect', {
                method: 'POST',
                body: formData
            });
            if (res.ok) {
                const data = await res.json();
                if (data.documents && Array.isArray(data.documents)) {
                    data.documents.forEach((doc, i) => {
                        const targetItem = queue[startIndex + i];
                        if (targetItem) {
                            targetItem.pageCount = doc.page_count || 1;
                        }
                    });
                    renderQueue();
                }
            }
        } catch (e) {
            // Fallback default
            queue.forEach(item => {
                if (item.pageCount === '...') item.pageCount = 1;
            });
            renderQueue();
        }
    };

    // Dropzone event listeners
    if (dropzone) {
        ['dragenter', 'dragover'].forEach(eventName => {
            dropzone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropzone.classList.add('dragover');
            });
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropzone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropzone.classList.remove('dragover');
            });
        });

        dropzone.addEventListener('drop', (e) => {
            if (e.dataTransfer && e.dataTransfer.files) {
                handleFiles(e.dataTransfer.files);
            }
        });

        dropzone.addEventListener('click', () => {
            if (fileInput) fileInput.click();
        });
    }

    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            if (e.target.files && e.target.files.length > 0) {
                handleFiles(e.target.files);
                fileInput.value = '';
            }
        });
    }

    const samplePdfBtn = document.getElementById('samplePdfBtn');
    if (samplePdfBtn) {
        samplePdfBtn.addEventListener('click', async (e) => {
            e.stopPropagation();
            try {
                showToast('Loading sample documents...', 'info');
                const [res1, res2] = await Promise.all([
                    fetch('/assets/sample_doc_1.pdf'),
                    fetch('/assets/sample_doc_2.pdf')
                ]);
                if (!res1.ok || !res2.ok) throw new Error('Could not load sample documents.');
                const [b1, b2] = await Promise.all([res1.blob(), res2.blob()]);
                const f1 = new File([b1], 'Proposal_Part1_Vision.pdf', { type: 'application/pdf' });
                const f2 = new File([b2], 'Proposal_Part2_Milestones.pdf', { type: 'application/pdf' });
                handleFiles([f1, f2]);
            } catch (err) {
                showToast('Unable to load sample PDFs: ' + err.message, 'warning');
            }
        });
    }

    if (addMoreBtn) {
        addMoreBtn.addEventListener('click', () => {
            if (fileInput) fileInput.click();
        });
    }

    if (clearAllBtn) {
        clearAllBtn.addEventListener('click', () => {
            if (queue.length === 0) return;
            queue = [];
            renderQueue();
            if (outputPanel) outputPanel.classList.remove('active');
            showToast('Queue cleared.', 'delete_sweep');
        });
    }

    // ==========================================
    // 4. Sorting, Reordering & Rendering
    // ==========================================
    if (sortSelect) {
        sortSelect.addEventListener('change', (e) => {
            const mode = e.target.value;
            if (mode === 'az') {
                queue.sort((a, b) => a.name.localeCompare(b.name));
            } else if (mode === 'za') {
                queue.sort((a, b) => b.name.localeCompare(a.name));
            } else if (mode === 'size') {
                queue.sort((a, b) => b.size - a.size);
            }
            renderQueue();
            showToast('Documents reordered.', 'sort_by_alpha');
        });
    }

    window.moveItem = (index, direction) => {
        const targetIndex = index + direction;
        if (targetIndex < 0 || targetIndex >= queue.length) return;
        const [moved] = queue.splice(index, 1);
        queue.splice(targetIndex, 0, moved);
        renderQueue();
    };

    window.removeItem = (index) => {
        const [removed] = queue.splice(index, 1);
        renderQueue();
        showToast(`Removed "${removed.name}".`, 'remove_circle_outline');
    };

    window.updateRange = (index, value) => {
        if (queue[index]) {
            queue[index].range = value;
        }
    };

    const renderQueue = () => {
        if (queue.length === 0) {
            queueSection.classList.remove('active');
            mergeBtn.disabled = true;
            return;
        }

        queueSection.classList.add('active');
        mergeBtn.disabled = queue.length < 2;

        // Update metrics
        totalFilesCountEl.textContent = `${queue.length} document${queue.length > 1 ? 's' : ''}`;
        const totalBytes = queue.reduce((acc, curr) => acc + curr.size, 0);
        totalSizeEl.textContent = formatBytes(totalBytes);

        // Render thumbnail card items (Category 10: PDF Thumbnail Reordering Grid)
        fileListContainer.innerHTML = '';
        queue.forEach((item, index) => {
            const card = document.createElement('div');
            card.className = 'pdf-thumb-card';
            card.setAttribute('draggable', 'true');
            card.dataset.index = index;

            card.innerHTML = `
                <div class="thumb-card-header">
                    <div class="thumb-order-badge">${index + 1}</div>
                    <button type="button" class="thumb-delete-btn" title="Remove Document" onclick="removeItem(${index})">
                        <span class="material-symbols-outlined" style="font-size: 1.15rem;">close</span>
                    </button>
                </div>

                <div class="thumb-preview-box">
                    <div class="thumb-preview-icon">
                        <span class="material-symbols-outlined">description</span>
                    </div>
                    <div style="font-size: 0.72rem; color: var(--text-muted); font-weight: 500;">PDF Document</div>
                    <div class="thumb-page-badge">${item.pageCount} ${item.pageCount === 1 ? 'page' : 'pages'}</div>
                </div>

                <div class="thumb-card-body">
                    <div class="thumb-file-name" title="${item.name}">${item.name}</div>
                    <div class="thumb-file-size mono-font">${formatBytes(item.size)}</div>
                    <input type="text" 
                           class="thumb-range-field" 
                           placeholder="Pages (e.g. 1-3, 5)" 
                           value="${item.range || ''}"
                           oninput="updateRange(${index}, this.value)"
                           title="Leave blank to include all pages">
                </div>

                <div class="thumb-card-footer">
                    <button type="button" class="thumb-nav-btn" title="Move Left" ${index === 0 ? 'disabled' : `onclick="moveItem(${index}, -1)"`}>
                        <span class="material-symbols-outlined" style="font-size: 1.1rem;">arrow_back</span>
                    </button>
                    <div style="font-size: 0.75rem; color: var(--text-muted); font-weight: 600;">#${index + 1}</div>
                    <button type="button" class="thumb-nav-btn" title="Move Right" ${index === queue.length - 1 ? 'disabled' : `onclick="moveItem(${index}, 1)"`}>
                        <span class="material-symbols-outlined" style="font-size: 1.1rem;">arrow_forward</span>
                    </button>
                </div>
            `;

            // HTML5 Drag and Drop events
            card.addEventListener('dragstart', (e) => {
                draggedIndex = index;
                card.classList.add('dragging');
                e.dataTransfer.effectAllowed = 'move';
            });

            card.addEventListener('dragend', () => {
                card.classList.remove('dragging');
                draggedIndex = null;
            });

            card.addEventListener('dragover', (e) => {
                e.preventDefault();
                e.dataTransfer.dropEffect = 'move';
            });

            card.addEventListener('drop', (e) => {
                e.preventDefault();
                if (draggedIndex === null || draggedIndex === index) return;
                const [moved] = queue.splice(draggedIndex, 1);
                queue.splice(index, 0, moved);
                renderQueue();
            });

            fileListContainer.appendChild(card);
        });

        // Append interactive "Add More" tile to grid
        const addTile = document.createElement('div');
        addTile.className = 'pdf-add-card';
        addTile.innerHTML = `
            <span class="material-symbols-outlined">add_circle</span>
            <span style="font-size: 0.85rem; font-weight: 600;">Add Document</span>
        `;
        addTile.addEventListener('click', () => {
            if (fileInput) fileInput.click();
        });
        fileListContainer.appendChild(addTile);
    };

    // ==========================================
    // 5. Document Merging Engine
    // ==========================================
    if (mergeBtn) {
        mergeBtn.addEventListener('click', async () => {
            if (queue.length < 2) {
                showToast('Please add at least 2 PDF documents to merge.', 'warning');
                return;
            }

            // Output panel reset
            if (outputPanel) outputPanel.classList.remove('active');

            // Setup Progress
            mergeBtn.disabled = true;
            progressContainer.classList.add('active');
            progressBarFill.style.width = '20%';
            progressStatusText.innerHTML = '<span class="material-symbols-outlined animate-spin" style="font-size: 1.1rem;">sync</span> Reading documents and preparing queue...';

            const formData = new FormData();
            const orderKeys = [];
            const pageRanges = {};

            queue.forEach((item, idx) => {
                formData.append('files', item.file);
                orderKeys.push(item.name);
                if (item.range && item.range.trim()) {
                    pageRanges[item.name] = item.range.trim();
                    pageRanges[String(idx)] = item.range.trim();
                }
            });

            let customName = (outputFilenameInput && outputFilenameInput.value.trim()) || 'merged_document.pdf';
            if (!customName.toLowerCase().endsWith('.pdf')) {
                customName += '.pdf';
            }
            currentResultFilename = customName;

            const metadata = {
                order: orderKeys,
                page_ranges: pageRanges,
                output_filename: customName,
                add_blank_page: blankPageToggle ? blankPageToggle.checked : false
            };
            formData.append('metadata', JSON.stringify(metadata));

            setTimeout(() => {
                progressBarFill.style.width = '60%';
                progressStatusText.innerHTML = '<span class="material-symbols-outlined" style="font-size: 1.1rem;">auto_awesome</span> Merging pages and preserving document fidelity...';
            }, 600);

            try {
                const response = await fetch('/api/merge', {
                    method: 'POST',
                    body: formData
                });

                if (!response.ok) {
                    let errMsg = 'Failed to merge documents';
                    try {
                        const errData = await response.json();
                        errMsg = errData.error || errMsg;
                    } catch (_) {}
                    throw new Error(errMsg);
                }

                progressBarFill.style.width = '90%';
                progressStatusText.innerHTML = '<span class="material-symbols-outlined" style="font-size: 1.1rem;">download_done</span> Finalizing output file...';

                // Extract metrics headers
                const totalPages = response.headers.get('X-Total-Pages') || 'Multiple';
                const mergedCount = response.headers.get('X-Merged-Files') || queue.length;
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
                    mergeBtn.disabled = false;

                    // Populate summary
                    if (resultTotalPagesEl) resultTotalPagesEl.textContent = totalPages;
                    if (resultFilesMergedEl) resultFilesMergedEl.textContent = `${mergedCount} Files`;
                    if (resultOutputSizeEl) resultOutputSizeEl.textContent = outputBytes ? formatBytes(outputBytes) : formatBytes(blob.size);

                    if (outputPanel) {
                        outputPanel.classList.add('active');
                        outputPanel.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    }
                    showToast('PDF files merged successfully!', 'check_circle');
                }, 400);

            } catch (err) {
                progressContainer.classList.remove('active');
                mergeBtn.disabled = false;
                showToast(err.message || 'Error occurred during merge process.', 'error');
            }
        });
    }

    // ==========================================
    // 6. Output Actions (Download, Preview, Reset)
    // ==========================================
    if (downloadMergedBtn) {
        downloadMergedBtn.addEventListener('click', () => {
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

    if (previewMergedBtn) {
        previewMergedBtn.addEventListener('click', () => {
            if (!currentResultUrl) return;
            window.open(currentResultUrl, '_blank');
        });
    }

    if (resetMergeBtn) {
        resetMergeBtn.addEventListener('click', () => {
            queue = [];
            renderQueue();
            if (outputPanel) outputPanel.classList.remove('active');
            if (outputFilenameInput) outputFilenameInput.value = 'merged_document.pdf';
            if (blankPageToggle) blankPageToggle.checked = false;
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // ==========================================
    // 7. FAQ Accordion Interaction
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
