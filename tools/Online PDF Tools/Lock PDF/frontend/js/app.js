/**
 * ToolVerse Lock PDF Client Application
 * Unified architecture matching Merge PDF workspace layout and event models.
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. DOM Element Cache
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const lockStudio = document.getElementById('lockStudio');
    const docTitle = document.getElementById('docTitle');
    const docMeta = document.getElementById('docMeta');
    const clearDocBtn = document.getElementById('clearDocBtn');

    // Inputs & Strength Assessment
    const passwordInput = document.getElementById('passwordInput');
    const confirmPasswordInput = document.getElementById('confirmPasswordInput');
    const togglePasswordBtn = document.getElementById('togglePasswordBtn');
    const toggleConfirmPasswordBtn = document.getElementById('toggleConfirmPasswordBtn');
    const eyeIcon1 = document.getElementById('eyeIcon1');
    const eyeIcon2 = document.getElementById('eyeIcon2');
    const matchStatusPill = document.getElementById('matchStatusPill');

    const strengthMeter = document.getElementById('strengthMeter');
    const strengthLevelLabel = document.getElementById('strengthLevelLabel');
    const strengthHint = document.getElementById('strengthHint');

    // Advanced Controls
    const advancedOptionsCard = document.getElementById('advancedOptionsCard');
    const accordionHeader = document.getElementById('accordionHeader');
    const cipherPills = document.querySelectorAll('.cipher-pill');
    const switchPrint = document.getElementById('switchPrint');
    const switchCopy = document.getElementById('switchCopy');
    const switchModify = document.getElementById('switchModify');
    const outputFilename = document.getElementById('outputFilename');

    // Trigger & Progress
    const lockBtn = document.getElementById('lockBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressBarFill = document.getElementById('progressBarFill');
    const progressStatusText = document.getElementById('progressStatusText');

    // Result Panel
    const outputPanel = document.getElementById('outputPanel');
    const resultTotalPages = document.getElementById('resultTotalPages');
    const resultCipher = document.getElementById('resultCipher');
    const resultOutputSize = document.getElementById('resultOutputSize');
    const downloadLockedBtn = document.getElementById('downloadLockedBtn');
    const previewLockedBtn = document.getElementById('previewLockedBtn');
    const resetStudioBtn = document.getElementById('resetStudioBtn');

    // Theme & Navigation
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeIcon');
    const toastContainer = document.getElementById('toastContainer');
    const faqItems = document.querySelectorAll('.faq-item');

    // Internal State
    let currentFile = null;
    let currentCipher = 'AES-256';
    let filePageCount = 0;
    let generatedBlob = null;
    let generatedBlobUrl = null;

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
                showToast('This document is already password-protected. Please unlock it first.', 'error');
                if (fileInput) fileInput.value = '';
                return;
            }

            currentFile = file;
            filePageCount = data.page_count;

            // Populate file status
            docTitle.textContent = file.name;
            docMeta.textContent = `${data.page_count} ${data.page_count === 1 ? 'Page' : 'Pages'} • ${formatBytes(file.size)}`;

            const baseName = file.name.substring(0, file.name.lastIndexOf('.')) || file.name;
            if (outputFilename) {
                outputFilename.value = `${baseName}_protected.pdf`;
            }

            // Transition views
            dropzone.style.display = 'none';
            outputPanel.classList.remove('active');
            outputPanel.style.display = 'none';
            lockStudio.style.display = 'block';
            lockStudio.classList.add('active');

            // Reset inputs
            passwordInput.value = '';
            confirmPasswordInput.value = '';
            updatePasswordStrength('');
            validateForm();
            passwordInput.focus();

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
                const res = await fetch('/assets/sample_contract.pdf');
                if (!res.ok) throw new Error('Could not load sample file.');
                const blob = await res.blob();
                const file = new File([blob], 'Sample_Confidential_Contract.pdf', { type: 'application/pdf' });
                handleFile(file);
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
    // 5. Password Strength & Live Validation
    // =========================================================================
    const updatePasswordStrength = (pwd) => {
        strengthMeter.className = 'strength-section';

        if (!pwd) {
            strengthLevelLabel.textContent = 'Enter Password';
            strengthHint.textContent = 'Use at least 8 characters with uppercase, numbers, and symbols.';
            return;
        }

        let score = 0;
        if (pwd.length >= 6) score++;
        if (pwd.length >= 10) score++;
        if (/[A-Z]/.test(pwd) && /[a-z]/.test(pwd)) score++;
        if (/[0-9]/.test(pwd) && /[^A-Za-z0-9]/.test(pwd)) score++;

        if (score === 1) {
            strengthMeter.classList.add('strength-weak');
            strengthLevelLabel.textContent = 'Weak';
            strengthHint.textContent = 'Password is too simple. Add numbers and capital letters.';
        } else if (score === 2) {
            strengthMeter.classList.add('strength-fair');
            strengthLevelLabel.textContent = 'Fair';
            strengthHint.textContent = 'Better! Adding symbols (@, #, $) will make it even stronger.';
        } else if (score === 3) {
            strengthMeter.classList.add('strength-good');
            strengthLevelLabel.textContent = 'Good';
            strengthHint.textContent = 'Strong combination! Document is well protected.';
        } else if (score >= 4) {
            strengthMeter.classList.add('strength-strong');
            strengthLevelLabel.textContent = 'Very Strong';
            strengthHint.textContent = 'Excellent! Meets enterprise security standards.';
        }
    };

    const validateForm = () => {
        const pwd = passwordInput.value;
        const confirmPwd = confirmPasswordInput.value;

        let passwordsMatch = false;

        if (!confirmPwd) {
            matchStatusPill.className = 'match-status-pill';
            matchStatusPill.textContent = '';
        } else if (pwd === confirmPwd) {
            matchStatusPill.className = 'match-status-pill match-ok';
            matchStatusPill.textContent = '✓ Passwords match';
            passwordsMatch = true;
        } else {
            matchStatusPill.className = 'match-status-pill match-fail';
            matchStatusPill.textContent = '✕ Passwords do not match';
            passwordsMatch = false;
        }

        const isValid = pwd.length > 0 && passwordsMatch;
        lockBtn.disabled = !isValid;
    };

    if (passwordInput) {
        passwordInput.addEventListener('input', () => {
            updatePasswordStrength(passwordInput.value);
            validateForm();
        });
    }

    if (confirmPasswordInput) {
        confirmPasswordInput.addEventListener('input', () => {
            validateForm();
        });
    }

    // Toggle Eye Buttons
    const setupEyeToggle = (btn, input, icon) => {
        if (!btn || !input || !icon) return;
        btn.addEventListener('click', () => {
            const isPassword = input.type === 'password';
            input.type = isPassword ? 'text' : 'password';
            icon.textContent = isPassword ? 'visibility_off' : 'visibility';
        });
    };

    setupEyeToggle(togglePasswordBtn, passwordInput, eyeIcon1);
    setupEyeToggle(toggleConfirmPasswordBtn, confirmPasswordInput, eyeIcon2);

    // =========================================================================
    // 6. Advanced Settings Accordion & Cipher
    // =========================================================================
    if (accordionHeader && advancedOptionsCard) {
        accordionHeader.addEventListener('click', () => {
            advancedOptionsCard.classList.toggle('open');
        });
    }

    cipherPills.forEach(pill => {
        pill.addEventListener('click', () => {
            cipherPills.forEach(p => p.classList.remove('selected'));
            pill.classList.add('selected');
            currentCipher = pill.dataset.cipher || 'AES-256';
        });
    });

    // =========================================================================
    // 7. Lock & Encrypt Submission
    // =========================================================================
    if (lockBtn) {
        lockBtn.addEventListener('click', async () => {
            if (!currentFile) return;

            const password = passwordInput.value;
            const confirmPwd = confirmPasswordInput.value;

            if (!password || password !== confirmPwd) {
                showToast('Please ensure your passwords match.', 'error');
                return;
            }

            lockBtn.disabled = true;
            progressContainer.classList.add('active');
            progressBarFill.style.width = '20%';
            progressStatusText.textContent = 'Reading document stream...';

            const progressTimer1 = setTimeout(() => {
                progressBarFill.style.width = '55%';
                progressStatusText.textContent = `Applying ${currentCipher} encryption cipher...`;
            }, 300);

            const progressTimer2 = setTimeout(() => {
                progressBarFill.style.width = '85%';
                progressStatusText.textContent = 'Configuring permissions & security tables...';
            }, 650);

            const formData = new FormData();
            formData.append('file', currentFile);
            formData.append('password', password);
            formData.append('algorithm', currentCipher);
            formData.append('allow_printing', switchPrint ? switchPrint.checked : 'true');
            formData.append('allow_copying', switchCopy ? switchCopy.checked : 'true');
            formData.append('allow_modifying', switchModify ? switchModify.checked : 'false');

            try {
                const res = await fetch('/api/lock', {
                    method: 'POST',
                    body: formData
                });

                clearTimeout(progressTimer1);
                clearTimeout(progressTimer2);

                if (!res.ok) {
                    const errData = await res.json().catch(() => ({}));
                    throw new Error(errData.error || 'Failed to encrypt document.');
                }

                generatedBlob = await res.blob();
                progressBarFill.style.width = '100%';
                progressStatusText.textContent = 'Protection applied successfully!';

                setTimeout(() => {
                    progressContainer.classList.remove('active');
                    progressBarFill.style.width = '0%';
                    lockBtn.disabled = false;

                    // Transition to Output Panel
                    lockStudio.style.display = 'none';
                    lockStudio.classList.remove('active');

                    outputPanel.style.display = 'block';
                    outputPanel.classList.add('active');

                    if (generatedBlobUrl) {
                        URL.revokeObjectURL(generatedBlobUrl);
                    }
                    generatedBlobUrl = URL.createObjectURL(generatedBlob);

                    // Update Metrics
                    resultTotalPages.textContent = filePageCount || '1';
                    resultCipher.textContent = currentCipher;
                    resultOutputSize.textContent = formatBytes(generatedBlob.size);

                    showToast('Document encrypted and locked successfully!', 'success');
                }, 400);

            } catch (err) {
                clearTimeout(progressTimer1);
                clearTimeout(progressTimer2);
                progressContainer.classList.remove('active');
                progressBarFill.style.width = '0%';
                lockBtn.disabled = false;
                showToast(err.message || 'Error locking document. Please try again.', 'error');
            }
        });
    }

    // =========================================================================
    // 8. Result Actions (Download, Preview, Reset)
    // =========================================================================
    if (downloadLockedBtn) {
        downloadLockedBtn.addEventListener('click', () => {
            if (!generatedBlobUrl) return;
            const a = document.createElement('a');
            a.href = generatedBlobUrl;
            const targetName = outputFilename && outputFilename.value.trim() ? outputFilename.value.trim() : 'locked_document.pdf';
            a.download = targetName.endsWith('.pdf') ? targetName : `${targetName}.pdf`;
            document.body.appendChild(a);
            a.click();
            a.remove();
        });
    }

    if (previewLockedBtn) {
        previewLockedBtn.addEventListener('click', () => {
            if (!generatedBlobUrl) return;
            window.open(generatedBlobUrl, '_blank');
        });
    }

    const resetAll = () => {
        currentFile = null;
        filePageCount = 0;
        if (fileInput) fileInput.value = '';
        if (passwordInput) passwordInput.value = '';
        if (confirmPasswordInput) confirmPasswordInput.value = '';
        if (matchStatusPill) {
            matchStatusPill.className = 'match-status-pill';
            matchStatusPill.textContent = '';
        }
        updatePasswordStrength('');
        lockBtn.disabled = true;

        if (generatedBlobUrl) {
            URL.revokeObjectURL(generatedBlobUrl);
            generatedBlobUrl = null;
        }
        generatedBlob = null;

        outputPanel.style.display = 'none';
        outputPanel.classList.remove('active');
        lockStudio.style.display = 'none';
        lockStudio.classList.remove('active');

        dropzone.style.display = 'block';
    };

    if (resetStudioBtn) {
        resetStudioBtn.addEventListener('click', resetAll);
    }

    // =========================================================================
    // 9. FAQ Accordion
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
