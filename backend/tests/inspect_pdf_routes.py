import sys
import os
from pathlib import Path

tools_dir = Path("tools/Online PDF Tools")
print(f"Checking directory: {tools_dir.resolve()}")

for tool_folder in sorted(tools_dir.iterdir()):
    if not tool_folder.is_dir():
        continue
    backend_dir = tool_folder / "backend"
    if not backend_dir.exists():
        print(f"[-] {tool_folder.name}: No backend dir")
        continue
    entry = None
    for cand in ["app.py", "main.py", "server.py"]:
        if (backend_dir / cand).exists():
            entry = backend_dir / cand
            break
    if not entry:
        print(f"[-] {tool_folder.name}: No entry file in {backend_dir}")
        continue

    with open(entry, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    lines = content.splitlines()
    routes = [l.strip() for l in lines if ("@app.route" in l or "@app.post" in l or "@app.get" in l or "@api_router" in l)]
    app_type = "FastAPI" if "FastAPI" in content else ("Flask" if "Flask" in content else "Unknown")
    print(f"[{app_type}] {tool_folder.name}")
    print(f"    Entry: {entry.name}")
    for r in routes:
        print(f"    {r}")
