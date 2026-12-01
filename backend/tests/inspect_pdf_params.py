import re
from pathlib import Path

tools_dir = Path("tools/Online PDF Tools")

for tool_folder in sorted(tools_dir.iterdir()):
    if not tool_folder.is_dir():
        continue
    app_file = tool_folder / "backend" / "app.py"
    if not app_file.exists():
        continue

    content = app_file.read_text(encoding="utf-8", errors="ignore")
    print(f"\n==================== {tool_folder.name} ====================")
    # find functions decorated with @app.route
    funcs = re.findall(r"@app\.route\(['\"](/api/[^'\"]+)['\"].*?\)\ndef\s+([a-zA-Z0-9_]+)\s*\((.*?)\):", content, re.DOTALL)
    for endpoint, fn_name, params in funcs:
        print(f"  {endpoint} -> def {fn_name}({params})")
        # search for request.files or request.form inside function
        fn_pattern = rf"def\s+{fn_name}\s*\(.*?\):(.*?)(?=\ndef|\Z)"
        m = re.search(fn_pattern, content, re.DOTALL)
        if m:
            body = m.group(1)[:600]
            files_used = re.findall(r"request\.files\.get(?:list)?\(['\"]([^'\"]+)['\"]\)", body) or re.findall(r"request\.files\['([^'\"]+)'\]", body)
            form_used = re.findall(r"request\.form\.get\(['\"]([^'\"]+)['\"]\)", body) or re.findall(r"request\.form\['([^'\"]+)'\]", body)
            json_used = re.findall(r"request\.json\.get\(['\"]([^'\"]+)['\"]\)", body) or re.findall(r"data\.get\(['\"]([^'\"]+)['\"]\)", body)
            if files_used:
                print(f"    files: {set(files_used)}")
            if form_used:
                print(f"    form: {set(form_used)}")
            if json_used:
                print(f"    json/data: {set(json_used)}")
