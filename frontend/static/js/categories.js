// ToolVerse Admin - Categories Client JS

let currentlyEditingRow = null;

function openNewCategoryModal() {
    currentlyEditingRow = null;
    document.getElementById('catModalTitle').innerText = 'Create Category Hub';
    document.getElementById('catName').value = '';
    document.getElementById('catSlug').value = '';
    document.getElementById('catIcon').value = 'folder';
    document.getElementById('catCount').value = '0';
    const descInput = document.getElementById('catDesc');
    if (descInput) descInput.value = '';
    document.getElementById('catStatus').value = 'Active';
    document.getElementById('categoryModal').classList.remove('hidden');
}

function closeCategoryModal() {
    document.getElementById('categoryModal').classList.add('hidden');
    currentlyEditingRow = null;
}

// Auto-fill slug as name is typed if creating new
document.addEventListener('DOMContentLoaded', () => {
    const nameInput = document.getElementById('catName');
    const slugInput = document.getElementById('catSlug');
    if (nameInput && slugInput) {
        nameInput.addEventListener('input', () => {
            if (!currentlyEditingRow) {
                const val = nameInput.value.trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
                slugInput.value = val ? `/categories/${val}` : '';
            }
        });
    }
});

function editCategory(btn, id) {
    const row = btn.closest('tr');
    currentlyEditingRow = { btn, id, row };
    document.getElementById('catModalTitle').innerText = 'Edit Category Hub';
    document.getElementById('catName').value = row.querySelector('.cat-name') ? row.querySelector('.cat-name').innerText.trim() : '';
    document.getElementById('catSlug').value = row.querySelector('.cat-slug') ? row.querySelector('.cat-slug').innerText.trim() : '';
    document.getElementById('catIcon').value = row.querySelector('.cat-icon-text') ? row.querySelector('.cat-icon-text').innerText.trim() : 'folder';
    document.getElementById('catCount').value = parseInt(row.querySelector('.cat-count') ? row.querySelector('.cat-count').innerText : '0') || 0;
    
    const descElem = row.querySelector('.cat-desc');
    const descInput = document.getElementById('catDesc');
    if (descInput) {
        descInput.value = descElem ? descElem.innerText.trim() : '';
    }
    
    const statusElem = row.querySelector('.cat-status');
    document.getElementById('catStatus').value = statusElem ? statusElem.innerText.trim() : 'Active';
    
    document.getElementById('categoryModal').classList.remove('hidden');
}

function deleteCategory(catId, catName) {
    if (!confirm(`Are you sure you want to delete category "${catName}"?\nTools assigned to this category will be reallocated safely.`)) {
        return;
    }

    fetch(`/api/categories/${catId}`, {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' }
    })
    .then(res => res.json())
    .then(res => {
        if (res.success) {
            showToast(`🗑️ Category "${catName}" deleted!`);
            setTimeout(() => window.location.reload(), 350);
        } else {
            showToast(res.message || 'Failed to delete category', 'error');
        }
    })
    .catch(() => showToast('Error deleting category', 'error'));
}

function saveCategoryModal() {
    const name = document.getElementById('catName').value.trim();
    let slug = document.getElementById('catSlug').value.trim();
    const icon = document.getElementById('catIcon').value.trim() || 'folder';
    const descInput = document.getElementById('catDesc');
    const description = descInput ? descInput.value.trim() : '';
    const status = document.getElementById('catStatus').value || 'Active';

    if (!name) {
        showToast('Please enter a Category Hub Name', 'error');
        return;
    }

    if (!slug) {
        const cleanName = name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
        slug = `/categories/${cleanName}`;
    }

    const payload = { name, slug, icon, description, status };

    if (currentlyEditingRow && currentlyEditingRow.id) {
        // Edit existing category - persist to SQLite
        fetch(`/api/categories/${currentlyEditingRow.id}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        .then(res => res.json())
        .then(res => {
            if (res.success) {
                showToast(`✅ Category "${name}" updated successfully!`);
                closeCategoryModal();
                setTimeout(() => window.location.reload(), 350);
            } else {
                showToast(res.message || 'Failed to update category', 'error');
            }
        })
        .catch(err => {
            showToast('Error communicating with server', 'error');
        });
    } else {
        // Create new category - persist to SQLite
        fetch('/api/categories', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        .then(res => res.json())
        .then(res => {
            if (res.success) {
                showToast(`🎉 Created new category hub: "${name}"!`);
                closeCategoryModal();
                setTimeout(() => window.location.reload(), 350);
            } else {
                showToast(res.message || 'Failed to create category', 'error');
            }
        })
        .catch(() => {
            showToast('Error communicating with server', 'error');
        });
    }
}

function toggleNavVis(catId, checked) {
    fetch(`/api/categories/${catId}/visibility`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ show_in_nav: checked })
    })
    .then(res => res.json())
    .then(res => {
        if (res.success) {
            showToast(`Hub #${catId} header navigation visibility updated!`);
        } else {
            showToast(res.message || 'Failed to update visibility', 'error');
        }
    })
    .catch(() => {
        showToast('Error communicating with server', 'error');
    });
}

function filterCategories(query) {
    const q = (query || '').toLowerCase().trim();
    const rows = document.querySelectorAll('#categoryTableBody tr');
    let visibleCount = 0;
    rows.forEach(row => {
        const name = row.querySelector('.cat-name') ? row.querySelector('.cat-name').innerText.toLowerCase() : '';
        const slug = row.querySelector('.cat-slug') ? row.querySelector('.cat-slug').innerText.toLowerCase() : '';
        const desc = row.querySelector('.cat-desc') ? row.querySelector('.cat-desc').innerText.toLowerCase() : '';
        if (!q || name.includes(q) || slug.includes(q) || desc.includes(q)) {
            row.style.display = '';
            visibleCount++;
        } else {
            row.style.display = 'none';
        }
    });

    const countElem = document.getElementById('filteredCatCount');
    if (countElem) {
        countElem.innerText = visibleCount;
    }
}
