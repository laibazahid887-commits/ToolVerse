/**
 * ToolVerse PDF To Word Client Application
 * Unified architecture matching Merge PDF workspace layout and event models.
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. DOM Element Cache
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const conversionStudio = document.getElementById('conversionStudio');
    const docTitle = document.getElementById('docTitle');
    const docMeta = document.getElementById('docMeta');
    const clearDocBtn = document.getElementById('clearDocBtn');

    // Trigger & Progress
    const convertBtn = document.getElementById('convertBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');

    // Result Panel
    const outputPanel = document.getElementById('outputPanel');
    const resultTotalPages = document.getElementById('resultTotalPages');
    const resultFormat = document.getElementById('resultFormat');
    const resultOutputSize = document.getElementById('resultOutputSize');
    const downloadDocxBtn = document.getElementById('downloadDocxBtn');
    const resetStudioBtn = document.getElementById('resetStudioBtn');

    // Theme & Navigation
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeIcon');
    const toastContainer = document.getElementById('toastContainer');
    const faqItems = document.querySelectorAll('.faq-item');

    // Internal State
    let currentFile = null;
    let filePageCount = 0;
    let generatedBlob = null;
    let generatedBlobUrl = null;
    let downloadFileName = 'converted_document.docx';

    // =========================================================================
    // 2. Toast Notifications
    // =========================================================================
    const showToast = (message, type = 'info') => {
        if (!toastContainer) return;
        const toast = document.createElement('div');
        toast.className = `toast-message ${type}`;

        const iconName = type === 'error' ? 'error' : (type === 'success' ? 'check_circle' : 'info');
        toast.innerHTML = `
            <span class="material-symbols-outlined" style="font-size: 1.25rem;">${iconName}</span>
            <span>${message}</span>
        `;
        toastContainer.appendChild(toast);

        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(10px)';
            toast.style.transition = 'all 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, 4000);
    };

    // =========================================================================
    // 3. Theme Toggle (Sync with tv_theme)
    // =========================================================================
    const updateThemeIcon = () => {
        const isDark = document.documentElement.classList.contains('dark');
        if (themeIcon) {
            themeIcon.textContent = isDark ? 'light_mode' : 'dark_mode';
        }
    };

    // Theme toggling handled globally by ToolVerse platform navbar);
    }
    updateThemeIcon();

    // =========================================================================
    // 4. Dropzone & File Selection
    // =========================================================================
    const formatBytes = (bytes, decimals = 1) => {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    };

    const handleFile = async (file) => {
        if (!file) return;

        if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
            showToast('Please upload a valid PDF document.', 'error');
            return;
        }

        const formData = new FormData();
        formData.append('file', file);

        try {
            const res = await fetch('/api/inspect', {
                method: 'POST',
                body: formData
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.error || 'Failed to inspect document.');
            }

            if (data.is_encrypted) {
                showToast('This document is password-protected. Please unlock it before converting.', 'error');
                if (fileInput) fileInput.value = '';
                return;
            }

            currentFile = file;
            filePageCount = data.page_count;

            // Automatically prepare Word filename (.docx)
            const baseName = file.name.substring(0, file.name.lastIndexOf('.')) || file.name;
            downloadFileName = `${baseName}.docx`;

            // Populate file status
            docTitle.textContent = file.name;
            docMeta.textContent = `${data.page_count} ${data.page_count === 1 ? 'Page' : 'Pages'} • ${formatBytes(file.size)}`;

            // Transition views
            dropzone.style.display = 'none';
            outputPanel.classList.remove('active');
            outputPanel.style.display = 'none';
            conversionStudio.style.display = 'block';
            conversionStudio.classList.add('active');

        } catch (err) {
            showToast(err.message || 'Error loading document. Please try again.', 'error');
            if (fileInput) fileInput.value = '';
        }
    };

    if (dropzone) {
        dropzone.addEventListener('click', () => {
            if (fileInput) fileInput.click();
        });

        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropzone.classList.add('dragover');
        });

        dropzone.addEventListener('dragleave', () => {
            dropzone.classList.remove('dragover');
        });

        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.classList.remove('dragover');
            if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
                handleFile(e.dataTransfer.files[0]);
            }
        });
    }

    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            if (e.target.files && e.target.files.length > 0) {
                handleFile(e.target.files[0]);
            }
        });
    }

    const samplePdfBtn = document.getElementById('samplePdfBtn');
    if (samplePdfBtn) {
        samplePdfBtn.addEventListener('click', async (e) => {
            e.stopPropagation();
            try {
                showToast('Loading sample document...', 'info');
                const res = await fetch('/assets/sample_document.pdf');
                if (!res.ok) throw new Error('Could not load sample PDF.');
                const blob = await res.blob();
                const sampleFile = new File([blob], 'Quarterly_Report_Sample.pdf', { type: 'application/pdf' });
                handleFile(sampleFile);
            } catch (err) {
                showToast('Unable to load sample PDF: ' + err.message, 'error');
            }
        });
    }

    if (clearDocBtn) {
        clearDocBtn.addEventListener('click', () => {
            resetAll();
        });
    }

    // =========================================================================
    // 5. Convert Document & Direct Download
    // =========================================================================
    const triggerDownload = (blobUrl, filename) => {
        const a = document.createElement('a');
        a.href = blobUrl;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
    };

    if (convertBtn) {
        convertBtn.addEventListener('click', async () => {
            if (!currentFile) return;

            convertBtn.disabled = true;
            progressContainer.classList.add('active');
            progressBarFill.style.width = '25%';
            progressStatusText.textContent = 'Analyzing document typography and paragraphs...';

            const progressTimer1 = setTimeout(() => {
                progressBarFill.style.width = '60%';
                progressStatusText.textContent = 'Extracting tabular data and layout structures...';
            }, 500);

            const progressTimer2 = setTimeout(() => {
                progressBarFill.style.width = '88%';
                progressStatusText.textContent = 'Generating editable Word document (.docx)...';
            }, 1000);

            const formData = new FormData();
            formData.append('file', currentFile);
            formData.append('output_filename', downloadFileName);

            try {
                const res = await fetch('/api/convert', {
                    method: 'POST',
                    body: formData
                });

                clearTimeout(progressTimer1);
                clearTimeout(progressTimer2);

                if (!res.ok) {
                    const errData = await res.json().catch(() => ({}));
                    throw new Error(errData.error || 'Failed to convert document.');
                }

                generatedBlob = await res.blob();
                progressBarFill.style.width = '100%';
                progressStatusText.textContent = 'Conversion complete! Downloading Word file...';

                setTimeout(() => {
                    progressContainer.classList.remove('active');
                    progressBarFill.style.width = '0%';
                    convertBtn.disabled = false;

                    // Transition to Output Panel
                    conversionStudio.style.display = 'none';
                    conversionStudio.classList.remove('active');

                    outputPanel.style.display = 'block';
                    outputPanel.classList.add('active');

                    if (generatedBlobUrl) {
                        URL.revokeObjectURL(generatedBlobUrl);
                    }
                    generatedBlobUrl = URL.createObjectURL(generatedBlob);

                    // Update Metrics
                    resultTotalPages.textContent = filePageCount || '1';
                    resultFormat.textContent = 'Word (.docx)';
                    resultOutputSize.textContent = formatBytes(generatedBlob.size);

                    // Direct Automatic Download into browser
                    triggerDownload(generatedBlobUrl, downloadFileName);

                    showToast('Word document downloaded successfully!', 'success');
                }, 400);

            } catch (err) {
                clearTimeout(progressTimer1);
                clearTimeout(progressTimer2);
                progressContainer.classList.remove('active');
                progressBarFill.style.width = '0%';
                convertBtn.disabled = false;
                showToast(err.message || 'Error during conversion. Please try again.', 'error');
            }
        });
    }

    // =========================================================================
    // 6. Result Actions (Manual Download & Reset)
    // =========================================================================
    if (downloadDocxBtn) {
        downloadDocxBtn.addEventListener('click', () => {
            if (!generatedBlobUrl) return;
            triggerDownload(generatedBlobUrl, downloadFileName);
        });
    }

    const resetAll = () => {
        currentFile = null;
        filePageCount = 0;
        if (fileInput) fileInput.value = '';

        if (generatedBlobUrl) {
            URL.revokeObjectURL(generatedBlobUrl);
            generatedBlobUrl = null;
        }
        generatedBlob = null;

        outputPanel.style.display = 'none';
        outputPanel.classList.remove('active');
        conversionStudio.style.display = 'none';
        conversionStudio.classList.remove('active');

        dropzone.style.display = 'block';
    };

    if (resetStudioBtn) {
        resetStudioBtn.addEventListener('click', resetAll);
    }

    // =========================================================================
    // 7. FAQ Accordion
    // =========================================================================
    faqItems.forEach(item => {
        const btn = item.querySelector('.faq-question-btn');
        if (btn) {
            btn.addEventListener('click', () => {
                const isActive = item.classList.contains('active');
                faqItems.forEach(i => i.classList.remove('active'));
                if (!isActive) {
                    item.classList.add('active');
                }
            });
        }
    });
});
