import os
import re
from pathlib import Path

TOOLS_DIR = Path(r"c:\Users\HP\OneDrive\Desktop\TOOLSHOPE\ToolVerse_Admin_Screens\tools\Online PDF Tools")

def inspect_backends():
    report = []
    for d in sorted(TOOLS_DIR.iterdir()):
        if not d.is_dir():
            continue
        app_py = d / "backend" / "app.py"
        if not app_py.exists():
            report.append(f"{d.name}: NO app.py")
            continue
        
        content = app_py.read_text(encoding="utf-8", errors="ignore")
        routes = re.findall(r'@app\.route\([\'"]([^\'"]+)[\'"](?:,\s*methods=\[([^\]]+)\])?', content)
        
        form_keys = re.findall(r'request\.(?:form|files)\.get\([\'"]([^\'"]+)[\'"]', content)
        form_keys += re.findall(r'request\.files\[[\'"]([^\'"]+)[\'"]\]', content)
        form_keys += re.findall(r'request\.form\[[\'"]([^\'"]+)[\'"]\]', content)
        
        report.append({
            "tool": d.name,
            "slug": d.name.lower().replace(" ", "-"),
            "routes": [(r[0], r[1].replace("'", "").replace('"', '').strip() if r[1] else "GET") for r in routes],
            "params": sorted(list(set(form_keys)))
        })
        
    for item in report:
        print(f"Tool: {item['tool']} (slug: {item['slug']})")
        print(f"  Routes: {item['routes']}")
        print(f"  Params: {item['params']}")
        print()

if __name__ == "__main__":
    inspect_backends()
