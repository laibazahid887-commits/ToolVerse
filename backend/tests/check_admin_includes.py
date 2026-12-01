import os
import re

admin_dir = 'frontend/admin'
components_dir = 'frontend/admin/components'

sections = [d for d in os.listdir(admin_dir) if os.path.isdir(os.path.join(admin_dir, d)) and d != 'components']

print("=== CHECKING MISSING COMPONENT INCLUDES ===")
for s in sorted(sections):
    index_path = os.path.join(admin_dir, s, 'index.html')
    if not os.path.exists(index_path):
        print(f"[-] {s}: No index.html!")
        continue
    with open(index_path, 'r', encoding='utf-8') as f:
        content = f.read()
    includes = set(re.findall(r'include\s+[\'"]admin/components/' + re.escape(s) + r'/([^\'"]+)[\'"]', content))
    comp_s_dir = os.path.join(components_dir, s)
    if os.path.exists(comp_s_dir):
        all_comps = set(f for f in os.listdir(comp_s_dir) if f.endswith('.html'))
        missing = all_comps - includes
        if missing:
            print(f"[*] {s}: {len(missing)} components NOT included in index.html: {missing}")
        else:
            print(f"[+] {s}: All {len(all_comps)} components included.")
    else:
        print(f"[ ] {s}: No separate components directory")
