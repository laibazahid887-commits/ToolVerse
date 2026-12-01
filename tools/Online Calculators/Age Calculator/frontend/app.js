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
  const dobInput = document.getElementById('dobInput');
  const targetDateInput = document.getElementById('targetDateInput');
  const processBtn = document.getElementById('processBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');

  const heroAgeVal = document.getElementById('heroAgeVal');
  const dobSummaryBadge = document.getElementById('dobSummaryBadge');

  const totalMonthsText = document.getElementById('totalMonthsText');
  const totalWeeksText = document.getElementById('totalWeeksText');
  const totalDaysText = document.getElementById('totalDaysText');
  const totalHoursText = document.getElementById('totalHoursText');
  const totalMinutesText = document.getElementById('totalMinutesText');
  const nextBdayText = document.getElementById('nextBdayText');
  const zodiacText = document.getElementById('zodiacText');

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

  // Set default target date to today
  const today = new Date().toISOString().split('T')[0];
  if (targetDateInput) targetDateInput.value = today;

  // Set default sample DOB (e.g. 2000-01-01)
  if (dobInput) dobInput.value = '2000-01-01';

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      const dobVal = dobInput.value;
      const targetVal = targetDateInput.value || today;

      if (!dobVal) {
        showToast('Please select your Date of Birth.', 'error');
        return;
      }

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      try {
        let response;
        try {
          response = await fetch('/api/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'X-Tool-Id': 'age_calculator', 'X-Tool-Slug': 'age-calculator' },
            body: JSON.stringify({ dob: dobVal, targetDate: targetVal, tool_id: 'age_calculator' })
          });
        } catch (e) {
          response = await fetch('/tool/age-calculator/api/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ dob: dobVal, targetDate: targetVal })
          });
        }
        if (!response.ok && response.status === 404) {
          response = await fetch('/tool/age-calculator/api/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ dob: dobVal, targetDate: targetVal })
          });
        }

        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success) {
          heroAgeVal.textContent = data.ageFormatted;
          dobSummaryBadge.textContent = `DOB: ${data.dob}`;

          totalMonthsText.textContent = `${data.totalMonths} Months`;
          totalWeeksText.textContent = data.totalWeeks;
          totalDaysText.textContent = data.totalDays;
          totalHoursText.textContent = data.totalHours;
          totalMinutesText.textContent = data.totalMinutes;
          nextBdayText.textContent = `${data.nextBirthdayDays} Days (${data.nextBirthdayDayName})`;
          zodiacText.textContent = data.zodiac;

          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          showToast('Age calculated successfully!', 'success');
        } else {
          showToast(data.error || 'Age calculation failed.', 'error');
        }
      } catch (err) {
        showToast('Error during calculation: ' + err.message, 'error');
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
