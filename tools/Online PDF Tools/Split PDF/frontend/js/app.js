/**
 * Split PDF Client Application Engine
 * Architecture: Clean, modular event-driven frontend
 */

document.addEventListener('DOMContentLoaded', () => {
    // State
    let currentFile = null;
    let fileToken = null;
    let originalFilename = 'document.pdf';
    let totalPages = 0;
    let pagesData = [];
    let selectedIndices = new Set();
    let currentMode = 'custom_selection'; // 'custom_selection', 'extract_all', 'split_chunks'
    let splitFileId = null;
    let splitDownloadFilename = 'document_split.pdf';

    // DOM Elements - Navigation & Theme
    const htmlElement = document.documentElement;
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeIcon');

    // Workspace & Dropzone
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const samplePdfBtn = document.getElementById('samplePdfBtn');
    const splitStudio = document.getElementById('splitStudio');
    const outputPanel = document.getElementById('outputPanel');

    // Document Status Info
    const docTitle = document.getElementById('docTitle');
    const docMeta = document.getElementById('docMeta');
    const clearDocBtn = document.getElementById('clearDocBtn');

    // Selection Controls
    const selectionCounterText = document.getElementById('selectionCounterText');
    const selectAllBtn = document.getElementById('selectAllBtn');
    const deselectAllBtn = document.getElementById('deselectAllBtn');
    const invertSelectionBtn = document.getElementById('invertSelectionBtn');
    const rangeInput = document.getElementById('rangeInput');
    const applyRangeBtn = document.getElementById('applyRangeBtn');
    const mergeOptionCheckbox = document.getElementById('mergeOptionCheckbox');
    const pagesGrid = document.getElementById('pagesGrid');

    // Split Action & Progress
    const splitBtn = document.getElementById('splitBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');

    // Result Panel
    const resultPagesCount = document.getElementById('resultPagesCount');
    const resultFormat = document.getElementById('resultFormat');
    const resultOutputSize = document.getElementById('resultOutputSize');
    const downloadResultBtn = document.getElementById('downloadResultBtn');
    const resetStudioBtn = document.getElementById('resetStudioBtn');

    // FAQs
    const faqItems = document.querySelectorAll('.faq-item');

    /* =========================================================================
       1. THEME INITIALIZATION & TOGGLE
       ========================================================================= */
    const savedTheme = localStorage.getItem('toolverse_theme') || 'light';
    if (savedTheme === 'dark') {
        htmlElement.classList.add('dark');
        if (themeIcon) themeIcon.textContent = 'light_mode';
    } else {
        htmlElement.classList.remove('dark');
        if (themeIcon) themeIcon.textContent = 'dark_mode';
    }

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const isDark = htmlElement.classList.toggle('dark');
            localStorage.setItem('toolverse_theme', isDark ? 'dark' : 'light');
            if (themeIcon) {
                themeIcon.textContent = isDark ? 'light_mode' : 'dark_mode';
            }
        });
    }

    /* =========================================================================
       2. FILE SELECTION & DRAG-AND-DROP
       ========================================================================= */
    if (dropzone && fileInput) {
        dropzone.addEventListener('click', (e) => {
            if (e.target.closest('#samplePdfBtn')) return;
            fileInput.click();
        });

        fileInput.addEventListener('change', () => {
            if (fileInput.files && fileInput.files.length > 0) {
                processUploadedFile(fileInput.files[0]);
            }
        });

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
            const dt = e.dataTransfer;
            if (dt.files && dt.files.length > 0) {
                processUploadedFile(dt.files[0]);
            }
        });
    }

    /* =========================================================================
       3. SAMPLE FILE BUTTON
       ========================================================================= */
    if (samplePdfBtn) {
        samplePdfBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();

            try {
                samplePdfBtn.disabled = true;
                samplePdfBtn.innerHTML = `<span>⏳</span><span>Loading Sample...</span>`;

                const res = await fetch('/assets/sample_document.pdf');
                if (!res.ok) throw new Error('Sample document could not be loaded.');
                const blob = await res.blob();
                const file = new File([blob], 'sample_document.pdf', { type: 'application/pdf' });

                processUploadedFile(file);
            } catch (err) {
                console.error('Failed to load sample:', err);
                alert('Could not load sample PDF. Please select a local PDF file.');
            } finally {
                samplePdfBtn.disabled = false;
                samplePdfBtn.innerHTML = `<span>🚀</span><span>Try Sample PDF</span>`;
            }
        });
    }

    /* =========================================================================
       4. PROCESS & RENDER UPLOADED PDF
       ========================================================================= */
    async function processUploadedFile(file) {
        if (!file.name.toLowerCase().endsWith('.pdf')) {
            alert('Please select a valid PDF file.');
            return;
        }

        if (file.size > 100 * 1024 * 1024) {
            alert('File exceeds the 100MB limit.');
            return;
        }

        currentFile = file;
        originalFilename = file.name;

        // Show studio & loading skeleton
        dropzone.style.display = 'flex';
        splitStudio.style.display = 'block';
        outputPanel.style.display = 'none';

        if (docTitle) docTitle.textContent = file.name;
        if (docMeta) docMeta.textContent = `${formatBytes(file.size)} • Loading pages...`;

        pagesGrid.innerHTML = `
            <div style="grid-column: 1 / -1; text-align: center; padding: 3rem 1rem; color: var(--text-muted);">
                <div class="material-symbols-outlined" style="font-size: 2.5rem; animation: spin 1s infinite linear; color: var(--accent-indigo);">progress_activity</div>
                <div style="margin-top: 0.75rem; font-weight: 600;">Analyzing pages and generating visual previews...</div>
            </div>
        `;

        splitBtn.disabled = true;

        try {
            const formData = new FormData();
            formData.append('file', file);

            const res = await fetch('/api/upload-and-render', {
                method: 'POST',
                body: formData
            });

            const data = await res.json();
            if (!res.ok || !data.success) {
                throw new Error(data.error || 'Failed to render PDF.');
            }

            fileToken = data.file_token;
            totalPages = data.total_pages;
            pagesData = data.pages || [];

            if (docMeta) docMeta.textContent = `${data.file_size_formatted || formatBytes(file.size)} • ${totalPages} Pages`;

            // Initial selection: select all pages
            selectedIndices = new Set();
            for (let i = 0; i < totalPages; i++) {
                selectedIndices.add(i);
            }

            renderPagesGrid();
            updateSelectionState();
            splitBtn.disabled = false;
        } catch (err) {
            console.error('Error processing PDF:', err);
            pagesGrid.innerHTML = `
                <div style="grid-column: 1 / -1; text-align: center; padding: 2.5rem 1rem; color: #EF4444;">
                    <span class="material-symbols-outlined" style="font-size: 2rem;">error</span>
                    <p style="margin-top: 0.5rem; font-weight: 600;">${err.message || 'Could not process PDF.'}</p>
                </div>
            `;
            splitBtn.disabled = true;
        }
    }

    /* =========================================================================
       5. RENDER PAGES GRID
       ========================================================================= */
    function renderPagesGrid() {
        pagesGrid.innerHTML = '';

        pagesData.forEach((pageInfo) => {
            const idx = pageInfo.page_index;
            const isSelected = selectedIndices.has(idx);

            const card = document.createElement('div');
            card.className = `page-thumb-card ${isSelected ? 'selected' : ''}`;
            card.dataset.index = idx;

            card.innerHTML = `
                <div class="page-thumb-header">
                    <span class="page-pill-num">Page ${pageInfo.page_number}</span>
                    <div class="page-check-box">
                        <span class="material-symbols-outlined" style="font-size: 0.95rem; font-weight: 700;">${isSelected ? 'check' : ''}</span>
                    </div>
                </div>
                <div class="page-thumb-body">
                    ${pageInfo.thumbnail_url 
                        ? `<img src="${pageInfo.thumbnail_url}" alt="Page ${pageInfo.page_number} Preview" loading="lazy">`
                        : `<div style="font-size: 0.85rem; color: var(--text-muted); font-weight: 600;">Page ${pageInfo.page_number}</div>`
                    }
                </div>
            `;

            card.addEventListener('click', () => {
                togglePageSelection(idx);
            });

            pagesGrid.appendChild(card);
        });
    }

    function togglePageSelection(idx) {
        if (selectedIndices.has(idx)) {
            selectedIndices.delete(idx);
        } else {
            selectedIndices.add(idx);
        }
        updateCardVisualState(idx);
        updateSelectionState();
    }

    function updateCardVisualState(idx) {
        const card = pagesGrid.querySelector(`.page-thumb-card[data-index="${idx}"]`);
        if (!card) return;

        const isSelected = selectedIndices.has(idx);
        if (isSelected) {
            card.classList.add('selected');
            card.querySelector('.page-check-box').innerHTML = `<span class="material-symbols-outlined" style="font-size: 0.95rem; font-weight: 700;">check</span>`;
        } else {
            card.classList.remove('selected');
            card.querySelector('.page-check-box').innerHTML = '';
        }
    }

    function updateSelectionState() {
        const count = selectedIndices.size;
        if (selectionCounterText) {
            selectionCounterText.textContent = `Selected: ${count} of ${totalPages} pages`;
        }

        // Generate range text representation
        if (rangeInput) {
            rangeInput.value = indicesToRangeString(selectedIndices);
        }

        // Enable or disable split button based on selection if in custom mode
        if (currentMode === 'custom_selection') {
            splitBtn.disabled = count === 0;
            if (count === 0) {
                splitBtn.textContent = 'Select at least 1 page';
            } else {
                splitBtn.innerHTML = `<span class="material-symbols-outlined">call_split</span><span>Split PDF Document</span>`;
            }
        }
    }

    function indicesToRangeString(indicesSet) {
        if (indicesSet.size === 0) return '';
        const sorted = Array.from(indicesSet).map(i => i + 1).sort((a, b) => a - b);
        const ranges = [];
        let start = sorted[0];
        let prev = sorted[0];

        for (let i = 1; i < sorted.length; i++) {
            const current = sorted[i];
            if (current === prev + 1) {
                prev = current;
            } else {
                ranges.push(start === prev ? `${start}` : `${start}-${prev}`);
                start = current;
                prev = current;
            }
        }
        ranges.push(start === prev ? `${start}` : `${start}-${prev}`);
        return ranges.join(', ');
    }

    function rangeStringToIndices(str, maxPages) {
        const result = new Set();
        if (!str || !str.trim()) return result;

        const parts = str.split(',');
        for (const part of parts) {
            const clean = part.trim();
            if (!clean) continue;

            if (clean.includes('-')) {
                const [s, e] = clean.split('-').map(x => parseInt(x.trim(), 10));
                if (!isNaN(s) && !isNaN(e)) {
                    const start = Math.min(s, e);
                    const end = Math.max(s, e);
                    for (let p = start; p <= end; p++) {
                        if (p >= 1 && p <= maxPages) {
                            result.add(p - 1);
                        }
                    }
                }
            } else {
                const p = parseInt(clean, 10);
                if (!isNaN(p) && p >= 1 && p <= maxPages) {
                    result.add(p - 1);
                }
            }
        }
        return result;
    }

    /* =========================================================================
       6. SELECTION TOOLBAR BUTTONS
       ========================================================================= */
    if (selectAllBtn) {
        selectAllBtn.addEventListener('click', () => {
            for (let i = 0; i < totalPages; i++) selectedIndices.add(i);
            renderPagesGrid();
            updateSelectionState();
        });
    }

    if (deselectAllBtn) {
        deselectAllBtn.addEventListener('click', () => {
            selectedIndices.clear();
            renderPagesGrid();
            updateSelectionState();
        });
    }

    if (invertSelectionBtn) {
        invertSelectionBtn.addEventListener('click', () => {
            const inverted = new Set();
            for (let i = 0; i < totalPages; i++) {
                if (!selectedIndices.has(i)) inverted.add(i);
            }
            selectedIndices = inverted;
            renderPagesGrid();
            updateSelectionState();
        });
    }

    if (applyRangeBtn && rangeInput) {
        applyRangeBtn.addEventListener('click', () => {
            const newIndices = rangeStringToIndices(rangeInput.value, totalPages);
            selectedIndices = newIndices;
            renderPagesGrid();
            updateSelectionState();
        });

        rangeInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                applyRangeBtn.click();
            }
        });
    }

    /* =========================================================================
       7. EXECUTE SPLIT ACTION
       ========================================================================= */
    if (splitBtn) {
        splitBtn.addEventListener('click', async () => {
            if (!fileToken && !currentFile) {
                alert('Please upload a PDF file first.');
                return;
            }

            if (selectedIndices.size === 0) {
                alert('Please select at least 1 page to split or extract.');
                return;
            }

            splitBtn.disabled = true;
            progressContainer.style.display = 'block';
            progressBarFill.style.width = '15%';
            progressStatusText.textContent = 'Preparing document partition instructions...';

            const progressInterval = setInterval(() => {
                const currentWidth = parseFloat(progressBarFill.style.width) || 15;
                if (currentWidth < 50) {
                    progressBarFill.style.width = `${currentWidth + 12}%`;
                    progressStatusText.textContent = 'Extracting high-resolution page streams...';
                } else if (currentWidth < 88) {
                    progressBarFill.style.width = `${currentWidth + 6}%`;
                    progressStatusText.textContent = 'Assembling output archives and page bounds...';
                }
            }, 250);

            try {
                const formData = new FormData();
                if (fileToken) formData.append('file_token', fileToken);
                formData.append('original_filename', originalFilename);
                formData.append('mode', 'custom_selection');

                const sortedIndices = Array.from(selectedIndices).sort((a, b) => a - b);
                formData.append('selected_pages', JSON.stringify(sortedIndices));
                formData.append('merge_into_single', mergeOptionCheckbox.checked ? 'true' : 'false');

                const response = await fetch('/api/split', {
                    method: 'POST',
                    body: formData
                });

                clearInterval(progressInterval);
                const data = await response.json();

                if (!response.ok || !data.success) {
                    throw new Error(data.error || 'Splitting failed.');
                }

                progressBarFill.style.width = '100%';
                progressStatusText.textContent = 'Document successfully split!';

                splitFileId = data.file_id;
                splitDownloadFilename = data.download_filename;

                // Update result cards
                if (resultPagesCount) resultPagesCount.textContent = data.pages_processed || 0;
                if (resultFormat) resultFormat.textContent = data.result_type.toUpperCase();
                if (resultOutputSize) resultOutputSize.textContent = data.output_size_formatted || formatBytes(data.output_size_bytes);

                setTimeout(() => {
                    splitStudio.style.display = 'none';
                    outputPanel.style.display = 'block';
                    outputPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                }, 350);

            } catch (err) {
                clearInterval(progressInterval);
                console.error('Split Error:', err);
                alert(err.message || 'An error occurred during splitting.');
                splitBtn.disabled = false;
                progressContainer.style.display = 'none';
            }
        });
    }

    /* =========================================================================
       8. DOWNLOAD ACTION
       ========================================================================= */
    if (downloadResultBtn) {
        downloadResultBtn.addEventListener('click', () => {
            if (!splitFileId) {
                alert('No split files ready for download.');
                return;
            }

            const downloadUrl = `/api/download/${encodeURIComponent(splitFileId)}?filename=${encodeURIComponent(splitDownloadFilename)}`;
            const link = document.createElement('a');
            link.href = downloadUrl;
            link.download = splitDownloadFilename;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        });
    }

    /* =========================================================================
       9. RESET & CLEAR WORKSPACE
       ========================================================================= */
    if (clearDocBtn) clearDocBtn.addEventListener('click', resetStudio);
    if (resetStudioBtn) resetStudioBtn.addEventListener('click', resetStudio);

    function resetStudio() {
        currentFile = null;
        fileToken = null;
        splitFileId = null;
        totalPages = 0;
        pagesData = [];
        selectedIndices.clear();
        fileInput.value = '';

        dropzone.style.display = 'flex';
        splitStudio.style.display = 'none';
        outputPanel.style.display = 'none';
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        splitBtn.disabled = false;
    }

    /* =========================================================================
       11. FAQ ACCORDION
       ========================================================================= */
    faqItems.forEach(item => {
        const btn = item.querySelector('.faq-question-btn');
        if (btn) {
            btn.addEventListener('click', () => {
                const isOpen = item.classList.contains('active');
                faqItems.forEach(other => other.classList.remove('active'));
                if (!isOpen) {
                    item.classList.add('active');
                }
            });
        }
    });

    /* =========================================================================
       UTILITY: Byte Formatter
       ========================================================================= */
    function formatBytes(bytes) {
        if (!bytes || bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    }
});
