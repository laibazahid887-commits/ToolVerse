// ToolVerse Admin - Dynamic Modular Tools & Pricing Manager Client JS

let currentCategory = 'all';
let currentPriceType = 'all';
let searchQuery = '';
let editingToolId = null;

function filterCategory(cat, element) {
    currentCategory = cat;
    document.querySelectorAll('.cat-pill').forEach(btn => {
        btn.classList.remove('active');
    });
    if (element) {
        element.classList.add('active');
    }
    fetchTools();
}

function filterPriceType(type, element) {
    currentPriceType = type;
    document.querySelectorAll('.price-filter-pill').forEach(btn => {
        btn.classList.remove('active');
    });
    if (element) {
        element.classList.add('active');
    }
    fetchTools();
}

function handleSearch(e) {
    searchQuery = e.target.value;
    fetchTools();
}

function fetchTools() {
    const url = `/api/tools?category=${encodeURIComponent(currentCategory)}&search=${encodeURIComponent(searchQuery)}`;
    fetch(url)
        .then(res => res.json())
        .then(res => {
            if (res.success && res.data) {
                let tools = res.data.tools;
                if (currentPriceType !== 'all') {
                    tools = tools.filter(t => (t.price_type || 'Free').toLowerCase() === currentPriceType.toLowerCase());
                }
                renderToolsTable(tools);
            }
        })
        .catch(err => console.error("Failed to load tools", err));
}

window.toolsCache = {};

