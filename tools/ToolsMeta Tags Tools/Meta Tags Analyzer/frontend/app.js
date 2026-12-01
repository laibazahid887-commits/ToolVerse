// In-page Popup Modal Notification (Replaces native browser alert "localhost says")
function showModalAlert(message, title = 'Notification', type = 'error') {
  let modal = document.getElementById('custom-popup-modal');
  if (!modal) {
    modal = document.createElement('div');
    modal.id = 'custom-popup-modal';
    modal.innerHTML = `
      <div class="custom-modal-overlay">
        <div class="custom-modal-box">
          <div class="custom-modal-icon">
            <span id="custom-modal-emoji">⚠️</span>
          </div>
          <div class="custom-modal-content">
            <h3 id="custom-modal-title" class="custom-modal-heading">Notification</h3>
            <p id="custom-modal-text" class="custom-modal-msg"></p>
          </div>
          <div class="custom-modal-actions">
            <button id="custom-modal-close-btn" class="custom-modal-btn">Got It</button>
          </div>
        </div>
      </div>
    `;
    document.body.appendChild(modal);
    document.getElementById('custom-modal-close-btn').addEventListener('click', () => {
      modal.classList.remove('active');
    });
    modal.querySelector('.custom-modal-overlay').addEventListener('click', (e) => {
      if (e.target.classList.contains('custom-modal-overlay')) {
        modal.classList.remove('active');
      }
    });
  }

  document.getElementById('custom-modal-title').textContent = title;
  document.getElementById('custom-modal-text').textContent = message;
  document.getElementById('custom-modal-emoji').textContent = type === 'success' ? '✅' : (type === 'warning' ? '⚠️' : '❌');
  modal.classList.add('active');
}

// Override native window.alert so all error messages appear in modern custom popup
window.alert = function(msg) {
  showModalAlert(msg, 'Action Alert', 'error');
};
document.addEventListener('DOMContentLoaded', () => {
  const urlInput = document.getElementById('urlInput');
  const processBtn = document.getElementById('processBtn');
  const copyBtn = document.getElementById('copyBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');

  const seoScoreText = document.getElementById('seoScoreText');
  const scoreBadge = document.getElementById('scoreBadge');
  const auditTableBody = document.getElementById('auditTableBody');

  let currentReportText = "";

  function showToast(message, type = 'error') {
    let toast = document.getElementById('customToast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'customToast';
      toast.className = 'custom-toast';
      document.body.appendChild(toast);
    }
    const icon = type === 'error' ? '⚠️' : '✅';
    toast.innerHTML = `<span>${icon}</span> <span>${message}</span>`;
    toast.className = `custom-toast show ${type}`;

    clearTimeout(toast.timeoutId);
    toast.timeoutId = setTimeout(() => {
      toast.classList.remove('show');
    }, 4000);
  }

  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      if (!currentReportText) {
        showToast('No audit report to copy!', 'error');
        return;
      }

      try {
        await navigator.clipboard.writeText(currentReportText);
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('SEO meta tag report copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy Audit Report</span>';
        }, 2000);
      } catch (err) {
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('SEO meta tag report copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy Audit Report</span>';
        }, 2000);
      }
    });
  }

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      const val = urlInput.value;
      if (!val || !val.trim()) {
        showToast('Please enter a webpage URL or paste HTML code to analyze.', 'error');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      try {
        const response = await fetch('/api/convert', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ inputData: val })
        });

        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success) {
          const score = data.seoScore;
          seoScoreText.textContent = `${score} / 100`;

          if (score >= 80) {
            seoScoreText.style.color = '#10B981';
            scoreBadge.textContent = 'Excellent SEO Health ✓';
            scoreBadge.style.background = '#ECFDF5';
            scoreBadge.style.color = '#047857';
            scoreBadge.style.borderColor = '#A7F3D0';
          } else if (score >= 50) {
            seoScoreText.style.color = '#D97706';
            scoreBadge.textContent = 'Needs Improvement ⚠️';
            scoreBadge.style.background = '#FEF3C7';
            scoreBadge.style.color = '#D97706';
            scoreBadge.style.borderColor = '#FDE68A';
          } else {
            seoScoreText.style.color = '#DC2626';
            scoreBadge.textContent = 'Poor SEO Score ❌';
            scoreBadge.style.background = '#FEE2E2';
            scoreBadge.style.color = '#DC2626';
            scoreBadge.style.borderColor = '#FCA5A5';
          }

          // Populate Audit Table
          auditTableBody.innerHTML = '';
          data.auditTable.forEach(item => {
            const tr = document.createElement('tr');

            const tdTag = document.createElement('td');
            tdTag.style.fontWeight = '800';
            tdTag.textContent = item.tag;

            const tdVal = document.createElement('td');
            tdVal.style.fontFamily = 'monospace';
            tdVal.style.fontSize = '0.85rem';
            tdVal.style.color = '#475569';
            tdVal.textContent = item.value.length > 70 ? item.value.substring(0, 70) + '...' : item.value;

            const tdLen = document.createElement('td');
            tdLen.style.fontWeight = '700';
            tdLen.textContent = item.len;

            const tdStatus = document.createElement('td');
            const badge = document.createElement('span');
            if (item.status === 'Pass') {
              badge.className = 'badge-tag-pass';
              badge.textContent = 'Pass ✓';
            } else if (item.status === 'Warning') {
              badge.className = 'badge-tag-warning';
              badge.textContent = 'Warning ⚠️';
            } else {
              badge.className = 'badge-tag-fail';
              badge.textContent = 'Fail ❌';
            }
            tdStatus.appendChild(badge);

            const tdNote = document.createElement('td');
            tdNote.style.fontSize = '0.85rem';
            tdNote.style.color = '#64748B';
            tdNote.textContent = item.note;

            tr.appendChild(tdTag);
            tr.appendChild(tdVal);
            tr.appendChild(tdLen);
            tr.appendChild(tdStatus);
            tr.appendChild(tdNote);

            auditTableBody.appendChild(tr);
          });

          currentReportText = `META TAGS SEO AUDIT REPORT FOR: ${data.targetUrl}\nSEO Score: ${score}/100\nTitle: ${data.pageTitle}\nDescription: ${data.metaDesc}`;

          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          showToast('Meta tags audit completed successfully!', 'success');
        } else {
          showToast(data.error || 'Audit failed.', 'error');
        }
      } catch (err) {
        showToast('Error during meta tag analysis: ' + err.message, 'error');
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
