/**
 * PDF to JPG Converter - Client Application Engine
 * High-performance, clean, modular event-driven frontend
 */

document.addEventListener('DOMContentLoaded', () => {
    // Application State
    let currentFile = null;

    // DOM Selectors
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const samplePdfBtn = document.getElementById('samplePdfBtn');
    const conversionStudio = document.getElementById('conversionStudio');
    const outputPanel = document.getElementById('outputPanel');

    // Document Information Elements
    const docTitle = document.getElementById('docTitle');
    const docMeta = document.getElementById('docMeta');
    const clearDocBtn = document.getElementById('clearDocBtn');

    // Conversion & Progress Controls
    const convertBtn = document.getElementById('convertBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');

    // Output Metrics & Download Controls
    const resultTotalPages = document.getElementById('resultTotalPages');
    const resultFormat = document.getElementById('resultFormat');
    const resultOutputSize = document.getElementById('resultOutputSize');
    const pagesPreviewGrid = document.getElementById('pagesPreviewGrid');
    const downloadPrimaryBtn = document.getElementById('downloadPrimaryBtn');
    const downloadBtnText = document.getElementById('downloadBtnText');
    const resetStudioBtn = document.getElementById('resetStudioBtn');

    // Theme Switcher Elements
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeIcon');
    const htmlElement = document.documentElement;

    // FAQ Elements
    const faqItems = document.querySelectorAll('.faq-item');

    /* =========================================================================
       1. THEME SWITCHER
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
            if (themeIcon) themeIcon.textContent = isDark ? 'light_mode' : 'dark_mode';
        });
    }

    /* =========================================================================
       2. FILE SELECTION & DRAG AND DROP HANDLERS
       ========================================================================= */
    if (dropzone && fileInput) {
        dropzone.addEventListener('click', (e) => {
            if (e.target.closest('#samplePdfBtn')) return;
            fileInput.click();
        });

        fileInput.addEventListener('change', (e) => {
            if (e.target.files && e.target.files.length > 0) {
                handleSelectedFile(e.target.files[0]);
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
                handleSelectedFile(dt.files[0]);
            }
        });
    }

    /* =========================================================================
       3. SAMPLE FILE LOADER
       ========================================================================= */
    if (samplePdfBtn) {
        samplePdfBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();

            try {
                samplePdfBtn.disabled = true;
                samplePdfBtn.innerHTML = `<span>⏳</span><span>Loading Sample...</span>`;

                const res = await fetch('/assets/sample_document.pdf');
                if (!res.ok) throw new Error('Sample document not found');
                const blob = await res.blob();
                const file = new File([blob], 'sample_document.pdf', {
                    type: 'application/pdf'
                });

                handleSelectedFile(file);
            } catch (err) {
                console.error('Failed to load sample:', err);
                alert('Could not load sample PDF file. Please select a local PDF document.');
            } finally {
                samplePdfBtn.disabled = false;
                samplePdfBtn.innerHTML = `<span>🚀</span><span>Try Sample PDF</span>`;
            }
        });
    }

    /* =========================================================================
       4. FILE VALIDATION & STUDIO SETUP
       ========================================================================= */
    function handleSelectedFile(file) {
        const ext = file.name.split('.').pop().toLowerCase();
        if (ext !== 'pdf') {
            alert('Please select a valid PDF document (.pdf).');
            return;
        }

        if (file.size > 100 * 1024 * 1024) {
            alert('File exceeds the 100MB maximum size limit.');
            return;
        }

        currentFile = file;

        // Populate doc information
        if (docTitle) docTitle.textContent = file.name;
        if (docMeta) docMeta.textContent = `${formatBytes(file.size)} • PDF Document`;

        // Switch to Studio UI
        dropzone.style.display = 'none';
        conversionStudio.style.display = 'block';
        outputPanel.style.display = 'none';

        // Reset progress bar
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        convertBtn.disabled = false;
    }

    /* =========================================================================
       5. CLEAR & RESET WORKSPACE
       ========================================================================= */
    if (clearDocBtn) {
        clearDocBtn.addEventListener('click', resetStudio);
    }

    if (resetStudioBtn) {
        resetStudioBtn.addEventListener('click', resetStudio);
    }

    function resetStudio() {
        currentFile = null;
        fileInput.value = '';

        dropzone.style.display = 'flex';
        conversionStudio.style.display = 'none';
        outputPanel.style.display = 'none';
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        convertBtn.disabled = false;
        if (pagesPreviewGrid) pagesPreviewGrid.innerHTML = '';
    }

    /* =========================================================================
       6. CONVERSION ACTION & REAL-TIME PROGRESS
       ========================================================================= */
    if (convertBtn) {
        convertBtn.addEventListener('click', async () => {
            if (!currentFile) {
                alert('Please upload a PDF file first.');
                return;
            }

            convertBtn.disabled = true;
            progressContainer.style.display = 'block';
            progressBarFill.style.width = '12%';
            progressStatusText.textContent = 'Parsing PDF document structure...';

            const formData = new FormData();
            formData.append('file', currentFile);

            // Progressive UX status updates
            const progressInterval = setInterval(() => {
                const currentW = parseFloat(progressBarFill.style.width) || 12;
                if (currentW < 85) {
                    const step = Math.random() * 15 + 5;
                    const nextW = Math.min(88, currentW + step);
                    progressBarFill.style.width = `${nextW}%`;

                    if (nextW > 35 && nextW <= 65) {
                        progressStatusText.textContent = 'Rasterizing vector geometry and text at high resolution...';
                    } else if (nextW > 65) {
                        progressStatusText.textContent = 'Generating high-fidelity JPG images and packaging...';
                    }
                }
            }, 300);

            try {
                const response = await fetch('/api/convert', {
                    method: 'POST',
                    body: formData
                });

                clearInterval(progressInterval);

                const data = await response.json();

                if (!response.ok || !data.success) {
                    throw new Error(data.error || 'Conversion failed.');
                }

                progressBarFill.style.width = '100%';
                progressStatusText.textContent = 'Rasterization complete! Preparing output preview...';

                setTimeout(() => {
                    displayConversionResults(data);
                }, 400);

            } catch (error) {
                clearInterval(progressInterval);
                console.error('Conversion Error:', error);
                alert(`Error: ${error.message || 'An unexpected conversion error occurred.'}`);
                progressContainer.style.display = 'none';
                convertBtn.disabled = false;
            }
        });
    }

    /* =========================================================================
       7. RESULT SUCCESS DISPLAY
       ========================================================================= */
    function displayConversionResults(data) {
        conversionStudio.style.display = 'none';
        outputPanel.style.display = 'block';

        if (resultTotalPages) resultTotalPages.textContent = data.total_pages;
        if (resultFormat) resultFormat.textContent = 'High-Res JPG';
        if (resultOutputSize) resultOutputSize.textContent = data.total_size_formatted;

        // Primary Download Button configuration
        if (downloadPrimaryBtn) {
            downloadPrimaryBtn.href = data.download_url;
            downloadPrimaryBtn.setAttribute('download', data.download_name);
        }

        if (downloadBtnText) {
            downloadBtnText.textContent = `Download All Images (ZIP • ${data.total_size_formatted})`;
        }

        // Render page preview cards
        if (pagesPreviewGrid && data.pages) {
            pagesPreviewGrid.innerHTML = '';
            data.pages.forEach(p => {
                const card = document.createElement('div');
                card.className = 'page-preview-card';
                card.innerHTML = `
                    <div class="page-img-wrap">
                        <img src="${p.preview_url}" alt="Page ${p.page_number} Preview" loading="lazy">
                    </div>
                    <div class="page-card-footer">
                        <div>
                            <span class="page-label">Page ${p.page_number}</span>
                            <span class="page-size-label">${p.size_formatted}</span>
                        </div>
                        <a href="${p.download_url}" download="${p.download_name}" class="btn-page-download" title="Download Page ${p.page_number} JPG">
                            <span class="material-symbols-outlined" style="font-size: 1.15rem;">download</span>
                        </a>
                    </div>
                `;
                pagesPreviewGrid.appendChild(card);
            });
        }
    }

    /* =========================================================================
       8. FAQ ACCORDION (All Closed by Default)
       ========================================================================= */
    faqItems.forEach(item => {
        const questionBtn = item.querySelector('.faq-question-btn') || item.querySelector('.faq-question');
        if (questionBtn) {
            questionBtn.addEventListener('click', () => {
                const isOpen = item.classList.contains('active');

                // Close other open accordions
                faqItems.forEach(other => {
                    if (other !== item) {
                        other.classList.remove('active');
                        const ans = other.querySelector('.faq-answer');
                        if (ans) ans.style.maxHeight = null;
                    }
                });

                // Toggle current item
                if (!isOpen) {
                    item.classList.add('active');
                    const answer = item.querySelector('.faq-answer');
                    if (answer) answer.style.maxHeight = `${answer.scrollHeight}px`;
                } else {
                    item.classList.remove('active');
                    const answer = item.querySelector('.faq-answer');
                    if (answer) answer.style.maxHeight = null;
                }
            });
        }
    });

    /* =========================================================================
       9. HELPER FUNCTIONS
       ========================================================================= */
    function formatBytes(bytes, decimals = 1) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }
});
