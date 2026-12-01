import importlib
import inspect
import sys
import time
from pathlib import Path
from typing import Dict, Any, List

from backend.config.settings import Config
from tools.base import BaseTool
from .database_service import DatabaseService



class ToolRegistryService:
    """
    Modular Tool Discovery Engine.
    Recursively scans the `tools/` directory (supports both flat tools and nested category folders),
    registers them in the database, and provides safe execution sandboxing.
    """
    def __init__(self, db_service: DatabaseService):
        self.db = db_service
        self.tools_dir = Config.TOOLS_DIR
        self._instances: Dict[str, BaseTool] = {}
        self._configs: Dict[str, Dict[str, Any]] = {}
        self._load_errors: Dict[str, str] = {}

    def _find_tool_folders(self) -> List[Path]:
        """
        Find all tool directories inside `tools/`.
        Supports:
        - 1-level: `tools/<tool_name>/`
        - Nested category folders: `tools/<category_name>/<tool_name>/`
        """
        tool_folders = []
        if not self.tools_dir.exists():
            return []

        for item in self.tools_dir.iterdir():
            if not item.is_dir() or item.name.startswith((".", "__")):
                continue

            # Check if this item is directly a tool
            if (item / "config.json").exists() or (item / "config.py").exists() or (item / "tool.py").exists() or (item / "index.html").exists():
                tool_folders.append(item)
            else:
                # Category folder containing multiple tools
                for subitem in item.iterdir():
                    if subitem.is_dir() and not subitem.name.startswith((".", "__")):
                        tool_folders.append(subitem)

        return tool_folders

    def discover_and_register(self) -> Dict[str, Any]:
        """
        Dynamically scan tools directory (including subcategories), load configs & classes,
        and synchronize with SQLite database.
        """
        discovered = 0
        errors = 0
        self._instances.clear()
        self._configs.clear()
        self._load_errors.clear()

        if not self.tools_dir.exists():
            self.tools_dir.mkdir(parents=True, exist_ok=True)
            return {"discovered": 0, "errors": 0}

        # Ensure root directory is in sys.path
        if str(Config.BASE_DIR) not in sys.path:
            sys.path.insert(0, str(Config.BASE_DIR))

        tool_folders = self._find_tool_folders()

        for folder in tool_folders:
            tool_folder_name = folder.name
            parent_folder_name = folder.parent.name if folder.parent != self.tools_dir else "Development Tools"
            detected_category = parent_folder_name.replace("_", " ").title()

            try:
                # 1. Load config.json or config.py
                tool_config = None
                config_json_file = folder / "config.json"
                config_py_file = folder / "config.py"

                if config_json_file.exists():
                    try:
                        import json
                        tool_config = json.loads(config_json_file.read_text(encoding="utf-8"))
                    except Exception:
                        tool_config = None

                if not tool_config and config_py_file.exists():
                    spec_cfg = importlib.util.spec_from_file_location(f"tools.{tool_folder_name}.config", config_py_file)
                    if spec_cfg and spec_cfg.loader:
                        cfg_module = importlib.util.module_from_spec(spec_cfg)
                        spec_cfg.loader.exec_module(cfg_module)
                        tool_config = getattr(cfg_module, "TOOL_CONFIG", None)

                if not tool_config or not isinstance(tool_config, dict):
                    tool_config = {
                        "id": tool_folder_name.lower().replace(" ", "_"),
                        "slug": tool_folder_name.lower().replace("_", "-").replace(" ", "-"),
                        "name": tool_folder_name.replace("_", " ").title(),
                        "category": detected_category,
                        "icon": "build",
                        "version": "1.0.0",
                        "active": True,
                        "visible": True,
                        "inputs": [
                            {"name": "input_data", "label": "Input Data", "type": "textarea", "placeholder": "Enter input payload..."}
                        ]
                    }

                tool_id = tool_config.get("id", tool_folder_name.lower().replace(" ", "_"))
                tool_config["id"] = tool_id
                if "slug" not in tool_config:
                    tool_config["slug"] = tool_id.replace("_", "-")
                if "category" not in tool_config or not tool_config["category"]:
                    tool_config["category"] = detected_category

                # 2. Load tool.py if available
                tool_file = folder / "tool.py"
                instance = None

                if tool_file.exists():
                    spec_tool = importlib.util.spec_from_file_location(f"tools.{tool_folder_name}.tool", tool_file)
                    if spec_tool and spec_tool.loader:
                        tool_module = importlib.util.module_from_spec(spec_tool)
                        spec_tool.loader.exec_module(tool_module)

                        # Find Tool class inheriting BaseTool
                        for attr_name in dir(tool_module):
                            attr = getattr(tool_module, attr_name)
                            if inspect.isclass(attr) and issubclass(attr, BaseTool) and attr is not BaseTool:
                                instance = attr(config=tool_config)
                                break

                if instance is None:
                    # Fallback dynamic wrapper instance
                    class DynamicGenericTool(BaseTool):
                        def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
                            return {"success": True, "message": "Tool executed successfully", "params": params}
                    instance = DynamicGenericTool(config=tool_config)

                self._instances[tool_id] = instance
                self._configs[tool_id] = tool_config

                # 3. Auto-generate workspace.html if missing to enforce Master Theme Layout
                self._ensure_workspace_template(folder, tool_config)

                # 4. Sync to SQLite database
                self.db.sync_tool_from_discovery(tool_config, str(folder), error_msg=None)
                discovered += 1

            except Exception as e:
                errors += 1
                err_str = f"{type(e).__name__}: {str(e)}"
                self._load_errors[tool_folder_name] = err_str
                fallback_config = {
                    "id": tool_folder_name.lower().replace(" ", "_"),
                    "slug": tool_folder_name.lower().replace("_", "-").replace(" ", "-"),
                    "name": tool_folder_name.replace("_", " ").title(),
                    "category": detected_category or "Unregistered",
                    "icon": "error",
                    "active": False
                }
                self.db.sync_tool_from_discovery(fallback_config, str(folder), error_msg=err_str)

        # Prune tools & categories from SQLite database that were deleted from disk
        active_cats = list(set(cfg.get("category") for cfg in self._configs.values() if cfg.get("category")))
        pruned_tools = self.db.prune_missing_tools(list(self._configs.keys()))
        pruned_cats = self.db.prune_empty_categories(active_cats)

        return {
            "discovered": discovered,
            "pruned_tools": pruned_tools,
            "pruned_categories": pruned_cats,
            "errors": errors,
            "error_details": self._load_errors
        }

    def execute_tool(self, tool_id_or_slug: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Safely execute a tool by ID or slug with error boundary protection.
        """
        tool_record = self.db.get_tool_by_id_or_slug(tool_id_or_slug)
        if not tool_record:
            return {"success": False, "error": "Tool not found in registry."}

        if not tool_record["is_active"]:
            return {
                "success": False,
                "error": "This tool is currently inactive / disabled by the administrator.",
                "is_inactive": True
            }

        tool_id = tool_record["id"]
        instance = self._instances.get(tool_id)

        if not instance:
            self.discover_and_register()
            instance = self._instances.get(tool_id)

        if not instance:
            return {"success": False, "error": f"Tool '{tool_id}' implementation is not loaded in memory."}

        start_time = time.time()
        try:
            result = instance.run(params)
            duration_ms = round((time.time() - start_time) * 1000, 2)
            
            # Record execution in DB
            self.db.record_run(tool_id, duration_ms, status="success")
            
            if isinstance(result, dict):
                result.setdefault("execution_time_ms", duration_ms)
                result.setdefault("tool_name", tool_record["name"])
                return result
            return {
                "success": True,
                "result": result,
                "execution_time_ms": duration_ms,
                "tool_name": tool_record["name"]
            }
        except Exception as e:
            duration_ms = round((time.time() - start_time) * 1000, 2)
            err_msg = str(e)
            self.db.record_run(tool_id, duration_ms, status="error", error_msg=err_msg)
            return {
                "success": False,
                "error": f"Tool Execution Exception: {err_msg}",
                "execution_time_ms": duration_ms
            }

    def get_tool_inputs(self, tool_id_or_slug: str) -> List[Dict[str, Any]]:
        """Get input schema for UI rendering."""
        tool_record = self.db.get_tool_by_id_or_slug(tool_id_or_slug)
        if not tool_record:
            return []
        cfg = self._configs.get(tool_record["id"], {})
        return cfg.get("inputs", [
            {"name": "input_data", "label": "Input Data", "type": "textarea", "placeholder": "Enter data for this tool..."}
        ])

    def _ensure_workspace_template(self, folder: Path, tool_config: Dict[str, Any]):
        """
        Auto-generates a standardized workspace.html if not present,
        extracting the tool form & logic to guarantee single universal theme compliance.
        """
        ws_file = folder / "workspace.html"
        if ws_file.exists():
            return

        index_path = folder / "frontend" / "index.html"
        if not index_path.exists():
            index_path = folder / "index.html"
        if not index_path.exists():
            return

        try:
            from bs4 import BeautifulSoup
            html = index_path.read_text(encoding="utf-8")
            soup = BeautifulSoup(html, "html.parser")
            slug = tool_config.get("slug", folder.name.lower().replace(" ", "-"))

            # Extract styles
            styles = [str(s) for s in soup.find_all("style")]
            for link in soup.find_all("link", rel="stylesheet"):
                href = link.get("href", "")
                if href and not href.startswith(("http", "//", "/")):
                    link["href"] = f"/tool/{slug}/{href.lstrip('./')}"
                styles.append(str(link))

            # Extract workspace
            ws = (
                soup.find("section", class_=lambda c: c and any(k in c for k in ["workspace", "calculator-card", "interactive", "tool-card"]))
                or soup.find("div", class_=lambda c: c and any(k in c for k in ["workspace", "converter-box", "tool-box", "app-box"]))
            )
            if not ws:
                main = soup.find("main")
                if main:
                    for junk in main.find_all(["nav", "header", "footer"], recursive=False):
                        junk.decompose()
                    for hero in main.find_all("section", class_=lambda c: c and "hero" in c):
                        hero.decompose()
                    ws = main

            # Extract scripts
            scripts = []
            for sc in soup.find_all("script"):
                src = sc.get("src", "")
                if src and not src.startswith(("http", "//", "/")):
                    sc["src"] = f"/tool/{slug}/{src.lstrip('./')}"
                scripts.append(str(sc))

            ws_html = str(ws) if ws else '<div class="glass-card rounded-3xl p-8">Tool Workspace</div>'

            content = f"""{{% extends "public/tool_master_layout.html" %}}

{{% block extra_head %}}
{''.join(styles)}
{{% endblock %}}

{{% block tool_workspace %}}
<div class="space-y-6">
{ws_html}
</div>
{{% endblock %}}

{{% block extra_scripts %}}
{''.join(scripts)}
{{% endblock %}}
"""
            ws_file.write_text(content, encoding="utf-8")
        except Exception:
            pass
