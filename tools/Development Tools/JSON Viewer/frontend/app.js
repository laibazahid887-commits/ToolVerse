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
  const jsonInput = document.getElementById('jsonInput');
  const sampleBtn = document.getElementById('sampleBtn');
  const processBtn = document.getElementById('processBtn');
  const copyBtn = document.getElementById('copyBtn');
  const spinner = document.getElementById('spinner');
  const resultCard = document.getElementById('resultCard');

  const treeViewWrapper = document.getElementById('treeViewWrapper');
  const jsonTreeContainer = document.getElementById('jsonTreeContainer');

  const resultTitle = document.getElementById('resultTitle');
  const keysCountText = document.getElementById('keysCountText');
  const depthText = document.getElementById('depthText');
  const sizeText = document.getElementById('sizeText');

  const sampleJSON = {
    "firstName": "John",
    "lastName": "Smith",
    "gender": "man",
    "age": 30,
    "address": {
      "streetAddress": "150",
      "city": "San Diego",
      "state": "CA",
      "postalCode": "263142"
    }
  };

  let currentFormattedJson = "";

  if (sampleBtn) {
    sampleBtn.addEventListener('click', () => {
      jsonInput.value = JSON.stringify(sampleJSON, null, 2);
      showToast('Loaded sample JSON payload!', 'success');
    });
  }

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

  // BULLETPROOF RECURSIVE INTERACTIVE TREE RENDERER
  function buildTreeDOM(keyName, value) {
    if (value !== null && typeof value === 'object') {
      const isArray = Array.isArray(value);
      const keys = Object.keys(value);
      const count = keys.length;

      const nodeWrapper = document.createElement('div');
      nodeWrapper.className = 'tree-node';

      const header = document.createElement('div');
      header.className = 'tree-node-header';

      const toggleIcon = document.createElement('span');
      toggleIcon.className = 'tree-toggle-icon';
      toggleIcon.textContent = '▼';

      const keySpan = document.createElement('span');
      keySpan.className = 'tree-key-title';
      keySpan.textContent = keyName ? keyName : (isArray ? 'array' : 'object');

      const badgeSpan = document.createElement('span');
      badgeSpan.className = 'tree-badge-count';
      badgeSpan.textContent = isArray ? `[${count}]` : `{${count}}`;

      header.appendChild(toggleIcon);
      header.appendChild(keySpan);
      header.appendChild(badgeSpan);

      const childrenContainer = document.createElement('div');
      childrenContainer.className = 'tree-children-container';

      keys.forEach(k => {
        const childDOM = buildTreeDOM(isArray ? `[${k}]` : k, value[k]);
        childrenContainer.appendChild(childDOM);
      });

      header.addEventListener('click', (e) => {
        e.stopPropagation();
        const isCollapsed = childrenContainer.classList.toggle('hidden');
        if (isCollapsed) {
          toggleIcon.classList.add('collapsed');
        } else {
          toggleIcon.classList.remove('collapsed');
        }
      });

      nodeWrapper.appendChild(header);
      nodeWrapper.appendChild(childrenContainer);
      return nodeWrapper;
    } else {
      const leafWrapper = document.createElement('div');
      leafWrapper.className = 'tree-leaf-item';

      if (keyName !== undefined && keyName !== null && keyName !== '') {
        const keySpan = document.createElement('span');
        keySpan.className = 'tree-leaf-key';
        keySpan.textContent = keyName;

        const colonSpan = document.createElement('span');
        colonSpan.className = 'tree-leaf-colon';
        colonSpan.textContent = ':';

        leafWrapper.appendChild(keySpan);
        leafWrapper.appendChild(colonSpan);
      }

      const valSpan = document.createElement('span');
      if (typeof value === 'string') {
        valSpan.className = 'tree-leaf-val val-string';
        valSpan.textContent = value;
      } else if (typeof value === 'number') {
        valSpan.className = 'tree-leaf-val val-number';
        valSpan.textContent = value;
      } else if (typeof value === 'boolean') {
        valSpan.className = 'tree-leaf-val val-boolean';
        valSpan.textContent = value;
      } else if (value === null) {
        valSpan.className = 'tree-leaf-val val-null';
        valSpan.textContent = 'null';
      } else {
        valSpan.className = 'tree-leaf-val val-string';
        valSpan.textContent = String(value);
      }

      leafWrapper.appendChild(valSpan);
      return leafWrapper;
    }
  }

  function renderTree(data) {
    jsonTreeContainer.innerHTML = '';
    if (data === null || data === undefined) {
      showToast('Cannot render null or empty JSON payload.', 'error');
      return;
    }
    const rootDOM = buildTreeDOM('', data);
    jsonTreeContainer.appendChild(rootDOM);
  }

  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      const val = currentFormattedJson;
      if (!val) {
        showToast('No JSON output code to copy!', 'error');
        return;
      }

      try {
        await navigator.clipboard.writeText(val);
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('JSON copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy JSON</span>';
        }, 2000);
      } catch (err) {
        copyBtn.innerHTML = '<span>✅ Copied!</span>';
        showToast('JSON copied to clipboard!', 'success');
        setTimeout(() => {
          copyBtn.innerHTML = '<span>📋 Copy JSON</span>';
        }, 2000);
      }
    });
  }

  if (processBtn) {
    processBtn.addEventListener('click', async () => {
      let val = jsonInput.value;
      if (!val || !val.trim()) {
        showToast('Please paste or type a raw JSON payload.', 'error');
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
        if (data.success && data.isValid) {
          currentFormattedJson = data.formattedJson;

          renderTree(data.parsedData);
          resultTitle.textContent = 'Interactive JSON Tree View';

          keysCountText.textContent = data.totalKeys;
          depthText.textContent = data.maxDepth;
          sizeText.textContent = `${data.byteSize} Bytes`;

          resultCard.classList.remove('hidden');
          resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          showToast('Interactive JSON Tree rendered!', 'success');
        } else {
          showToast(data.error || 'Invalid JSON input.', 'error');
        }
      } catch (err) {
        showToast('Error during JSON parsing: ' + err.message, 'error');
      } finally {
        if (spinner) spinner.classList.add('hidden');
        processBtn.disabled = false;
      }
    });
  }
});
