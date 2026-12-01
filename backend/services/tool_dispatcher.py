import sys
import time
import importlib
import types
from pathlib import Path
from flask import Request, jsonify, Response
from starlette.testclient import TestClient

from backend.services.database_service import database_service

# Universal shim for flask_cors to prevent runtime import failures across micro-apps
try:
    import flask_cors
except ImportError:
    fake_cors = types.ModuleType("flask_cors")
    fake_cors.CORS = lambda *a, **k: None
    fake_cors.cross_origin = lambda *a, **k: (lambda f: f)
    sys.modules["flask_cors"] = fake_cors


class ToolDispatcherService:
    def __init__(self):
        self._loaded_tools = {}

    def _clear_module_cache(self, bdir: Path):
        """Clear all tool-specific submodules from sys.modules to prevent cross-tool namespace collisions."""
        for k in list(sys.modules.keys()):
            if k in ("app", "backend") or k.startswith("app.") or k.startswith("backend."):
                continue
            mod = sys.modules.get(k)
            mod_file = getattr(mod, "__file__", None)
            if mod_file and "tools" in str(mod_file).lower():
                sys.modules.pop(k, None)
                continue
            if any(k == x or k.startswith(f"{x}.") for x in [
                "services", "models", "utils", "converter", "compressor", "splitter",
                "analyzer", "generator", "downloader", "whois_service", "calculator",
                "viewer", "helpers", "database", "supabase_service", "supabase_client",
                "routes", "index_checker", "domain_checker", "resizer_200kb", "config"
            ]):
                sys.modules.pop(k, None)

    def _load_tool_backend(self, tool_id_or_slug: str):
        """Dynamically load and isolate backend module/app (Flask or FastAPI) for any tool."""
        tool = database_service.get_tool_by_id_or_slug(tool_id_or_slug)
        if not tool or not tool.get("folder_path"):
            return None, tool

        tool_id = tool["id"]
        if tool_id in self._loaded_tools:
            return self._loaded_tools[tool_id], tool

        folder = Path(tool["folder_path"])
        bdir = folder / "backend"
        if not bdir.exists():
            return None, tool

        entry_file = None
        for candidate in [bdir / "app.py", bdir / "main.py", bdir / "app" / "main.py", bdir / "server.py"]:
            if candidate.exists():
                entry_file = candidate
                break

        if not entry_file:
            return None, tool

        self._clear_module_cache(bdir)
        
        bdir_str = str(bdir.resolve())
        entry_dir_str = str(entry_file.parent.resolve())
        services_str = str((bdir / "services").resolve())

        # Isolate sys.path
        sys.path = [p for p in sys.path if not ("tools" in p and ("backend" in p or "services" in p))]
        sys.path.insert(0, bdir_str)
        if entry_dir_str != bdir_str:
            sys.path.insert(0, entry_dir_str)
        if (bdir / "services").exists():
            sys.path.insert(0, services_str)

        # Handle tools with an internal 'app' package
        has_internal_app = (bdir / "app").is_dir()
        saved_app_mod = None
        saved_app_subs = {}
        if has_internal_app:
            saved_app_mod = sys.modules.pop("app", None)
            for k in list(sys.modules.keys()):
                if k.startswith("app."):
                    saved_app_subs[k] = sys.modules.pop(k)

        try:
            mod_key = f"tool_backend_{tool_id}"
            spec = importlib.util.spec_from_file_location(mod_key, str(entry_file))
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            app_obj = getattr(module, "app", None)
            app_type = None
            test_client = None
            
            if app_obj is not None:
                app_class = app_obj.__class__.__name__
                if app_class == "FastAPI" or "FastAPI" in str(type(app_obj)):
                    app_type = "FastAPI"
                    test_client = TestClient(app_obj, raise_server_exceptions=False)
                elif app_class == "Flask" or "Flask" in str(type(app_obj)):
                    app_type = "Flask"
                    test_client = app_obj.test_client()
            
            tool_backend_data = {
                "module": module,
                "app": app_obj,
                "app_type": app_type,
                "test_client": test_client,
                "entry_file": entry_file
            }
            self._loaded_tools[tool_id] = tool_backend_data
            return tool_backend_data, tool
        except Exception as e:
            print(f"Error loading tool backend for {tool_id}: {e}")
            return None, tool
        finally:
            if has_internal_app and saved_app_mod is not None:
                sys.modules["app"] = saved_app_mod
                for k, v in saved_app_subs.items():
                    sys.modules[k] = v

    def dispatch(self, tool_id_or_slug: str, request_obj: Request, subpath: str = None):
        """Universal Execution Dispatcher for both Flask and FastAPI tools."""
        start_time = time.time()
        backend_data, tool = self._load_tool_backend(tool_id_or_slug)

        if not backend_data or not tool:
            return jsonify({
                "success": False,
                "error": f"Tool '{tool_id_or_slug}' backend handler not found."
            }), 404

        tool_id = tool["id"]
        app_type = backend_data.get("app_type")
        test_client = backend_data.get("test_client")
        module = backend_data.get("module")
        
        target_path = subpath or request_obj.path or "/"
        if not target_path.startswith("/"):
            target_path = "/" + target_path
            
        if "/tool/" in target_path and "/api/" in target_path:
            target_path = "/api/" + target_path.split("/api/", 1)[1]

        method = request_obj.method.upper()

        try:
            # 1. FastAPI Dispatch
            if app_type == "FastAPI" and test_client is not None:
                params = request_obj.args.to_dict(flat=False)
                params = {k: v[0] if len(v) == 1 else v for k, v in params.items()}
                
                headers = {k: v for k, v in request_obj.headers.items() if k.lower() not in ['host', 'content-length']}
                kwargs = {'headers': headers, 'params': params, 'follow_redirects': False}
                
                if request_obj.is_json:
                    kwargs['json'] = request_obj.get_json(silent=True)
                elif request_obj.files or request_obj.form:
                    files = {k: (f.filename, f.stream.read(), f.content_type) for k, f in request_obj.files.items()}
                    kwargs['files'] = files if files else None
                    kwargs['data'] = request_obj.form.to_dict()
                else:
                    raw_data = request_obj.get_data()
                    if raw_data:
                        kwargs['content'] = raw_data

                resp = test_client.request(method, target_path, **{k: v for k, v in kwargs.items() if v is not None})
                
                # Retry alternative trailing slash path if 404
                if resp.status_code == 404:
                    alt_path = target_path[:-1] if target_path.endswith('/') else (target_path + '/')
                    alt_resp = test_client.request(method, alt_path, **{k: v for k, v in kwargs.items() if v is not None})
                    if alt_resp.status_code != 404:
                        resp = alt_resp
                
                excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
                resp_headers = [(k, v) for k, v in resp.headers.items() if k.lower() not in excluded_headers]
                
                duration_ms = round((time.time() - start_time) * 1000, 2)
                database_service.log_tool_run(
                    tool_id=tool_id,
                    execution_time_ms=duration_ms,
                    success=(resp.status_code < 400),
                    client_ip=request_obj.remote_addr,
                    user_agent=request_obj.user_agent.string
                )
                return Response(resp.content, status=resp.status_code, headers=resp_headers)

            # 2. Flask Dispatch
            elif app_type == "Flask" and test_client is not None:
                headers = dict(request_obj.headers)
                headers.pop('Host', None)
                query_str = request_obj.query_string.decode('utf-8') if isinstance(request_obj.query_string, bytes) else str(request_obj.query_string or "")
                
                if request_obj.is_json:
                    resp = test_client.open(
                        target_path,
                        method=method,
                        json=request_obj.get_json(silent=True),
                        headers=headers,
                        query_string=query_str
                    )
                elif request_obj.files or request_obj.form:
                    data = request_obj.form.to_dict()
                    for k, f in request_obj.files.items():
                        data[k] = (f.stream, f.filename)
                    resp = test_client.open(
                        target_path,
                        method=method,
                        data=data,
                        headers=headers,
                        query_string=query_str
                    )
                else:
                    resp = test_client.open(
                        target_path,
                        method=method,
                        data=request_obj.get_data(),
                        headers=headers,
                        query_string=query_str
                    )

                # Retry alternative trailing slash path if 404
                if resp.status_code == 404:
                    alt_path = target_path[:-1] if target_path.endswith('/') else (target_path + '/')
                    if request_obj.is_json:
                        alt_resp = test_client.open(alt_path, method=method, json=request_obj.get_json(silent=True), headers=headers, query_string=query_str)
                    elif request_obj.files or request_obj.form:
                        alt_resp = test_client.open(alt_path, method=method, data=data, headers=headers, query_string=query_str)
                    else:
                        alt_resp = test_client.open(alt_path, method=method, data=request_obj.get_data(), headers=headers, query_string=query_str)
                    if alt_resp.status_code != 404:
                        resp = alt_resp

                if resp.status_code != 404:
                    excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
                    resp_headers = [(k, v) for k, v in resp.headers if k.lower() not in excluded_headers]
                    
                    duration_ms = round((time.time() - start_time) * 1000, 2)
                    database_service.log_tool_run(
                        tool_id=tool_id,
                        execution_time_ms=duration_ms,
                        success=(resp.status_code < 400),
                        client_ip=request_obj.remote_addr,
                        user_agent=request_obj.user_agent.string
                    )
                    return Response(resp.data, status=resp.status_code, headers=resp_headers)

            # 3. Direct Function Fallback
            handler_fn = None
            for fn_name in ['convert', 'calculate', 'generate', 'analyze', 'analyze_endpoint', 'process', 'view', 'run_speed_test', 'ping_api', 'scrape_url', 'scrape_og']:
                if hasattr(module, fn_name):
                    handler_fn = getattr(module, fn_name)
                    break

            if handler_fn:
                import inspect
                sig = inspect.signature(handler_fn)
                if len(sig.parameters) == 0:
                    response = handler_fn()
                else:
                    json_data = request_obj.get_json(silent=True) or {}
                    param = list(sig.parameters.values())[0]
                    param_cls = param.annotation
                    if hasattr(param_cls, 'model_validate'):
                        instance = param_cls.model_validate(json_data)
                        response = handler_fn(instance)
                    elif hasattr(param_cls, '__call__'):
                        try:
                            instance = param_cls(**json_data)
                            response = handler_fn(instance)
                        except Exception:
                            response = handler_fn(json_data)
                    else:
                        response = handler_fn(json_data)

                duration_ms = round((time.time() - start_time) * 1000, 2)
                database_service.log_tool_run(
                    tool_id=tool_id,
                    execution_time_ms=duration_ms,
                    success=True,
                    client_ip=request_obj.remote_addr,
                    user_agent=request_obj.user_agent.string
                )

                if isinstance(response, Response) or hasattr(response, 'get_response'):
                    return response
                elif isinstance(response, tuple):
                    res_body = response[0]
                    status_code = response[1] if len(response) > 1 else 200
                    headers = response[2] if len(response) > 2 else None
                    if isinstance(res_body, Response) or hasattr(res_body, 'get_response') or (hasattr(res_body, 'status_code') and hasattr(res_body, 'headers')):
                        res_body.status_code = status_code
                        if headers:
                            for k, v in (headers.items() if hasattr(headers, 'items') else headers):
                                res_body.headers[k] = v
                        return res_body
                    elif isinstance(res_body, (dict, list)):
                        return jsonify(res_body), status_code, (headers or {})
                    else:
                        return Response(str(res_body), status=status_code, headers=headers)
                elif isinstance(response, (dict, list)):
                    return jsonify(response)
                else:
                    return Response(str(response))

            return jsonify({
                "success": False,
                "error": f"No execution handler found for tool '{tool_id}' on path '{target_path}'."
            }), 500

        except Exception as e:
            import traceback
            traceback.print_exc()
            error_msg = str(e)
            print(f"Error executing tool {tool_id}: {error_msg}")
            database_service.log_tool_run(
                tool_id=tool_id,
                execution_time_ms=round((time.time() - start_time) * 1000, 2),
                success=False,
                error_message=error_msg,
                client_ip=request_obj.remote_addr,
                user_agent=request_obj.user_agent.string
            )
            return jsonify({
                "success": False,
                "error": f"Execution error: {error_msg}"
            }), 500


tool_dispatcher = ToolDispatcherService()