function renderToolsTable(tools) {
    const tbody = document.getElementById('toolsTableBody');
    if (!tbody) return;
    tbody.innerHTML = '';
    window.toolsCache = {};

    if (!tools || tools.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="8" class="py-12 px-4 text-center text-[#625B70] dark:text-[#C4BDD3]/70 font-mono text-xs">
                    No tools matching your selected filters.
                </td>
            </tr>
        `;
        return;
    }

    tools.forEach(t => {
        window.toolsCache[t.id] = t;
        const row = document.createElement('tr');
        row.className = 'group hover:bg-[#F0EBFA]/50 dark:hover:bg-[#2A2338]/40 transition-colors';
        const isActive = t.is_active;
        const isVisible = t.is_visible;
        const priceType = t.price_type || 'Free';
        const price = t.price || '$0';
        const isFeatured = !!t.is_featured;

        let priceBadgeClass = 'bg-emerald-500/10 border-emerald-500/20 text-emerald-600 dark:text-emerald-400 hover:bg-emerald-500/20';
        if (priceType === 'Pro') {
            priceBadgeClass = 'bg-[#F0EBFA] border-[#8B6CCF]/30 text-[#8B6CCF] dark:bg-[#302541] dark:border-[#A78BFA]/30 dark:text-[#A78BFA] hover:bg-[#EAE4F8] dark:hover:bg-[#393248]';
        } else if (priceType === 'Freemium') {
            priceBadgeClass = 'bg-amber-500/10 border-amber-500/25 text-amber-600 dark:text-amber-400 hover:bg-amber-500/20';
        }

        row.innerHTML = `
            <td class="font-mono text-[#625B70] dark:text-[#C4BDD3]/70 text-[11px]">${t.id}</td>
            <td>
                <div class="flex items-center gap-3">
                    <div class="admin-icon-badge">
                        <span class="material-symbols-outlined text-base">${t.icon || 'build'}</span>
                    </div>
                    <div class="min-w-0 max-w-[220px]">
                        <div class="font-bold ${isActive ? 'text-[#292337] dark:text-[#F4EFFA]' : 'text-[#625B70] dark:text-[#C4BDD3]/50 line-through'} group-hover:text-[#087F8C] dark:group-hover:text-[#48D9E8] transition-colors flex items-center gap-1.5 truncate">
                            <span class="truncate">${t.name}</span>
                            ${isFeatured ? '<span class="px-1.5 py-0.5 rounded bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20 text-[9px] font-mono font-bold flex-shrink-0">POPULAR</span>' : ''}
                        </div>
                        <div class="text-[10px] text-[#625B70] dark:text-[#C4BDD3]/70 font-mono truncate">/${t.slug} • v${t.version || '1.0.0'}</div>
                    </div>
                </div>
            </td>
            <td class="text-[#292337] dark:text-[#F4EFFA] font-medium">${t.category}</td>
            
            <!-- Pricing Model Column -->
            <td>
                <button onclick="openPricingModalById('${t.id}')" class="group/price flex items-center gap-1.5 px-2.5 py-1 rounded-xl border transition-all text-left cursor-pointer ${priceBadgeClass}" title="Click to Change Price">
                    <span class="font-mono font-bold">${price}</span>
                    <span class="text-[10px] opacity-80 font-sans">(${priceType})</span>
                    <span class="material-symbols-outlined text-xs opacity-0 group-hover/price:opacity-100 transition-opacity">edit</span>
                </button>
            </td>

            <td class="font-mono text-emerald-600 dark:text-emerald-400 font-bold">${t.speed || '0.02ms'}</td>
            <td class="text-center">
                <button onclick="toggleToolActive('${t.id}')" class="px-2.5 py-1 rounded-full font-mono text-[10px] font-bold border transition-all cursor-pointer ${isActive ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/25 hover:bg-emerald-500/20' : 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/25 hover:bg-rose-500/20'}">
                    ${isActive ? 'ACTIVE' : 'INACTIVE'}
                </button>
            </td>
            <td class="text-center">
                <button onclick="toggleToolVisible('${t.id}')" class="p-1 rounded-lg text-xs transition-colors cursor-pointer ${isVisible ? 'text-[#087F8C] dark:text-[#48D9E8] hover:scale-110' : 'text-[#625B70] dark:text-[#C4BDD3]/50 hover:text-[#292337]'}" title="${isVisible ? 'Visible to Users' : 'Hidden from Users'}">
                    <span class="material-symbols-outlined text-base">${isVisible ? 'visibility' : 'visibility_off'}</span>
                </button>
            </td>
            <td class="text-right space-x-1.5 whitespace-nowrap">
                <button onclick="openPricingModalById('${t.id}')" class="p-1.5 rounded-lg bg-[#F0EBFA] hover:bg-[#EAE4F8] text-[#087F8C] dark:bg-[#302541] dark:hover:bg-[#393248] dark:text-[#48D9E8] transition-colors cursor-pointer border border-[#E0D7F0] dark:border-[#393248]" title="Set Tool Price & Features"><span class="material-symbols-outlined text-sm">payments</span></button>
                <button onclick="openEditToolModalById('${t.id}')" class="p-1.5 rounded-lg bg-[#F0EBFA] hover:bg-[#EAE4F8] text-[#8B6CCF] dark:bg-[#302541] dark:hover:bg-[#393248] dark:text-[#A78BFA] transition-colors cursor-pointer border border-[#E0D7F0] dark:border-[#393248]" title="Edit Tool Info"><span class="material-symbols-outlined text-sm">edit</span></button>
                <a href="/tool/${t.slug}" target="_blank" class="p-1.5 rounded-lg bg-[#F0EBFA] hover:bg-[#EAE4F8] text-[#625B70] dark:bg-[#302541] dark:hover:bg-[#393248] dark:text-[#C4BDD3] transition-colors cursor-pointer border border-[#E0D7F0] dark:border-[#393248] inline-block" title="Open Public Page"><span class="material-symbols-outlined text-sm">open_in_new</span></a>
            </td>
        `;
        tbody.appendChild(row);
    });
}


function rescanToolsDirectory() {
    const btn = document.getElementById('rescanBtn');
    if (btn) btn.innerHTML = '<span class="material-symbols-outlined text-sm animate-spin">sync</span> Scanning...';

    fetch('/api/tools/rescan', { method: 'POST' })
        .then(res => res.json())
        .then(res => {
            if (btn) btn.innerHTML = '<span class="material-symbols-outlined text-sm text-indigo-400">autorenew</span><span>Rescan /tools</span>';
            if (res.success) {
                showToast(`🚀 Auto-Discovery complete! Discovered: ${res.details.discovered} tools.`);
                fetchTools();
            }
        })
        .catch(err => {
            if (btn) btn.innerHTML = '<span class="material-symbols-outlined text-sm text-indigo-400">autorenew</span><span>Rescan /tools</span>';
            showToast('Failed to rescan directory', 'error');
        });
}

function toggleToolActive(toolId) {
    fetch(`/api/tools/${toolId}/toggle-active`, { method: 'POST' })
        .then(res => res.json())
        .then(res => {
            if (res.success) {
                showToast(res.message);
                fetchTools();
            }
        });
}

function toggleToolVisible(toolId) {
    fetch(`/api/tools/${toolId}/toggle-visible`, { method: 'POST' })
        .then(res => res.json())
        .then(res => {
            if (res.success) {
                showToast(res.message);
                fetchTools();
            }
        });
}

// --- PRICING MODAL FUNCTIONS ---

function openPricingModalById(toolId) {
    const t = (window.toolsCache && window.toolsCache[toolId]) || {};
    openPricingModal(
        t.id || toolId,
        t.name || toolId,
        t.price_type || 'Free',
        t.price || '$0',
        t.price_period || 'free',
        t.price_features || '',
        !!t.is_featured
    );
}

function openPricingModal(toolId, toolName, priceType, price, period, features, isFeatured) {
    document.getElementById('pricingToolId').value = toolId;
    document.getElementById('pricingToolTitle').innerText = `${toolName} (${toolId})`;
    document.getElementById('pricingPriceVal').value = price || '$0';
    document.getElementById('pricingPeriodVal').value = period || 'free';
    document.getElementById('pricingFeaturesVal').value = features || '';
    document.getElementById('pricingIsFeatured').checked = isFeatured;

    // Set radio buttons
    const radios = document.getElementsByName('modalPriceType');
    for (let r of radios) {
        if (r.value.toLowerCase() === (priceType || 'Free').toLowerCase()) {
            r.checked = true;
        }
    }

    document.getElementById('toolPricingModal').classList.remove('hidden');
}

function closePricingModal() {
    document.getElementById('toolPricingModal').classList.add('hidden');
}

function updatePricingFormState(type) {
    const priceInput = document.getElementById('pricingPriceVal');
    const periodSelect = document.getElementById('pricingPeriodVal');
    if (type === 'Free') {
        priceInput.value = '$0';
        periodSelect.value = 'free';
    } else if (type === 'Freemium') {
        if (priceInput.value === '$0') priceInput.value = '$4.99';
        periodSelect.value = '/mo';
    } else if (type === 'Pro') {
        if (priceInput.value === '$0' || priceInput.value === '$4.99') priceInput.value = '$9';
        periodSelect.value = '/mo';
    }
}

function saveToolPricing(e) {
    e.preventDefault();
    const toolId = document.getElementById('pricingToolId').value;
    const radios = document.getElementsByName('modalPriceType');
    let priceType = 'Free';
    for (let r of radios) {
        if (r.checked) priceType = r.value;
    }
    const price = document.getElementById('pricingPriceVal').value.trim();
    const pricePeriod = document.getElementById('pricingPeriodVal').value;
    const priceFeatures = document.getElementById('pricingFeaturesVal').value.trim();
    const isFeatured = document.getElementById('pricingIsFeatured').checked;

    fetch(`/api/tools/${toolId}/pricing`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            price_type: priceType,
            price: price,
            price_period: pricePeriod,
            price_features: priceFeatures,
            is_featured: isFeatured
        })
    })
    .then(res => res.json())
    .then(res => {
        if (res.success) {
            showToast(`💳 ${res.message}`);
            closePricingModal();
            fetchTools();
        } else {
            showToast('Failed to save pricing', 'error');
        }
    })
    .catch(err => showToast('Error saving pricing', 'error'));
}

// --- EDIT & TEST MODALS ---

function openEditToolModalById(toolId) {
    const t = (window.toolsCache && window.toolsCache[toolId]) || {};
    openEditToolModal(
        t.id || toolId,
        t.name || toolId,
        t.description || '',
        t.category || 'General',
        t.icon || 'build'
    );
}

function openEditToolModal(id, name, desc, cat, icon) {
    editingToolId = id;
    document.getElementById('editToolName').value = name;
    document.getElementById('editToolDesc').value = desc || '';
    document.getElementById('editToolCategory').value = cat;
    document.getElementById('editToolIcon').value = icon || 'build';
    document.getElementById('editToolModal').classList.remove('hidden');
}


function closeEditToolModal() {
    document.getElementById('editToolModal').classList.add('hidden');
}

function saveEditTool(e) {
    e.preventDefault();
    if (!editingToolId) return;
    const payload = {
        name: document.getElementById('editToolName').value,
        description: document.getElementById('editToolDesc').value,
        category: document.getElementById('editToolCategory').value,
        icon: document.getElementById('editToolIcon').value
    };

    fetch(`/api/tools/${editingToolId}/edit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    })
    .then(res => res.json())
    .then(res => {
        if (res.success) {
            showToast('Tool updated successfully!');
            closeEditToolModal();
            fetchTools();
        }
    });
}
