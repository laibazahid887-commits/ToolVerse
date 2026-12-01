/**
 * Compress PDF to 150KB - Client Application Engine
 * Architecture: Clean, modular event-driven frontend
 */

document.addEventListener('DOMContentLoaded', () => {
    // State
    let currentFile = null;
    let compressedFileId = null;
    let compressedDownloadName = 'document_150kb.pdf';

    // DOM Elements
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const samplePdfBtn = document.getElementById('samplePdfBtn');
    const conversionStudio = document.getElementById('conversionStudio');
    const outputPanel = document.getElementById('outputPanel');

    // Document Info
    const docTitle = document.getElementById('docTitle');
    const docMeta = document.getElementById('docMeta');
    const clearDocBtn = document.getElementById('clearDocBtn');

    // Action & Progress
    const compressBtn = document.getElementById('compressBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');

    // Output Metrics
    const resultStatusHeading = document.getElementById('resultStatusHeading');
    const resultStatusSub = document.getElementById('resultStatusSub');
    const resultOriginalSize = document.getElementById('resultOriginalSize');
    const resultCompressedSize = document.getElementById('resultCompressedSize');
    const resultSavedPercent = document.getElementById('resultSavedPercent');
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
                if (!res.ok) throw new Error('Sample document not found');
                const blob = await res.blob();
                const file = new File([blob], 'sample_document.pdf', {
                    type: 'application/pdf'
                });

                handleSelectedFile(file);
            } catch (err) {
                console.error('Failed to load sample:', err);
                alert('Could not load sample PDF. Please select a local PDF document.');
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

        // Switch to Studio UI (dropzone stays visible!)
        dropzone.style.display = 'flex';
        conversionStudio.style.display = 'block';
        outputPanel.style.display = 'none';

        // Reset progress bar
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        compressBtn.disabled = false;

        // Smooth scroll to options
        setTimeout(() => {
            conversionStudio.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }, 100);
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
        compressedFileId = null;
        compressedDownloadName = 'document_150kb.pdf';
        fileInput.value = '';

        dropzone.style.display = 'flex';
        conversionStudio.style.display = 'none';
        outputPanel.style.display = 'none';
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        compressBtn.disabled = false;
    }

    /* =========================================================================
       6. COMPRESS ACTION & PROGRESS ANIMATION
       ========================================================================= */
    if (compressBtn) {
        compressBtn.addEventListener('click', async () => {
            if (!currentFile) {
                alert('Please upload a PDF document first.');
                return;
            }

            compressBtn.disabled = true;
            progressContainer.style.display = 'block';
            progressBarFill.style.width = '15%';
            progressStatusText.textContent = 'Inspecting embedded objects and image streams...';

            const formData = new FormData();
            formData.append('file', currentFile);

            const progressInterval = setInterval(() => {
                const currentWidth = parseFloat(progressBarFill.style.width) || 15;
                if (currentWidth < 50) {
                    progressBarFill.style.width = `${currentWidth + 12}%`;
                    progressStatusText.textContent = 'Applying adaptive downsampling for 150KB target...';
                } else if (currentWidth < 88) {
                    progressBarFill.style.width = `${currentWidth + 8}%`;
                    progressStatusText.textContent = 'Deflating stream tables and compacting structures...';
                }
            }, 250);

            try {
                const response = await fetch('/api/compress', {
                    method: 'POST',
                    body: formData
                });

                clearInterval(progressInterval);

                const data = await response.json();

                if (!response.ok || !data.success) {
                    throw new Error(data.error || 'Compression failed. Please try again.');
                }

                progressBarFill.style.width = '100%';
                progressStatusText.textContent = 'Document successfully optimized!';

                compressedFileId = data.file_id;
                compressedDownloadName = data.download_name || 'document_150kb.pdf';

                // Display summary metrics
                if (resultOriginalSize) resultOriginalSize.textContent = data.initial_size_formatted || formatBytes(data.initial_size_bytes);
                if (resultCompressedSize) resultCompressedSize.textContent = data.final_size_formatted || formatBytes(data.final_size_bytes);
                if (resultSavedPercent) resultSavedPercent.textContent = `-${data.percent_saved}%`;

                if (resultStatusHeading && resultStatusSub) {
                    if (data.target_met) {
                        resultStatusHeading.textContent = '🎯 Target 150KB Achieved!';
                        resultStatusSub.textContent = `Your document was reduced to ${data.final_size_formatted || formatBytes(data.final_size_bytes)}, fully compliant with 150KB portal upload limits.`;
                    } else {
                        resultStatusHeading.textContent = 'PDF Optimized to Maximum Compression!';
                        resultStatusSub.textContent = `Optimized to ${data.final_size_formatted || formatBytes(data.final_size_bytes)} (${data.percent_saved}% size reduction) while keeping text sharp and readable.`;
                    }
                }

                setTimeout(() => {
                    conversionStudio.style.display = 'none';
                    outputPanel.style.display = 'block';
                    outputPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                }, 350);

            } catch (err) {
                clearInterval(progressInterval);
                console.error('Compression Error:', err);
                alert(err.message || 'An error occurred during compression.');
                compressBtn.disabled = false;
                progressContainer.style.display = 'none';
            }
        });
    }

    /* =========================================================================
       7. DOWNLOAD ACTION
       ========================================================================= */
    if (downloadPdfBtn) {
        downloadPdfBtn.addEventListener('click', () => {
            if (!compressedFileId) {
                alert('No compressed file found.');
                return;
            }

            const downloadUrl = `/api/download/${encodeURIComponent(compressedFileId)}?filename=${encodeURIComponent(compressedDownloadName)}`;
            const link = document.createElement('a');
            link.href = downloadUrl;
            link.download = compressedDownloadName;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        });
    }

    /* =========================================================================
       8. FAQ ACCORDION TOGGLES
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
       9. UTILITY: FORMAT BYTES
       ========================================================================= */
    function formatBytes(bytes) {
        if (!bytes || bytes === 0) return '0 KB';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    }
});
