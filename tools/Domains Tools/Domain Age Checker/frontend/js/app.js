// Domain Age Checker Application Logic

const API_BASE_URL = "/tool/domain-age-checker";

// Sample 10 domains for quick demo
const SAMPLE_DOMAINS = [
  "google.com",
  "github.com",
  "wikipedia.org",
  "openai.com",
  "microsoft.com",
  "amazon.com",
  "mozilla.org",
  "cloudflare.com",
  "apple.com",
  "reddit.com"
];

let lastCheckResults = [];

document.addEventListener("DOMContentLoaded", () => {
  initApp();
});

function initApp() {
  const urlInput = document.getElementById("urlInput");
  const lineCountDisplay = document.getElementById("lineCount");
  const processBtn = document.getElementById("processBtn");
  const clearBtn = document.getElementById("clearBtn");
  const themeToggle = document.getElementById("themeToggle");
  const searchTrigger = document.getElementById("searchTrigger");
  const searchModal = document.getElementById("searchModal");
  const searchInput = document.getElementById("searchInput");

  // Track lines & limit to 10 URLs
  if (urlInput) {
    urlInput.addEventListener("input", () => {
      const lines = urlInput.value.split("\n").filter(l => l.trim() !== "");
      if (lineCountDisplay) {
        lineCountDisplay.textContent = `${lines.length}/10 URLs`;
        if (lines.length > 10) {
          lineCountDisplay.style.color = "#EF4444";
        } else {
          lineCountDisplay.style.color = "var(--text-muted)";
        }
      }
    });
  }

  // Clear button click
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      urlInput.value = "";
      urlInput.dispatchEvent(new Event("input"));
      document.getElementById("outputPanel").classList.remove("active");
    });
  }

  // Process CTA button click
  if (processBtn) {
    processBtn.addEventListener("click", runDomainCheck);
  }

  // Theme toggle
  if (themeToggle) {
    themeToggle.addEventListener("click", toggleTheme);
  }

  // Search Modal (Ctrl+K)
  if (searchTrigger && searchModal) {
    searchTrigger.addEventListener("click", () => searchModal.classList.add("active"));
  }

  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "k") {
      e.preventDefault();
      if (searchModal) searchModal.classList.toggle("active");
    }
    if (e.key === "Escape" && searchModal) {
      searchModal.classList.remove("active");
    }
  });

  if (searchModal) {
    searchModal.addEventListener("click", (e) => {
      if (e.target === searchModal) searchModal.classList.remove("active");
    });
  }

  // Accordion setup
  const faqQuestions = document.querySelectorAll(".faq-question");
  faqQuestions.forEach(btn => {
    btn.addEventListener("click", () => {
      const item = btn.parentElement;
      item.classList.toggle("open");
    });
  });

  // Supabase real-time listener binding
  if (typeof subscribeToDomainChecks === "function") {
    subscribeToDomainChecks(handleRealtimeUpdate);
  }
}

async function runDomainCheck() {
  const urlInput = document.getElementById("urlInput");
  const processBtn = document.getElementById("processBtn");
  const spinner = document.getElementById("btnSpinner");
  const btnText = document.getElementById("btnText");
  const outputPanel = document.getElementById("outputPanel");
  const resultsBody = document.getElementById("resultsTableBody");

  const rawValue = urlInput.value.trim();
  if (!rawValue) {
    alert("Please enter at least 1 domain URL.");
    return;
  }

  // Parse lines or comma separated values
  let domains = rawValue
    .split(/[\n,]/)
    .map(d => d.trim())
    .filter(d => d.length > 0);

  if (domains.length > 10) {
    domains = domains.slice(0, 10);
    alert("Limiting check to the first 10 URLs.");
  }

  // Show loading state
  processBtn.disabled = true;
  if (spinner) spinner.style.display = "inline-block";
  if (btnText) btnText.textContent = "Processing Domains...";

  try {
    const response = await fetch(`${API_BASE_URL}/api/check-domains`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ domains: domains })
    });

    if (!response.ok) {
      throw new Error(`Server returned status ${response.status}`);
    }

    const json = await response.json();
    if (json.success && json.data) {
      lastCheckResults = json.data;
      renderResultsTable(json.data);
      if (outputPanel) {
        outputPanel.classList.add("active");
        setTimeout(() => {
          outputPanel.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 100);
      }
    } else {
      alert("Failed to retrieve domain information.");
    }
  } catch (err) {
    console.error("API error:", err);
    alert("Unable to connect to backend service. Please verify server is active.");
  } finally {
    processBtn.disabled = false;
    if (spinner) spinner.style.display = "none";
    if (btnText) btnText.textContent = "Check Domain Age";
  }
}

function renderResultsTable(results) {
  const tableBody = document.getElementById("resultsTableBody");
  if (!tableBody) return;

  tableBody.innerHTML = "";

  results.forEach(item => {
    const tr = document.createElement("tr");

    const domainCell = `
      <td class="domain-cell">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10"></circle>
          <line x1="2" y1="12" x2="22" y2="12"></line>
          <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
        </svg>
        ${escapeHtml(item.domain)}
      </td>
    `;

    const ageCell = `
      <td>
        <span class="age-badge">${escapeHtml(item.age_string)}</span>
      </td>
    `;

    const createdCell = `<td>${escapeHtml(item.creation_date)}</td>`;
    const expiryCell = `<td>${escapeHtml(item.expiration_date)}</td>`;
    const registrarCell = `<td>${escapeHtml(item.registrar)}</td>`;

    tr.innerHTML = domainCell + ageCell + createdCell + expiryCell + registrarCell;
    tableBody.appendChild(tr);
  });
}



function toggleTheme() {
  const currentTheme = document.documentElement.getAttribute("data-theme");
  const newTheme = currentTheme === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", newTheme);
  localStorage.setItem("theme", newTheme);
}

function handleRealtimeUpdate(record) {
  const realtimeText = document.getElementById("realtimeText");
  if (realtimeText && record.domain) {
    realtimeText.textContent = `Latest check: ${record.domain} (${record.age_string})`;
  }
}

function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
