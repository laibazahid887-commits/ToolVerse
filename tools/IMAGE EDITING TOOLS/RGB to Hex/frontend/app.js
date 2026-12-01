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
  const rSlider = document.getElementById('rSlider');
  const gSlider = document.getElementById('gSlider');
  const bSlider = document.getElementById('bSlider');
  const aSlider = document.getElementById('aSlider');

  const rVal = document.getElementById('rVal');
  const gVal = document.getElementById('gVal');
  const bVal = document.getElementById('bVal');
  const aVal = document.getElementById('aVal');

  const colorSwatch = document.getElementById('colorSwatch');
  const hexTitle = document.getElementById('hexTitle');
  const rgbSubTitle = document.getElementById('rgbSubTitle');

  const hexOut = document.getElementById('hexOut');
  const hexAlphaOut = document.getElementById('hexAlphaOut');
  const rgbOut = document.getElementById('rgbOut');
  const hslOut = document.getElementById('hslOut');

  function updateColor() {
    const r = parseInt(rSlider.value, 10) || 0;
    const g = parseInt(gSlider.value, 10) || 0;
    const b = parseInt(bSlider.value, 10) || 0;
    const a = parseFloat(aSlider.value) || 1.0;

    rVal.textContent = r;
    gVal.textContent = g;
    bVal.textContent = b;
    aVal.textContent = a.toFixed(2);

    // Instant local calculation preview
    const hex = "#" + [r, g, b].map(x => x.toString(16).padStart(2, '0')).join('').toUpperCase();
    const hexAlpha = hex + Math.round(a * 255).toString(16).padStart(2, '0').toUpperCase();
    const rgbaStr = `rgba(${r}, ${g}, ${b}, ${a.toFixed(2)})`;
    const rgbStr = `rgb(${r}, ${g}, ${b})`;

    colorSwatch.style.backgroundColor = rgbaStr;
    hexTitle.textContent = hex;
    rgbSubTitle.textContent = rgbStr;
    hexOut.value = hex;
    hexAlphaOut.value = hexAlpha;
    rgbOut.value = rgbStr;

    // Backend calculation for exact HSL & HSV
    fetch('/api/convert', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ r, g, b, a }),
    })
      .then((res) => res.json())
      .then((res) => {
        if (!res.success) return;
        const d = res.data;
        hslOut.value = d.hslString;
      })
      .catch((err) => console.error(err));
  }

  rSlider.addEventListener('input', updateColor);
  gSlider.addEventListener('input', updateColor);
  bSlider.addEventListener('input', updateColor);
  aSlider.addEventListener('input', updateColor);

  updateColor();
});

function copyValue(inputId, btn) {
  const el = document.getElementById(inputId);
  if (!el) return;
  navigator.clipboard.writeText(el.value).then(() => {
    const orig = btn.textContent;
    btn.textContent = 'Copied!';
    setTimeout(() => (btn.textContent = orig), 2000);
  });
}
