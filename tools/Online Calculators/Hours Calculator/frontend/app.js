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
  const startTimeInput = document.getElementById('startTimeInput');
  const endTimeInput = document.getElementById('endTimeInput');
  const breakInput = document.getElementById('breakInput');
  const processBtn = document.getElementById('processBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');

  const heroHoursVal = document.getElementById('heroHoursVal');
  const timeRangeBadge = document.getElementById('timeRangeBadge');

  const decimalHoursText = document.getElementById('decimalHoursText');
  const totalMinutesText = document.getElementById('totalMinutesText');
  const totalSecondsText = document.getElementById('totalSecondsText');
  const breakDeductedText = document.getElementById('breakDeductedText');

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

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      const startVal = startTimeInput.value;
      const endVal = endTimeInput.value;
      const breakVal = parseInt(breakInput.value || 0, 10);

      if (!startVal || !endVal) {
        showToast('Please select both Start Time and End Time.', 'error');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      let data = null;
      const endpoints = ['/api/calculate', 'http://localhost:5034/api/calculate', 'http://127.0.0.1:5034/api/calculate'];
      
      for (const ep of endpoints) {
        try {
          const res = await fetch(ep, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ startTime: startVal, endTime: endVal, breakMinutes: breakVal })
          });
          if (res.ok) {
            data = await res.json();
            if (data && data.success) break;
          }
        } catch (e) {
          // Continue to next endpoint or fallback
        }
      }

      // Client-side calculation fallback if API is unreachable
      if (!data || !data.success) {
        try {
          const [sH, sM] = startVal.split(':').map(Number);
          const [eH, eM] = endVal.split(':').map(Number);
          let startTotal = sH * 60 + sM;
          let endTotal = eH * 60 + eM;
          if (endTotal <= startTotal) endTotal += 24 * 60; // Overnight shift
          
          let totalRawMinutes = endTotal - startTotal;
          let netMinutes = Math.max(0, totalRawMinutes - breakVal);
          let hours = Math.floor(netMinutes / 60);
          let minutes = netMinutes % 60;
          let decimalHours = (netMinutes / 60).toFixed(2);
          let totalSeconds = netMinutes * 60;

          const format12H = (h, m) => {
            const period = h >= 12 ? 'PM' : 'AM';
            const h12 = h % 12 || 12;
            return `${String(h12).padStart(2, '0')}:${String(m).padStart(2, '0')} ${period}`;
          };

          data = {
            success: true,
            startTime: format12H(sH, sM),
            endTime: format12H(eH, eM),
            breakMinutes: breakVal,
            formattedTime: hours > 0 ? `${hours} Hours ${minutes} Minutes` : `${minutes} Minutes`,
            decimalHours: `${decimalHours} hrs`,
            totalMinutes: `${netMinutes.toLocaleString()} mins`,
            totalSeconds: `${totalSeconds.toLocaleString()} secs`
          };
        } catch (calcErr) {
          showToast('Error calculating hours: ' + calcErr.message, 'error');
        }
      }

      if (data && data.success) {
        heroHoursVal.textContent = data.formattedTime;
        timeRangeBadge.textContent = `${data.startTime} to ${data.endTime}`;

        decimalHoursText.textContent = data.decimalHours;
        totalMinutesText.textContent = data.totalMinutes;
        totalSecondsText.textContent = data.totalSeconds;
        breakDeductedText.textContent = `${data.breakMinutes} mins`;

        resultCard.classList.remove('hidden');
        resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        showToast('Worked hours calculated successfully!', 'success');
      } else {
        showToast(data ? data.error : 'Hours calculation failed.', 'error');
      }

    });
  }
});
