/**
 * PDF to ZIP - Client Application Engine
 * Architecture: Clean, modular event-driven frontend
 */

document.addEventListener('DOMContentLoaded', () => {
    // State
    let selectedFiles = [];
    let compressedFileId = null;
    let compressedDownloadName = 'documents_archive.zip';

    // DOM Elements - Workspace & Studio
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const samplePdfBtn = document.getElementById('samplePdfBtn');
    const conversionStudio = document.getElementById('conversionStudio');
    const outputPanel = document.getElementById('outputPanel');

    // Document Info
    const docTitle = document.getElementById('docTitle');
    const docMeta = document.getElementById('docMeta');
    const statusBadgeText = document.getElementById('statusBadgeText');
    const clearDocBtn = document.getElementById('clearDocBtn');

    // Action & Progress
    const convertBtn = document.getElementById('convertBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');

    // Output Metrics
    const resultStatusHeading = document.getElementById('resultStatusHeading');
    const resultStatusSub = document.getElementById('resultStatusSub');
    const resultOriginalSize = document.getElementById('resultOriginalSize');
    const resultCompressedSize = document.getElementById('resultCompressedSize');
    const resultFileCount = document.getElementById('resultFileCount');
    const resultSavedPercent = document.getElementById('resultSavedPercent');
    const downloadZipBtn = document.getElementById('downloadZipBtn');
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
                handleSelectedFiles(Array.from(e.target.files));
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
                handleSelectedFiles(Array.from(dt.files));
            }
        });
    }

    /* =========================================================================
       4. SAMPLE FILE BUTTON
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
                const file = new File([blob], 'sample_annual_report.pdf', {
                    type: 'application/pdf'
                });

                handleSelectedFiles([file]);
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
       5. FILE VALIDATION & STUDIO SETUP
       ========================================================================= */
    function handleSelectedFiles(files) {
        const validPdfs = files.filter(f => f.name.toLowerCase().endsWith('.pdf'));
        if (validPdfs.length === 0) {
            alert('Please select valid PDF documents (.pdf).');
            return;
        }

        selectedFiles = validPdfs;

        // Calculate total size
        const totalBytes = selectedFiles.reduce((acc, f) => acc + f.size, 0);

        // Populate doc information
        if (docTitle) {
            if (selectedFiles.length === 1) {
                docTitle.textContent = selectedFiles[0].name;
            } else {
                docTitle.textContent = `${selectedFiles.length} PDF Documents Selected`;
            }
        }

        if (docMeta) {
            if (selectedFiles.length === 1) {
                docMeta.textContent = `${formatBytes(totalBytes)} • PDF Document`;
            } else {
                docMeta.textContent = `${formatBytes(totalBytes)} Total • ${selectedFiles.length} Files`;
            }
        }

        if (statusBadgeText) {
            statusBadgeText.textContent = selectedFiles.length > 1 ? `Ready: ${selectedFiles.length} Files` : 'Ready to Archive';
        }

        // Switch to Studio UI (dropzone stays visible!)
        dropzone.style.display = 'flex';
        conversionStudio.style.display = 'block';
        outputPanel.style.display = 'none';

        // Reset progress bar
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        convertBtn.disabled = false;

        // Smooth scroll to studio
        setTimeout(() => {
            conversionStudio.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }, 100);
    }

    /* =========================================================================
       6. CLEAR & RESET WORKSPACE
       ========================================================================= */
    if (clearDocBtn) {
        clearDocBtn.addEventListener('click', resetStudio);
    }

    if (resetStudioBtn) {
        resetStudioBtn.addEventListener('click', resetStudio);
    }

    function resetStudio() {
        selectedFiles = [];
        compressedFileId = null;
        compressedDownloadName = 'documents_archive.zip';
        fileInput.value = '';

        dropzone.style.display = 'flex';
        conversionStudio.style.display = 'none';
        outputPanel.style.display = 'none';
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        convertBtn.disabled = false;
    }

    /* =========================================================================
       7. CONVERT ACTION & PROGRESS ANIMATION
       ========================================================================= */
    if (convertBtn) {
        convertBtn.addEventListener('click', async () => {
            if (!selectedFiles || selectedFiles.length === 0) {
                alert('Please upload one or more PDF documents first.');
                return;
            }

            convertBtn.disabled = true;
            progressContainer.style.display = 'block';
            progressBarFill.style.width = '20%';
            progressStatusText.textContent = 'Packaging PDF files and initializing ZIP archive...';

            const formData = new FormData();
            selectedFiles.forEach(f => {
                formData.append('files', f);
            });
            formData.append('mode', 'bundle');

            const progressInterval = setInterval(() => {
                const currentWidth = parseFloat(progressBarFill.style.width) || 20;
                if (currentWidth < 60) {
                    progressBarFill.style.width = `${currentWidth + 14}%`;
                    progressStatusText.textContent = 'Applying deflate compression algorithms...';
                } else if (currentWidth < 88) {
                    progressBarFill.style.width = `${currentWidth + 8}%`;
                    progressStatusText.textContent = 'Finalizing ZIP stream and verifying checksums...';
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
                progressStatusText.textContent = 'ZIP archive created! Starting download...';

                compressedFileId = data.file_id;
                compressedDownloadName = data.download_name || 'documents_archive.zip';

                // Automatically trigger immediate browser download
                const downloadUrl = `/api/download/${data.file_id}?filename=${encodeURIComponent(compressedDownloadName)}`;
                const autoDownloadLink = document.createElement('a');
                autoDownloadLink.href = downloadUrl;
                autoDownloadLink.download = compressedDownloadName;
                document.body.appendChild(autoDownloadLink);
                autoDownloadLink.click();
                document.body.removeChild(autoDownloadLink);

                // Display summary metrics
                if (resultOriginalSize) resultOriginalSize.textContent = data.initial_size_formatted || formatBytes(data.initial_size_bytes);
                if (resultCompressedSize) resultCompressedSize.textContent = data.final_size_formatted || formatBytes(data.final_size_bytes);
                if (resultFileCount) resultFileCount.textContent = `${data.archived_files_count} ${data.archived_files_count === 1 ? 'File' : 'Files'}`;
                if (resultSavedPercent) resultSavedPercent.textContent = `-${data.percent_saved}%`;

                if (resultStatusHeading) {
                    resultStatusHeading.textContent = '🎯 ZIP Archive Created & Downloaded!';
                }

                if (resultStatusSub) {
                    resultStatusSub.textContent = `Successfully bundled ${data.archived_files_count} document(s) into ${data.final_size_formatted}. Your download has started automatically.`;
                }

                // Show Output Panel
                setTimeout(() => {
                    progressContainer.style.display = 'none';
                    conversionStudio.style.display = 'none';
                    outputPanel.style.display = 'block';
                    outputPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                }, 400);

            } catch (err) {
                clearInterval(progressInterval);
                console.error(err);
                alert(`Error: ${err.message}`);
                progressContainer.style.display = 'none';
                convertBtn.disabled = false;
            }
        });
    }

    /* =========================================================================
       8. DOWNLOAD ACTION
       ========================================================================= */
    if (downloadZipBtn) {
        downloadZipBtn.addEventListener('click', (e) => {
            e.preventDefault();
            if (!compressedFileId) return;

            const url = `/api/download/${compressedFileId}?filename=${encodeURIComponent(compressedDownloadName)}`;
            const tempLink = document.createElement('a');
            tempLink.href = url;
            tempLink.download = compressedDownloadName;
            document.body.appendChild(tempLink);
            tempLink.click();
            document.body.removeChild(tempLink);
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
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
});
