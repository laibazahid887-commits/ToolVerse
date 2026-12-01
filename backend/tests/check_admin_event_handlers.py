import os
import re

admin_dir = 'frontend/admin'
js_dir = 'frontend/static/js'

# Gather all HTML files
html_files = []
for root, dirs, files in os.walk(admin_dir):
    for f in files:
        if f.endswith('.html'):
            html_files.append(os.path.join(root, f))

# Gather all JS files + inline scripts
all_js_content = ""
for root, dirs, files in os.walk(js_dir):
    for f in files:
        if f.endswith('.js'):
            with open(os.path.join(root, f), 'r', encoding='utf-8', errors='ignore') as jf:
                all_js_content += "\n" + jf.read()

for hf in html_files:
    with open(hf, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
        # Find script tags
        scripts = re.findall(r'<script(?:\s+[^>]*)?>(.*?)</script>', content, re.DOTALL)
        for s in scripts:
            all_js_content += "\n" + s

# Find all function definitions in all_js_content
js_functions = set(re.findall(r'function\s+([a-zA-Z0-9_]+)\s*\(', all_js_content))
js_functions.update(re.findall(r'(?:window\.)?([a-zA-Z0-9_]+)\s*=\s*(?:async\s*)?function', all_js_content))
js_functions.update(re.findall(r'(?:const|let|var)\s+([a-zA-Z0-9_]+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>', all_js_content))
js_functions.update(re.findall(r'window\.([a-zA-Z0-9_]+)\s*=', all_js_content))

# Built-in or standard DOM methods to ignore
builtins = {'event', 'this', 'alert', 'confirm', 'prompt', 'preventDefault', 'stopPropagation', 'submit', 'reset', 'requestSubmit', 'focus', 'click', 'reload', 'history', 'close', 'open'}

print("=== CHECKING ONCLICK & ONSUBMIT HANDLERS IN ADMIN HTML ===")
missing_handlers = []
for hf in html_files:
    with open(hf, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Find onclick="func(...)" and onsubmit="func(...)"
    handlers = re.findall(r'(?:onclick|onsubmit|onchange|oninput)\s*=\s*[\'"]([^\'"]+)[\'"]', content)
    for h in handlers:
        # Extract function call name: e.g. "saveGlobalSeo(event)" -> "saveGlobalSeo"
        # Skip inline statements like "this.classList.toggle(...)" or "event.preventDefault(); func()"
        calls = re.findall(r'([a-zA-Z0-9_]+)\s*\(', h)
        for c in calls:
            if c not in builtins and not hasattr(__builtins__, c):
                if c not in js_functions:
                    missing_handlers.append((hf, c, h))

if missing_handlers:
    print(f"Found {len(missing_handlers)} missing or unresolved handler calls:")
    for file, fn, full in sorted(set(missing_handlers)):
        rel = os.path.relpath(file, 'frontend')
        print(f"  [-] {rel}: '{fn}' in '{full[:60]}'")
else:
    print("All event handlers matched defined functions!")
