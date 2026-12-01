/**
 * Excel to PDF Converter - Client Application Engine
 * Architecture: Clean, modular event-driven frontend
 */

document.addEventListener('DOMContentLoaded', () => {
    // State
    let currentFile = null;
    let convertedFileId = null;
    let convertedDownloadName = 'spreadsheet.pdf';

    // DOM Elements
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const sampleXlsxBtn = document.getElementById('sampleXlsxBtn');
    const conversionStudio = document.getElementById('conversionStudio');
    const outputPanel = document.getElementById('outputPanel');

    // Document Info
    const docTitle = document.getElementById('docTitle');
    const docMeta = document.getElementById('docMeta');
    const clearDocBtn = document.getElementById('clearDocBtn');

    // Conversion & Progress
    const convertBtn = document.getElementById('convertBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');

    // Output Metrics
    const resultTotalSheets = document.getElementById('resultTotalSheets');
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
            if (e.target.closest('#sampleXlsxBtn')) return;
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
    if (sampleXlsxBtn) {
        sampleXlsxBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();

            try {
                sampleXlsxBtn.disabled = true;
                sampleXlsxBtn.innerHTML = `<span>⏳</span><span>Loading Sample...</span>`;

                const res = await fetch('/assets/sample_spreadsheet.xlsx');
                if (!res.ok) throw new Error('Sample spreadsheet not found');
                const blob = await res.blob();
                const file = new File([blob], 'sample_spreadsheet.xlsx', {
                    type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                });

                handleSelectedFile(file);
            } catch (err) {
                console.error('Failed to load sample:', err);
                alert('Could not load sample spreadsheet. Please select a local Excel file.');
            } finally {
                sampleXlsxBtn.disabled = false;
                sampleXlsxBtn.innerHTML = `<span>🚀</span><span>Try Sample Spreadsheet</span>`;
            }
        });
    }

    /* =========================================================================
       4. FILE VALIDATION & STUDIO SETUP
       ========================================================================= */
    function handleSelectedFile(file) {
        const ext = file.name.split('.').pop().toLowerCase();
        const validExts = ['xlsx', 'xls', 'xlsm', 'xltx'];
        if (!validExts.includes(ext)) {
            alert('Please select a valid Excel spreadsheet (.xlsx or .xls).');
            return;
        }

        if (file.size > 50 * 1024 * 1024) {
            alert('File exceeds the 50MB maximum size limit.');
            return;
        }

        currentFile = file;

        // Populate spreadsheet info
        if (docTitle) docTitle.textContent = file.name;
        if (docMeta) docMeta.textContent = `${formatBytes(file.size)} • Excel Spreadsheet`;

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
        convertedFileId = null;
        convertedDownloadName = 'spreadsheet.pdf';
        fileInput.value = '';

        dropzone.style.display = 'flex';
        conversionStudio.style.display = 'none';
        outputPanel.style.display = 'none';
        progressContainer.style.display = 'none';
        progressBarFill.style.width = '0%';
        convertBtn.disabled = false;
    }

    /* =========================================================================
       6. CONVERT ACTION & PROGRESS ANIMATION
       ========================================================================= */
    if (convertBtn) {
        convertBtn.addEventListener('click', async () => {
            if (!currentFile) {
                alert('Please upload an Excel spreadsheet first.');
                return;
            }

            convertBtn.disabled = true;
            progressContainer.style.display = 'block';
            progressBarFill.style.width = '12%';
            progressStatusText.textContent = 'Parsing workbook sheets and cell gridlines...';

            const formData = new FormData();
            formData.append('file', currentFile);

            const baseName = currentFile.name.substring(0, currentFile.name.lastIndexOf('.')) || 'spreadsheet';

            const progressInterval = setInterval(() => {
                const currentWidth = parseFloat(progressBarFill.style.width) || 12;
                if (currentWidth < 50) {
                    progressBarFill.style.width = `${currentWidth + 14}%`;
                    progressStatusText.textContent = 'Formatting columns, numeric values, and headers...';
                } else if (currentWidth < 88) {
                    progressBarFill.style.width = `${currentWidth + 8}%`;
                    progressStatusText.textContent = 'Generating standardized vector PDF tables...';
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
                progressStatusText.textContent = 'Spreadsheet successfully converted!';

                convertedFileId = data.file_id;
                convertedDownloadName = data.download_name || `${baseName}.pdf`;

                // Display metrics
                if (resultTotalSheets) resultTotalSheets.textContent = data.sheets_converted || 1;
                if (resultFormat) resultFormat.textContent = 'PDF (.pdf)';
                if (resultOutputSize) resultOutputSize.textContent = data.output_size_formatted || formatBytes(data.output_size_bytes);

                setTimeout(() => {
                    conversionStudio.style.display = 'none';
                    outputPanel.style.display = 'block';
                    outputPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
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
       7. DOWNLOAD ACTION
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
