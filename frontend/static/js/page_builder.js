// ToolVerse Admin - Page Builder Client JS

function openAddSectionModal() {
    document.getElementById('addSectionModal').classList.remove('hidden');
}

function closeAddSectionModal() {
    document.getElementById('addSectionModal').classList.add('hidden');
}

function addNewComponent(name, icon) {
    const list = document.getElementById('sectionList');
    if (!list) return;

    const newDiv = document.createElement('div');
    newDiv.className = 'section-item p-3.5 rounded-2xl bg-slate-900/80 border border-slate-800 flex items-center justify-between cursor-pointer hover:border-indigo-500/40 transition-all group';
    newDiv.innerHTML = `
        <div class="flex items-center gap-3">
            <span class="material-symbols-outlined text-slate-500 group-hover:text-indigo-400 text-sm cursor-grab">drag_indicator</span>
            <div class="w-8 h-8 rounded-xl bg-indigo-500/15 text-indigo-400 flex items-center justify-center font-bold text-xs">
                <span class="material-symbols-outlined text-base">${icon}</span>
            </div>
            <div>
                <div class="font-bold text-xs text-white">${name}</div>
                <div class="text-[10px] text-slate-500 font-mono">#custom-section</div>
            </div>
        </div>
        <button class="text-slate-400 hover:text-emerald-400 p-1">
            <span class="material-symbols-outlined text-base text-emerald-400">visibility</span>
        </button>
    `;
    list.appendChild(newDiv);
    closeAddSectionModal();
    const total = list.querySelectorAll('.section-item').length;
    document.getElementById('sectionCount').innerText = `${total} Active`;
    showToast(`Added new section: "${name}"`);
}

function deployPage() {
    const btn = document.getElementById('deployBtn');
    if (btn) {
        btn.innerHTML = '<span class="material-symbols-outlined text-sm animate-spin">sync</span> Deploying...';
        setTimeout(() => {
            btn.innerHTML = '<span class="material-symbols-outlined text-sm">cloud_done</span> Live';
            showToast('🎉 Page Builder layout published live!');
        }, 1000);
    }
}
