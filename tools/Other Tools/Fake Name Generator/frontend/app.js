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
  const genderInput = document.getElementById('genderInput');
  const countryInput = document.getElementById('countryInput');
  const countInput = document.getElementById('countInput');
  const processBtn = document.getElementById('processBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');

  const heroNameVal = document.getElementById('heroNameVal');
  const genderLabelText = document.getElementById('genderLabelText');
  const countryBadge = document.getElementById('countryBadge');

  const firstNameText = document.getElementById('firstNameText');
  const lastNameText = document.getElementById('lastNameText');
  const genderText = document.getElementById('genderText');

  const batchContainer = document.getElementById('batchContainer');
  const batchNamesGrid = document.getElementById('batchNamesGrid');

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
      const genderVal = genderInput.value;
      const countryVal = countryInput.value;
      const countVal = countInput.value || 1;

      if (spinner) spinner.classList.remove('hidden');
      processBtn.disabled = true;

      try {
        const response = await fetch('/api/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ gender: genderVal, country: countryVal, count: countVal })
        });

        if (!response.ok) throw new Error(`Server status ${response.status}`);

        const data = await response.json();
        if (data.success) {
          heroNameVal.textContent = data.fullName;
          genderLabelText.textContent = `${data.gender.toUpperCase()} NAME`;
          countryBadge.textContent = `${data.country}`;

          firstNameText.textContent = data.firstName;
          lastNameText.textContent = data.lastName;
          genderText.textContent = data.gender;

          // Render additional names if count > 1
          if (data.names && data.names.length > 1) {
            batchNamesGrid.innerHTML = '';
            data.names.slice(1).forEach((item, index) => {
              const nameBox = document.createElement('div');
              nameBox.className = 'stat-box';
              nameBox.style.padding = '0.85rem';
              nameBox.innerHTML = `
                <span class="stat-label">Name #${index + 2} (${item.gender})</span>
                <span class="stat-val" style="font-size: 1.05rem;">${item.fullName}</span>
              `;
              batchNamesGrid.appendChild(nameBox);
            });
            batchContainer.classList.remove('hidden');
          } else {
            batchContainer.classList.add('hidden');
          }

          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          showToast('Name generated successfully!', 'success');
        } else {
          showToast(data.error || 'Name generation failed.', 'error');
        }
      } catch (err) {
        showToast('Error during generation: ' + err.message, 'error');
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
