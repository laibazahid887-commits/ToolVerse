/**
 * Word to PDF Converter - Client Application Engine
 * Architecture: Clean, modular event-driven frontend
 */

document.addEventListener('DOMContentLoaded', () => {
    // State
    let currentFile = null;
    let selectedPageSize = 'letter';
    let convertedFileId = null;
    let convertedDownloadName = 'document.pdf';

    // DOM Elements
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const sampleDocxBtn = document.getElementById('sampleDocxBtn');
    const conversionStudio = document.getElementById('conversionStudio');
    const outputPanel = document.getElementById('outputPanel');

    // Document Info
    const docTitle = document.getElementById('docTitle');
    const docMeta = document.getElementById('docMeta');
    const clearDocBtn = document.getElementById('clearDocBtn');

    // Options
    const sizeLetterBtn = document.getElementById('sizeLetterBtn');
    const sizeA4Btn = document.getElementById('sizeA4Btn');
    const outputFilenameInput = document.getElementById('outputFilenameInput');

    // Conversion & Progress
    const convertBtn = document.getElementById('convertBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');

    // Output Metrics
    const resultTotalPages = document.getElementById('resultTotalPages');
    const resultFormat = document.getElementById('resultFormat');
    const resultOutputSize = document.getElementById('resultOutputSize');
    const downloadPdfBtn = document.getElementById('downloadPdfBtn');
    const resetStudioBtn = document.getElementById('resetStudioBtn');

    // Theme Toggle
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeIcon');
    const htmlElement = document.documentElement;

    // FAQ Accordion
    const faqItems = document.querySelectorAll('.faq-item');

    /* =========================================================================
       1. THEME TOGGLE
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
       2. FILE SELECTION & DRAG & DROP
       ========================================================================= */
    if (dropzone && fileInput) {
        dropzone.addEventListener('click', (e) => {
            // Prevent file dialog when clicking on the sample button inside dropzone
            if (e.target.closest('#sampleDocxBtn')) return;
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
       3. SAMPLE FILE BUTTON
       ========================================================================= */
    if (sampleDocxBtn) {
        sampleDocxBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();

            try {
                sampleDocxBtn.disabled = true;
                sampleDocxBtn.innerHTML = `<span>⏳</span><span>Loading Sample...</span>`;

                const res = await fetch('/assets/sample_document.docx');
                if (!res.ok) throw new Error('Sample document not found');
                const blob = await res.blob();
                const file = new File([blob], 'sample_document.docx', {
                    type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                });

                handleSelectedFile(file);
            } catch (err) {
                console.error('Failed to load sample:', err);
                alert('Could not load sample Word file. Please select a local Word document.');
            } finally {
                sampleDocxBtn.disabled = false;
                sampleDocxBtn.innerHTML = `<span>🚀</span><span>Try Sample Word Document</span>`;
            }
        });
    }

    /* =========================================================================
       4. FILE PROCESSING & STUDIO SETUP
       ========================================================================= */
    function handleSelectedFile(file) {
        const ext = file.name.split('.').pop().toLowerCase();
        if (ext !== 'docx' && ext !== 'doc') {
            alert('Please select a valid Word document (.docx or .doc).');
            return;
        }

        if (file.size > 50 * 1024 * 1024) {
            alert('File exceeds the 50MB maximum size limit.');
            return;
        }

        currentFile = file;

        // Populate doc info
        if (docTitle) docTitle.textContent = file.name;
        if (docMeta) docMeta.textContent = `${formatBytes(file.size)} • Word Document`;

        // Output filename placeholder
        const baseName = file.name.substring(0, file.name.lastIndexOf('.')) || 'converted';
        if (outputFilenameInput) {
            outputFilenameInput.value = `${baseName}.pdf`;
        }

        // Switch to Studio UI
        dropzone.style.display = 'none';
        conversionStudio.style.display = 'block';
        outputPanel.style.display = 'none';

        // Reset progress
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        convertBtn.disabled = false;
    }

    /* =========================================================================
       5. CLEAR & RESET
       ========================================================================= */
    if (clearDocBtn) {
        clearDocBtn.addEventListener('click', resetStudio);
    }

    if (resetStudioBtn) {
        resetStudioBtn.addEventListener('click', resetStudio);
    }

    function resetStudio() {
        currentFile = null;
        convertedFileId = null;
        convertedDownloadName = 'document.pdf';
        fileInput.value = '';

        dropzone.style.display = 'flex';
        conversionStudio.style.display = 'none';
        outputPanel.style.display = 'none';
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        convertBtn.disabled = false;
    }

    /* =========================================================================
       6. PAGE SIZE SELECTION
       ========================================================================= */
    if (sizeLetterBtn && sizeA4Btn) {
        sizeLetterBtn.addEventListener('click', () => {
            selectedPageSize = 'letter';
            sizeLetterBtn.classList.add('active');
            sizeLetterBtn.style.border = '1.5px solid var(--accent-indigo)';
            sizeLetterBtn.style.background = 'rgba(99, 102, 241, 0.08)';
            sizeLetterBtn.style.color = 'var(--accent-indigo)';

            sizeA4Btn.classList.remove('active');
            sizeA4Btn.style.border = '1px solid var(--border-color)';
            sizeA4Btn.style.background = 'var(--bg-surface)';
            sizeA4Btn.style.color = 'var(--text-secondary)';
        });

        sizeA4Btn.addEventListener('click', () => {
            selectedPageSize = 'a4';
            sizeA4Btn.classList.add('active');
            sizeA4Btn.style.border = '1.5px solid var(--accent-indigo)';
            sizeA4Btn.style.background = 'rgba(99, 102, 241, 0.08)';
            sizeA4Btn.style.color = 'var(--accent-indigo)';

            sizeLetterBtn.classList.remove('active');
            sizeLetterBtn.style.border = '1px solid var(--border-color)';
            sizeLetterBtn.style.background = 'var(--bg-surface)';
            sizeLetterBtn.style.color = 'var(--text-secondary)';
        });
    }

    /* =========================================================================
       7. CONVERT ACTION & REAL-TIME PROGRESS
       ========================================================================= */
    if (convertBtn) {
        convertBtn.addEventListener('click', async () => {
            if (!currentFile) {
                alert('Please upload a Word file first.');
                return;
            }

            convertBtn.disabled = true;
            progressContainer.style.display = 'block';
            progressBarFill.style.width = '10%';
            progressStatusText.textContent = 'Parsing Word document structure...';

            const formData = new FormData();
            formData.append('file', currentFile);
            formData.append('page_size', selectedPageSize);

            const customName = outputFilenameInput ? outputFilenameInput.value.trim() : '';
            if (customName) {
                formData.append('output_filename', customName);
            }

            // Simulated progress steps for smooth UX
            const progressInterval = setInterval(() => {
                const currentWidth = parseFloat(progressBarFill.style.width) || 10;
                if (currentWidth < 45) {
                    progressBarFill.style.width = `${currentWidth + 12}%`;
                    progressStatusText.textContent = 'Preserving font hierarchy and table layouts...';
                } else if (currentWidth < 85) {
                    progressBarFill.style.width = `${currentWidth + 8}%`;
                    progressStatusText.textContent = 'Generating high-resolution standardized PDF document...';
                }
            }, 250);

            try {
                const response = await fetch('/api/convert', {
                    method: 'POST',
                    body: formData
                });

                clearInterval(progressInterval);

                const data = await response.json();

                if (!response.ok || !data.success) {
                    throw new Error(data.error || 'Conversion failed. Please try again.');
                }

                progressBarFill.style.width = '100%';
                progressStatusText.textContent = 'Document successfully converted!';

                convertedFileId = data.file_id;
                convertedDownloadName = data.download_name || 'document.pdf';

                // Display results
                if (resultTotalPages) resultTotalPages.textContent = data.pages_converted || 1;
                if (resultFormat) resultFormat.textContent = 'PDF (.pdf)';
                if (resultOutputSize) resultOutputSize.textContent = data.output_size_formatted || formatBytes(data.output_size_bytes);

                setTimeout(() => {
                    conversionStudio.style.display = 'none';
                    outputPanel.style.display = 'block';
                }, 350);

            } catch (err) {
                clearInterval(progressInterval);
                console.error('Conversion Error:', err);
                alert(err.message || 'An error occurred during conversion.');
                convertBtn.disabled = false;
                progressContainer.style.display = 'none';
            }
        });
    }

    /* =========================================================================
       8. DOWNLOAD ACTION
       ========================================================================= */
    if (downloadPdfBtn) {
        downloadPdfBtn.addEventListener('click', () => {
            if (!convertedFileId) {
                alert('No converted file found.');
                return;
            }

            const downloadUrl = `/api/download/${encodeURIComponent(convertedFileId)}?filename=${encodeURIComponent(convertedDownloadName)}`;
            const link = document.createElement('a');
            link.href = downloadUrl;
            link.download = convertedDownloadName;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        });
    }

    /* =========================================================================
       9. FAQ ACCORDION TOGGLES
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
       10. UTILITY: FORMAT BYTES
       ========================================================================= */
    function formatBytes(bytes) {
        if (!bytes || bytes === 0) return '0 KB';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    }
});
