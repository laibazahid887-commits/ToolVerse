import os
import re
from pathlib import Path

TOOLS_DIR = Path(r"c:\Users\HP\OneDrive\Desktop\TOOLSHOPE\ToolVerse_Admin_Screens\tools\Online PDF Tools")

def inspect_tools():
    results = []
    for tool_folder in sorted(TOOLS_DIR.iterdir()):
        if not tool_folder.is_dir():
            continue
        
        tool_name = tool_folder.name
        info = {
            "name": tool_name,
            "has_backend": (tool_folder / "backend" / "app.py").exists(),
            "has_frontend": (tool_folder / "frontend" / "index.html").exists(),
            "has_workspace": (tool_folder / "workspace.html").exists(),
            "assets": [],
            "sample_refs": [],
            "fetch_urls": []
        }
        
        # Check assets folder
        assets_dir = tool_folder / "frontend" / "assets"
        if assets_dir.exists():
            info["assets"] = [f.name for f in assets_dir.iterdir() if f.is_file()]
            
        # Check frontend JS & HTML for sample buttons and fetches
        js_file = tool_folder / "frontend" / "js" / "app.js"
        html_file = tool_folder / "frontend" / "index.html"
        
        text = ""
        if js_file.exists():
            text += js_file.read_text(encoding="utf-8", errors="ignore")
        if html_file.exists():
            text += "\n" + html_file.read_text(encoding="utf-8", errors="ignore")
            
        # Find sample button IDs or references
        sample_matches = re.findall(r'(\b[a-zA-Z0-9_-]*sample[a-zA-Z0-9_-]*\b)', text, re.IGNORECASE)
        info["sample_refs"] = sorted(list(set(sample_matches)))
        
        # Find fetch calls
        fetch_matches = re.findall(r'fetch\([\'"`]([^\'"`]+)[\'"`]', text)
        info["fetch_urls"] = sorted(list(set(fetch_matches)))
        
        results.append(info)
        
    for r in results:
        print(f"=== {r['name']} ===")
        print(f"  Assets: {r['assets']}")
        print(f"  Sample Refs: {r['sample_refs']}")
        print(f"  Fetches: {r['fetch_urls']}")

if __name__ == "__main__":
    inspect_tools()
