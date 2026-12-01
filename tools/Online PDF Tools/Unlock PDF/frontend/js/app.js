/**
 * ToolVerse Document Unlocker - Core Application Controller
 * Real-time security verification, credential handling and in-memory decryption.
 */

document.addEventListener('DOMContentLoaded', () => {
    // State management
    let activeFile = null;
    let isEncrypted = false;
    let currentResultBlob = null;
    let currentResultUrl = null;
    let currentResultFilename = 'unlocked_document.pdf';

    // DOM Elements
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeIcon');
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const unlockStudio = document.getElementById('unlockStudio');
    const docLockIcon = document.getElementById('docLockIcon');
    const docTitleEl = document.getElementById('docTitle');
    const docMetaEl = document.getElementById('docMeta');
    const statusBadgeEl = document.getElementById('statusBadge');
    const passwordGroup = document.getElementById('passwordGroup');
    const passwordInput = document.getElementById('passwordInput');
    const togglePasswordBtn = document.getElementById('togglePasswordBtn');
    const eyeIcon = document.getElementById('eyeIcon');
    const outputFilenameInput = document.getElementById('outputFilename');
    const unlockBtn = document.getElementById('unlockBtn');
    const clearDocBtn = document.getElementById('clearDocBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');
    const outputPanel = document.getElementById('outputPanel');
    const downloadUnlockedBtn = document.getElementById('downloadUnlockedBtn');
    const previewUnlockedBtn = document.getElementById('previewUnlockedBtn');
    const resetStudioBtn = document.getElementById('resetStudioBtn');
    const resultTotalPagesEl = document.getElementById('resultTotalPages');
    const resultOriginalSizeEl = document.getElementById('resultOriginalSize');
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

    const formatBytes = (bytes, decimals = 1) => {
        if (!+bytes) return '0 B';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return `${parseFloat((bytes / Math.pow(k, i)).toFixed(dm))} ${sizes[i]}`;
    };

    // ==========================================
    // 3. Dropzone & Security Inspection
    // ==========================================
    const handleFile = async (file) => {
        if (!file || !file.name.toLowerCase().endsWith('.pdf')) {
            showToast('Please select a valid PDF document.', 'warning');
            return;
        }

        activeFile = file;
        const baseName = file.name.replace(/\.[^/.]+$/, '');
        if (outputFilenameInput) {
            outputFilenameInput.value = `${baseName}_unlocked.pdf`;
        }

        if (outputPanel) outputPanel.classList.remove('active');

        // Loading feedback in dropzone
        const origDropContent = dropzone.innerHTML;
        dropzone.innerHTML = `
            <div class="dropzone-content">
                <div class="dropzone-icon animate-spin" style="animation: spin 1.2s linear infinite;">
                    <span class="material-symbols-outlined">sync</span>
                </div>
                <h2 class="dropzone-title">Analyzing Document Security & Permissions...</h2>
                <p class="dropzone-desc">Detecting encryption ciphers and access controls</p>
            </div>
        `;

        const formData = new FormData();
        formData.append('file', file);

        try {
            const res = await fetch('/api/check-lock', {
                method: 'POST',
                body: formData
            });

            if (!res.ok) {
                let errMsg = 'Failed to inspect document security';
                try {
                    const errData = await res.json();
                    errMsg = errData.error || errMsg;
                } catch (_) {}
                throw new Error(errMsg);
            }

            const data = await res.json();
            isEncrypted = data.is_encrypted;

            // Reset dropzone HTML
            dropzone.innerHTML = origDropContent;
            rebindDropzone();

            // Populate document details
            if (docTitleEl) docTitleEl.textContent = data.filename;
            if (docMetaEl) docMetaEl.textContent = `${formatBytes(data.size_bytes)}${data.page_count ? ` • ${data.page_count} pages` : ''}`;

            if (isEncrypted) {
                if (statusBadgeEl) {
                    statusBadgeEl.className = 'status-badge encrypted';
                    statusBadgeEl.innerHTML = `
                        <span class="material-symbols-outlined" style="font-size: 1rem;">lock</span>
                        <span>Password Protected</span>
                    `;
                }
                if (docLockIcon) {
                    docLockIcon.className = 'doc-lock-icon-box';
                    docLockIcon.innerHTML = '<span class="material-symbols-outlined">lock</span>';
                }
                if (passwordGroup) passwordGroup.style.display = 'flex';
                if (passwordInput) {
                    passwordInput.value = '';
                    setTimeout(() => passwordInput.focus(), 300);
                }
                showToast('Password protected document detected.', 'lock');
            } else {
                if (statusBadgeEl) {
                    statusBadgeEl.className = 'status-badge clear';
                    statusBadgeEl.innerHTML = `
                        <span class="material-symbols-outlined" style="font-size: 1rem;">lock_open</span>
                        <span>No Password Detected</span>
                    `;
                }
                if (docLockIcon) {
                    docLockIcon.className = 'doc-lock-icon-box unlocked';
                    docLockIcon.innerHTML = '<span class="material-symbols-outlined">lock_open</span>';
                }
                if (passwordGroup) passwordGroup.style.display = 'none';
                showToast('This document is not encrypted.', 'check_circle');
            }

            unlockStudio.classList.add('active');
            unlockStudio.scrollIntoView({ behavior: 'smooth', block: 'start' });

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
                    showToast('Loading sample protected document...', 'info');
                    const res = await fetch('/assets/sample_protected.pdf');
                    if (!res.ok) throw new Error('Could not load sample file.');
                    const blob = await res.blob();
                    const file = new File([blob], 'Sample_Protected_Document.pdf', { type: 'application/pdf' });
                    await handleFile(file);
                    showToast('Sample document loaded! Try password: 1234', 'info');
                } catch (err) {
                    showToast('Unable to load sample PDF: ' + err.message, 'warning');
                }
            });
        }
    };

    rebindDropzone();

    // ==========================================
    // 4. Password Visibility Toggle
    // ==========================================
    if (togglePasswordBtn && passwordInput && eyeIcon) {
        togglePasswordBtn.addEventListener('click', () => {
            const isPassword = passwordInput.type === 'password';
            passwordInput.type = isPassword ? 'text' : 'password';
            eyeIcon.textContent = isPassword ? 'visibility_off' : 'visibility';
        });
    }

    if (clearDocBtn) {
        clearDocBtn.addEventListener('click', () => {
            activeFile = null;
            unlockStudio.classList.remove('active');
            if (outputPanel) outputPanel.classList.remove('active');
            if (passwordInput) passwordInput.value = '';
            showToast('Document cleared.', 'delete_sweep');
        });
    }

    // ==========================================
    // 5. Decryption & Unlock Execution
    // ==========================================
    if (unlockBtn) {
        unlockBtn.addEventListener('click', async () => {
            if (!activeFile) {
                showToast('Please upload a PDF document first.', 'warning');
                return;
            }

            const enteredPassword = (passwordInput && passwordInput.value) || '';

            if (isEncrypted && !enteredPassword) {
                showToast('Please enter the document password.', 'warning');
                if (passwordInput) passwordInput.focus();
                return;
            }

            if (outputPanel) outputPanel.classList.remove('active');

            unlockBtn.disabled = true;
            progressContainer.classList.add('active');
            progressBarFill.style.width = '25%';
            progressStatusText.innerHTML = '<span class="material-symbols-outlined animate-spin" style="font-size: 1.1rem;">sync</span> Verifying encryption credentials...';

            let customName = (outputFilenameInput && outputFilenameInput.value.trim()) || 'unlocked_document.pdf';
            if (!customName.toLowerCase().endsWith('.pdf')) {
                customName += '.pdf';
            }
            currentResultFilename = customName;

            const formData = new FormData();
            formData.append('file', activeFile);
            formData.append('password', enteredPassword);
            formData.append('output_filename', customName);

            setTimeout(() => {
                progressBarFill.style.width = '70%';
                progressStatusText.innerHTML = '<span class="material-symbols-outlined" style="font-size: 1.1rem;">lock_open</span> Decrypting document streams and removing security flags...';
            }, 500);

            try {
                const response = await fetch('/api/unlock', {
                    method: 'POST',
                    body: formData
                });

                if (!response.ok) {
                    let errMsg = 'Failed to unlock document';
                    try {
                        const errData = await response.json();
                        errMsg = errData.error || errMsg;
                    } catch (_) {}
                    throw new Error(errMsg);
                }

                progressBarFill.style.width = '95%';
                progressStatusText.innerHTML = '<span class="material-symbols-outlined" style="font-size: 1.1rem;">download_done</span> Generating unlocked file...';

                const totalPages = response.headers.get('X-Total-Pages') || 'All';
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
                    unlockBtn.disabled = false;

                    if (resultTotalPagesEl) resultTotalPagesEl.textContent = totalPages;
                    if (resultOriginalSizeEl) resultOriginalSizeEl.textContent = formatBytes(activeFile.size);
                    if (resultOutputSizeEl) resultOutputSizeEl.textContent = outputBytes ? formatBytes(outputBytes) : formatBytes(blob.size);

                    if (outputPanel) {
                        outputPanel.classList.add('active');
                        outputPanel.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    }
                    showToast('PDF unlocked and decrypted successfully!', 'check_circle');
                }, 400);

            } catch (err) {
                progressContainer.classList.remove('active');
                unlockBtn.disabled = false;
                showToast(err.message || 'Incorrect password or failed to decrypt.', 'error');
            }
        });
    }

    // ==========================================
    // 6. Output Actions
    // ==========================================
    if (downloadUnlockedBtn) {
        downloadUnlockedBtn.addEventListener('click', () => {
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

    if (previewUnlockedBtn) {
        previewUnlockedBtn.addEventListener('click', () => {
            if (!currentResultUrl) return;
            window.open(currentResultUrl, '_blank');
        });
    }

    if (resetStudioBtn) {
        resetStudioBtn.addEventListener('click', () => {
            activeFile = null;
            unlockStudio.classList.remove('active');
            if (outputPanel) outputPanel.classList.remove('active');
            if (passwordInput) passwordInput.value = '';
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
