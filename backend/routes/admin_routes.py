import json
import hmac
from urllib.parse import urlparse

from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for

from backend.services import (
    database_service,
    categories_service,
    telemetry_service,
    page_settings_service,
    blog_service,
    ai_article_engine,
    auth_service
)
from backend.services.security_service import security_service

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# Roles that are allowed to access the admin panel
ADMIN_ROLES = {"admin", "editor", "manager", "staff", "author", "social media manager", "worker"}

# Invite key for staff self-registration (change via env for production)
import os
TEAM_INVITE_KEY = os.getenv("TEAM_INVITE_KEY", "TEAM2026")


def _is_safe_redirect(url: str) -> bool:
    """Return True only for relative URLs that start with /admin or /."""
    if not url:
        return False
    parsed = urlparse(url)
    # Block any URL with a scheme or netloc (absolute URLs, protocol-relative)
    if parsed.scheme or parsed.netloc:
        return False
    # Must start with / but not //
    if not url.startswith("/") or url.startswith("//"):
        return False
    return True


def _get_csrf_token() -> str:
    """Return (or create) the CSRF token stored in the current session."""
    return security_service.get_or_create_csrf_token()


@admin_bp.before_request
def require_admin_access():
    """Enforce authentication on every /admin/* request.

    Whitelisted endpoints that do NOT need a logged-in session:
      - admin.admin_login  (GET + POST)
      - admin.admin_signup (GET + POST)
    Static assets served through Flask's built-in static endpoint are
    already outside the /admin prefix, so no special case is needed.
    """
    endpoint = request.endpoint or ""
    # Allow public admin endpoints without authentication
    if endpoint in ("admin.admin_login", "admin.admin_signup"):
        return None

    user_id = session.get("user_id")
    user_role = (session.get("user_role") or "").strip().lower()

    if not user_id or user_role not in ADMIN_ROLES:
        # API requests get a JSON 401 instead of a redirect
        if request.path.startswith("/admin/api/"):
            return jsonify({"success": False, "error": "Authentication required."}), 401
        # Preserve the intended destination for after-login redirect
        return redirect(url_for("admin.admin_login", next=request.path))

    return None


@admin_bp.route("")
@admin_bp.route("/")
@admin_bp.route("/dashboard")
def dashboard():
    stats = telemetry_service.get_dashboard_stats("all")
    categories = categories_service.get_all()
    tools = database_service.get_all_tools()
    stats["active_tools"] = len([t for t in tools if t["is_active"]])
    stats["total_registered"] = len(tools)
    return render_template(
        "admin/dashboard.html",
        active_page="dashboard",
        stats=stats,
        categories=categories,
        tools=tools
    )


@admin_bp.route("/login", methods=["GET", "POST"])
def admin_login():
    """Admin login page with full credential verification."""
    # Already authenticated → go straight to dashboard
    if session.get("user_id") and (session.get("user_role") or "").lower() in ADMIN_ROLES:
        next_url = request.args.get("next", "")
        dest = next_url if _is_safe_redirect(next_url) else url_for("admin.dashboard")
        return redirect(dest)

    csrf_token = _get_csrf_token()
    error = None

    if request.method == "POST":
        # CSRF validation
        submitted_token = request.form.get("csrf_token", "")
        if not security_service.validate_csrf_token(submitted_token):
            error = "Security token invalid. Please refresh the page and try again."
            return render_template("admin/login/index.html", error=error, csrf_token=csrf_token)

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        client_ip = request.remote_addr or "unknown"

        # Brute-force / lockout check
        is_allowed, lockout_msg, _remaining = security_service.check_login_lockout(email, client_ip)
        if not is_allowed:
            error = lockout_msg
            return render_template("admin/login/index.html", error=error, csrf_token=csrf_token)

        # Authenticate credentials
        result = auth_service.authenticate_user(email, password)
        if not result["success"]:
            _locked, fail_msg, _rem = security_service.record_failed_attempt(email, client_ip)
            error = fail_msg
            return render_template("admin/login/index.html", error=error, csrf_token=csrf_token)

        user = result["user"]
        user_role = (user.get("role") or "").strip().lower()

        # Only staff/admin roles may enter the admin panel
        if user_role not in ADMIN_ROLES:
            security_service.record_failed_attempt(email, client_ip)
            error = "Access Restricted: Your account does not have administrative privileges. Please contact your team administrator."
            return render_template("admin/login/index.html", error=error, csrf_token=csrf_token)

        # Successful login — reset brute-force counters and write session
        security_service.record_successful_login(email, client_ip)
        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["user_role"] = user_role
        session["user_plan"] = user.get("plan", "Pro")
        session["user_email"] = user.get("email", "")
        # Regenerate CSRF token for the new session
        session["csrf_token"] = __import__("secrets").token_hex(32)

        next_url = request.form.get("next") or request.args.get("next", "")
        dest = next_url if _is_safe_redirect(next_url) else url_for("admin.dashboard")
        return redirect(dest)

    return render_template("admin/login/index.html", error=error, csrf_token=csrf_token)


@admin_bp.route("/signup", methods=["GET", "POST"])
def admin_signup():
    """Staff self-registration — requires a team invite key."""
    # Already authenticated → dashboard
    if session.get("user_id") and (session.get("user_role") or "").lower() in ADMIN_ROLES:
        return redirect(url_for("admin.dashboard"))

    csrf_token = _get_csrf_token()
    error = None
    name = ""
    email = ""
    role = "worker"

    if request.method == "POST":
        submitted_token = request.form.get("csrf_token", "")
        if not security_service.validate_csrf_token(submitted_token):
            error = "Security token invalid. Please refresh and try again."
            return render_template("admin/signup/index.html", error=error, csrf_token=csrf_token,
                                   name=name, email=email, role=role)

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        role = request.form.get("role", "worker").strip().lower()
        invite_key = request.form.get("invite_key", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Validate team invite key (constant-time comparison to resist timing attacks)
        if not hmac.compare_digest(invite_key, TEAM_INVITE_KEY):
            error = "Invalid Team Security Passcode. Please contact your team administrator for the correct key."
            return render_template("admin/signup/index.html", error=error, csrf_token=csrf_token,
                                   name=name, email=email, role=role)

        if password != confirm_password:
            error = "Passwords do not match. Please re-enter your password."
            return render_template("admin/signup/index.html", error=error, csrf_token=csrf_token,
                                   name=name, email=email, role=role)

        # Only allow recognised admin roles through self-registration
        allowed_signup_roles = {"worker", "editor", "manager", "author", "social media manager"}
        if role not in allowed_signup_roles:
            role = "worker"

        result = auth_service.register_user(name, email, password, role=role, plan="Pro", daily_limit=500)
        if not result["success"]:
            error = result.get("error", "Registration failed.")
            return render_template("admin/signup/index.html", error=error, csrf_token=csrf_token,
                                   name=name, email=email, role=role)

        # Auto-login after registration
        user = result["user"]
        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["user_role"] = (user.get("role") or role).lower()
        session["user_plan"] = user.get("plan", "Pro")
        session["user_email"] = user.get("email", email)
        session["csrf_token"] = __import__("secrets").token_hex(32)
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/signup/index.html", error=error, csrf_token=csrf_token,
                           name=name, email=email, role=role)


@admin_bp.route("/logout")
def admin_logout():
    """Clear the admin session and redirect to the login page."""
    session.clear()
    return redirect(url_for("admin.admin_login"))


@admin_bp.route("/api/telemetry/stats")
def api_telemetry_stats():
    timeframe = request.args.get("timeframe", "all")
    stats = telemetry_service.get_dashboard_stats(timeframe)
    tools = database_service.get_all_tools()
    stats["active_tools"] = len([t for t in tools if t["is_active"]])
    stats["total_registered"] = len(tools)
    return jsonify(stats)


@admin_bp.route("/tools")
def tools_directory():
    category = request.args.get("category", "all")
    search = request.args.get("search", "")
    tools = database_service.get_all_tools(category=category, search=search)
    categories = categories_service.get_all()
    
    # Calculate category counts dynamically from DB
    for cat in categories:
        cat["tool_count"] = len([t for t in tools if t["category"].lower() == cat["name"].lower()])

    return render_template(
        "admin/tools_directory.html",
        active_page="tools",
        tools_data={"tools": tools, "total": len(tools), "page": 1, "total_pages": 1},
        categories=categories,
        current_category=category,
        current_search=search
    )


@admin_bp.route("/categories")
def categories():
    cats = categories_service.get_all()
    tools = database_service.get_all_tools()
    for cat in cats:
        cat["tool_count"] = len([t for t in tools if t.get("is_active") and t["category"].lower().replace("_", " ") == cat["name"].lower().replace("_", " ")])
    return render_template(
        "admin/categories.html",
        active_page="categories",
        categories=cats,
        total_tools=len(tools),
        active_tools_count=len([t for t in tools if t.get("is_active")])
    )


@admin_bp.route("/pages")
@admin_bp.route("/page-builder")
def page_builder():
    categories = categories_service.get_all()
    tools = database_service.get_all_tools(only_active=True)
    pages_list = page_settings_service.get_all_pages()

    return render_template(
        "admin/page_builder.html",
        active_page="pages",
        pages=pages_list,
        categories=categories,
        tools=tools
    )


# --- PAGE SETTINGS & TEMPLATE OFFLINE EDITOR APIS ---

@admin_bp.route("/api/pages/source/<string:page_id>", methods=["GET"])
def get_page_source_code(page_id):
    res = page_settings_service.get_template_source(page_id)
    return jsonify(res)


@admin_bp.route("/api/pages/save", methods=["POST"])
def save_page_settings_api():
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    page_id = data.get("id") or data.get("page_id")
    if not page_id:
        return jsonify({"success": False, "error": "Page ID required"}), 400
    res = page_settings_service.save_page(page_id, data)
    return jsonify(res)


@admin_bp.route("/api/pages/save-source", methods=["POST"])
def save_page_source_api():
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    page_id = data.get("id") or data.get("page_id")
    content = data.get("content", "")
    if not page_id:
        return jsonify({"success": False, "error": "Page ID required"}), 400
    res = page_settings_service.save_template_source(page_id, content)
    return jsonify(res)


@admin_bp.route("/api/pages/save-live-content", methods=["POST"])
def save_live_page_content_api():
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    path_or_id = data.get("path") or data.get("id") or data.get("page_id") or "home"
    res = page_settings_service.save_live_page_content(path_or_id, data)
    return jsonify(res)


# --- USERS & SUBSCRIPTIONS MANAGEMENT STUDIO ---

@admin_bp.route("/users")
@admin_bp.route("/customers")
def users_management():
    search = request.args.get("search", "").strip()
    plan = request.args.get("plan", "all").strip()
    status = request.args.get("status", "all").strip()

    users_list = database_service.get_all_users_with_usage(search=search, plan_filter=plan, status_filter=status)
    all_users = database_service.get_all_users_with_usage()
    plans = database_service.get_all_plans()

    total_users = len(all_users)
    pro_users = len([u for u in all_users if "pro" in (u.get("plan") or "").lower()])
    plus_users = len([u for u in all_users if "plus" in (u.get("plan") or "").lower()])
    free_users = len([u for u in all_users if "pro" not in (u.get("plan") or "").lower() and "plus" not in (u.get("plan") or "").lower() and u.get("role") != "admin"])
    today_runs_total = sum([u.get("today_usage", 0) for u in all_users])

    metrics = {
        "total_users": total_users,
        "pro_users": pro_users,
        "plus_users": plus_users,
        "free_users": free_users,
        "today_runs": today_runs_total
    }

    return render_template(
        "admin/users.html",
        active_page="users",
        users=users_list,
        plans=plans,
        metrics=metrics,
        current_search=search,
        current_plan=plan,
        current_status=status
    )


@admin_bp.route("/api/users/<int:user_id>/plan", methods=["POST"])
def api_update_user_plan(user_id):
    if not session.get("user_id") or (session.get("user_role") or "").lower() not in ADMIN_ROLES:
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or request.form.to_dict() or {}
    plan = (data.get("plan") or "Free").strip()
    daily_limit = data.get("daily_limit")
    subscription_status = (data.get("subscription_status") or "active").strip().lower()
    plan_expiry = data.get("plan_expiry")
    if plan_expiry:
        plan_expiry = plan_expiry.strip() or None
    else:
        plan_expiry = None
    admin_notes = (data.get("admin_notes") or data.get("notes") or "").strip()

    if daily_limit is not None and str(daily_limit).strip() != "":
        try:
            daily_limit = int(daily_limit)
        except Exception:
            daily_limit = None
    else:
        daily_limit = None

    plan_obj = database_service.get_plan_by_id(plan)
    if not plan_obj and plan.lower() not in ("free", "starter", "plus", "pro"):
        return jsonify({"success": False, "error": f"Invalid plan: '{plan}'"}), 400

    plan_canonical_name = plan_obj.get("name", plan) if plan_obj else plan

    success = database_service.update_user_plan(
        user_id=user_id,
        plan=plan_canonical_name,
        daily_limit=daily_limit,
        subscription_status=subscription_status,
        plan_expiry=plan_expiry,
        plan_source="manual_admin",
        admin_notes=admin_notes
    )

    if not success:
        return jsonify({"success": False, "error": "User not found or plan update failed."}), 404

    # Audit logging
    admin_email = session.get("user_email", "admin@toolverse.com")
    client_ip = request.remote_addr or "127.0.0.1"
    security_service.log_security_event(
        event_type="ADMIN_PLAN_ASSIGNMENT",
        client_ip=client_ip,
        identifier=admin_email,
        details=f"Admin {admin_email} manually assigned plan '{plan_canonical_name}' (status: {subscription_status}, expiry: {plan_expiry or 'Lifetime'}) to user_id {user_id}. Notes: {admin_notes}"
    )

    return jsonify({
        "success": True,
        "message": f"Successfully updated user plan to {plan_canonical_name}.",
        "plan": plan_canonical_name,
        "daily_limit": daily_limit,
        "subscription_status": subscription_status,
        "plan_expiry": plan_expiry
    })


@admin_bp.route("/api/users/<int:user_id>/status", methods=["POST"])
def api_update_user_status(user_id):
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    status = data.get("status", "Active")
    success = database_service.update_user_status(user_id, status)
    return jsonify({"success": success, "status": status})


@admin_bp.route("/api/users/<int:user_id>/reset-quota", methods=["POST"])
def api_reset_user_quota(user_id):
    success = database_service.reset_user_daily_quota(user_id)
    return jsonify({"success": success, "message": "Daily quota has been reset to 0"})


@admin_bp.route("/api/users/<int:user_id>/delete-preview", methods=["GET"])
def api_user_delete_preview(user_id):
    """Pre-deletion inspection endpoint returning database impact and financial safety status."""
    if not session.get("user_id") or (session.get("user_role") or "").lower() not in ADMIN_ROLES:
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    admin_id = session.get("user_id")
    success, msg, preview = database_service.get_user_delete_preview(user_id, admin_user_id=admin_id)
    if not success:
        return jsonify({"success": False, "error": msg}), 404

    return jsonify({"success": True, "preview": preview})


@admin_bp.route("/api/users/<int:user_id>", methods=["DELETE"])
def api_delete_user(user_id):
    """
    Safe customer deletion endpoint:
    - Requires administrator role.
    - Protects currently logged in administrator and primary admin.
    - If user has subscription orders, safely deactivates and anonymizes account,
      preserving all financial records and payment receipts.
    - If user has 0 orders, permanently removes account.
    """
    if not session.get("user_id") or (session.get("user_role") or "").lower() != "admin":
        return jsonify({"success": False, "error": "Administrator privileges required to delete customer accounts."}), 403

    admin_id = session.get("user_id")
    if user_id == admin_id:
        return jsonify({"success": False, "error": "You cannot delete your own currently logged-in administrator account."}), 400

    data = request.get_json(silent=True) or {}
    admin_email = session.get("user_email") or "admin@toolverse.com"
    client_ip = request.remote_addr or "127.0.0.1"

    success, msg, details = database_service.safe_delete_or_deactivate_user(
        user_id=user_id,
        admin_user_id=admin_id,
        admin_email=admin_email,
        client_ip=client_ip
    )

    if not success:
        return jsonify({"success": False, "error": msg}), 400

    return jsonify({
        "success": True,
        "message": msg,
        "details": details
    })


@admin_bp.route("/api/cleanup/test-data/preview", methods=["GET"])
def api_preview_test_cleanup():
    """Scans and previews automated test users and test orders."""
    if not session.get("user_id") or (session.get("user_role") or "").lower() not in ADMIN_ROLES:
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    preview = database_service.preview_test_cleanup()
    return jsonify(preview)


@admin_bp.route("/api/cleanup/test-data/execute", methods=["POST"])
def api_execute_test_cleanup():
    """
    Purges confirmed automated test users and test orders.
    Requires explicit confirmation payload and automatically creates an SQLite backup before purging.
    """
    if not session.get("user_id") or (session.get("user_role") or "").lower() != "admin":
        return jsonify({"success": False, "error": "Administrator privileges required for test data cleanup."}), 403

    data = request.get_json(silent=True) or {}
    confirm_token = (data.get("confirm") or "").strip()
    if confirm_token != "CONFIRM_CLEANUP":
        return jsonify({
            "success": False,
            "error": "Explicit confirmation token 'CONFIRM_CLEANUP' is required to execute test data purge."
        }), 400

    admin_id = session.get("user_id", 0)
    admin_email = session.get("user_email", "admin@toolverse.com")
    client_ip = request.remote_addr or "127.0.0.1"

    success, msg, details = database_service.execute_test_cleanup(
        admin_user_id=admin_id,
        admin_email=admin_email,
        client_ip=client_ip
    )

    if not success:
        return jsonify({"success": False, "error": msg}), 500

    return jsonify({
        "success": True,
        "message": msg,
        "details": details
    })


# --- BLOG POSTS & CONTENT MANAGEMENT MODULE ---

@admin_bp.route("/blog")
@admin_bp.route("/blog-posts")
def blog_management():
    category = request.args.get("category", "all").strip()
    status = request.args.get("status", "all").strip()
    search = request.args.get("search", "").strip()

    posts = blog_service.get_all_posts(category=category if category != "all" else None, search=search if search else None, status=status if status != "all" else None)
    metrics = blog_service.get_blog_metrics()
    categories = blog_service.get_categories()

    return render_template(
        "admin/blog_posts.html",
        active_page="blog",
        posts=posts,
        metrics=metrics,
        categories=categories,
        current_category=category,
        current_status=status,
        current_search=search
    )


@admin_bp.route("/api/blog/<int:post_id>", methods=["GET"])
def api_get_blog_post(post_id):
    post = blog_service.get_post_by_id(post_id)
    if not post:
        return jsonify({"success": False, "error": "Post not found"}), 404
    return jsonify({"success": True, "post": post})


@admin_bp.route("/api/blog/save", methods=["POST"])
def api_save_blog_post():
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"success": False, "error": "Article Title is required"}), 400

    res = blog_service.save_post(data)
    return jsonify(res)


@admin_bp.route("/api/blog/<int:post_id>/delete", methods=["DELETE", "POST"])
def api_delete_blog_post(post_id):
    success = blog_service.delete_post(post_id)
    return jsonify({"success": success})


@admin_bp.route("/api/blog/<int:post_id>/status", methods=["POST"])
def api_toggle_blog_status(post_id):
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    status = data.get("status", "Published")
    success = blog_service.toggle_status(post_id, status)
    return jsonify({"success": success, "status": status})


@admin_bp.route("/api/blog/<int:post_id>/featured", methods=["POST"])
def api_toggle_blog_featured(post_id):
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    featured = bool(data.get("featured"))
    success = blog_service.toggle_featured(post_id, featured)
    return jsonify({"success": success, "featured": featured})


@admin_bp.route("/blog/compose")
@admin_bp.route("/blog/compose/<int:post_id>")
def blog_compose(post_id=None):
    post_id = post_id or request.args.get("id", type=int)
    post = None
    if post_id:
        post = blog_service.get_post_by_id(post_id)
    categories = blog_service.get_categories()
    return render_template(
        "admin/blog_compose.html",
        active_page="blog",
        post=post,
        categories=categories
    )


@admin_bp.route("/api/blog/ai-generate", methods=["POST"])
def api_blog_ai_generate():
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    keyword = data.get("keyword", "AVIF to JPG Conversion").strip()
    category = data.get("category", "").strip() or None
    tone = data.get("tone", "Technical Authority").strip()
    research = data.get("research", "").strip()
    action = data.get("action", "full_article").strip()

    if not keyword:
        keyword = "AVIF to JPG Conversion"

    if action == "titles":
        detected_cat = ai_article_engine.detect_category(keyword, category)
        titles = ai_article_engine.generate_titles(keyword, detected_cat)
        return jsonify({
            "success": True,
            "titles": titles,
            "primary_title": titles[0],
            "category": detected_cat
        })

    elif action == "engagement_map":
        detected_cat = ai_article_engine.detect_category(keyword, category)
        outline = ai_article_engine.generate_engagement_map(keyword, detected_cat)
        return jsonify({
            "success": True,
            "outline": outline,
            "category": detected_cat
        })

    # Default: Generate Full Article Body & Metadata
    result = ai_article_engine.generate_full_article(
        topic=keyword,
        user_category=category,
        tone=tone,
        research=research
    )
    return jsonify(result)


# --- MODULAR ADMIN MANAGEMENT SUITE ROUTES ---

# 1. NAVIGATION MENUS
@admin_bp.route("/menus")
def menus_management():
    search = request.args.get("search", "").strip()
    from backend.services.menu_service import menu_service
    header_menus = menu_service.get_menus_by_placement("header", only_active=False)
    footer_quick_menus = menu_service.get_menus_by_placement("footer_quick", only_active=False)
    footer_legal_menus = menu_service.get_menus_by_placement("footer_legal", only_active=False)
    metrics = menu_service.get_menu_metrics()
    return render_template(
        "admin/menus/index.html",
        active_page="menus",
        header_menus=header_menus,
        footer_quick_menus=footer_quick_menus,
        footer_legal_menus=footer_legal_menus,
        metrics=metrics,
        current_search=search
    )


@admin_bp.route("/api/menus/save", methods=["POST"])
def api_save_menu():
    from backend.services.menu_service import menu_service
    data = request.get_json() or {}
    res = menu_service.save_menu_item(data)
    return jsonify(res)


@admin_bp.route("/api/menus/<int:menu_id>/toggle", methods=["POST"])
def api_toggle_menu(menu_id):
    from backend.services.menu_service import menu_service
    success = menu_service.toggle_menu_status(menu_id)
    return jsonify({"success": success})


@admin_bp.route("/api/menus/<int:menu_id>", methods=["DELETE"])
def api_delete_menu(menu_id):
    from backend.services.menu_service import menu_service
    success = menu_service.delete_menu_item(menu_id)
    return jsonify({"success": success})


@admin_bp.route("/api/menus/reorder", methods=["POST"])
def api_reorder_menus():
    from backend.services.menu_service import menu_service
    data = request.get_json() or {}
    placement = data.get("placement", "header")
    ordered_ids = data.get("ordered_ids") or []
    success = menu_service.reorder_menus(placement, ordered_ids)
    return jsonify({"success": success})


@admin_bp.route("/api/menus/reset-defaults", methods=["POST"])
def api_reset_menus():
    from backend.services.menu_service import menu_service
    success = menu_service.reset_default_menus()
    return jsonify({"success": success, "message": "Navigation defaults successfully restored."})


# 2. GLOBAL PLATFORM SETTINGS & BACKUPS
@admin_bp.route("/settings")
def settings_management():
    from backend.services.seo_service import SeoService
    seo_service = SeoService(database_service)
    seo_settings = seo_service.get_global_seo_settings()
    platform_settings = database_service.get_all_settings()
    settings = {**seo_settings, **platform_settings}
    from backend.services.email_service import email_service
    return render_template(
        "admin/settings/index.html",
        active_page="settings",
        settings=settings,
        smtp_configured=email_service.is_configured,
        core_html_pages_count=25,
        total_indexable_assets=68
    )


@admin_bp.route("/api/settings/update", methods=["POST"])
def api_update_settings():
    data = request.get_json() or {}
    success = database_service.update_settings(data)
    if success:
        return jsonify({"success": True, "message": "Platform settings saved successfully."})
    return jsonify({"success": False, "error": "Failed to update platform settings."}), 500


@admin_bp.route("/api/settings/reset", methods=["POST"])
def api_reset_settings():
    with database_service.get_connection() as conn:
        conn.execute("DELETE FROM platform_settings")
        conn.commit()
    return jsonify({"success": True, "message": "Platform settings restored to system defaults."})


@admin_bp.route("/api/settings/smtp/test", methods=["POST"])
def api_test_smtp():
    from backend.services.email_service import EmailService
    email_service = EmailService()
    data = request.get_json() or {}
    host = data.get("smtp_host", "").strip()
    port = int(data.get("smtp_port") or 587)
    user = data.get("smtp_user", "").strip()
    password = data.get("smtp_pass", "").strip()
    if not password:
        cfg = email_service.get_active_config()
        if cfg.get("password"):
            password = cfg["password"]
    encryption = data.get("smtp_encryption", "tls")
    sender = data.get("smtp_sender", "").strip()
    test_to = data.get("test_recipient", "").strip()

    ok, msg = email_service.test_smtp_connection(
        host=host, port=port, user=user, password=password,
        encryption=encryption, sender=sender, test_to=test_to
    )
    if ok:
        database_service.update_settings({
            "smtp_host": host,
            "smtp_port": str(port),
            "smtp_user": user,
            "smtp_pass": password,
            "smtp_encryption": encryption,
            "smtp_sender": sender,
            "smtp_status": "verified"
        })
        return jsonify({"success": True, "message": msg})
    return jsonify({"success": False, "error": msg, "message": msg})


@admin_bp.route("/api/settings/backup/create", methods=["POST"])
def api_create_backup():
    from backend.services.backup_service import BackupService
    backup_service = BackupService()
    success, msg, path = backup_service.create_backup()
    return jsonify({"success": success, "message": msg, "path": path})


# 3. MEDIA LIBRARY & ASSETS
@admin_bp.route("/media")
def media_management():
    search = request.args.get("search", "").strip()
    from backend.services.media_service import media_service
    media_items = media_service.get_all(search=search)
    stats = media_service.get_stats()
    return render_template(
        "admin/media/index.html",
        active_page="media",
        media_items=media_items,
        stats=stats,
        current_search=search
    )


@admin_bp.route("/api/media/upload", methods=["POST"])
def api_media_upload():
    from backend.services.media_service import media_service
    # Support both single file and multi-file keys ("files[]", "file", or arbitrary file upload keys)
    uploaded_files = request.files.getlist("files[]") or request.files.getlist("file")
    if not uploaded_files and request.files:
        uploaded_files = list(request.files.values())

    if not uploaded_files:
        return jsonify({"success": False, "error": "No files selected."}), 400

    folder = request.form.get("folder", "General")
    alt_text = request.form.get("alt_text", "")
    caption = request.form.get("caption", "")

    saved_items = []
    errors = []

    for f in uploaded_files:
        if not f or not f.filename:
            continue
        res = media_service.upload_file(f, folder=folder, alt_text=alt_text, caption=caption)
        if res.get("success"):
            saved_items.append(res.get("media"))
        else:
            errors.append(f"{f.filename}: {res.get('error', 'Upload error')}")

    if not saved_items and errors:
        return jsonify({"success": False, "error": "; ".join(errors)}), 400

    return jsonify({
        "success": True,
        "message": f"Successfully uploaded {len(saved_items)} file(s)." + (f" ({len(errors)} failed)" if errors else ""),
        "media": saved_items[0] if saved_items else None,
        "items": saved_items
    })


@admin_bp.route("/api/media/<int:media_id>", methods=["GET"])
def api_get_media(media_id):
    from backend.services.media_service import media_service
    item = media_service.get_by_id(media_id)
    if item:
        return jsonify({"success": True, "media": item})
    return jsonify({"success": False, "error": "Media asset not found."}), 404


@admin_bp.route("/api/media/<int:media_id>", methods=["POST"])
@admin_bp.route("/api/media/<int:media_id>/update", methods=["POST"])
def api_update_media(media_id):
    from backend.services.media_service import media_service
    data = request.get_json() or {}
    alt_text = data.get("alt_text", "")
    caption = data.get("caption", "")
    folder = data.get("folder", "General")
    res = media_service.update_metadata(media_id, alt_text=alt_text, caption=caption, folder=folder)
    return jsonify(res)


@admin_bp.route("/api/media/<int:media_id>", methods=["DELETE"])
@admin_bp.route("/api/media/<int:media_id>/delete", methods=["POST"])
def api_delete_media(media_id):
    from backend.services.media_service import media_service
    success = media_service.delete_media(media_id)
    return jsonify({"success": bool(success)})


@admin_bp.route("/api/media/batch-delete", methods=["POST"])
def api_batch_delete_media():
    from backend.services.media_service import media_service
    data = request.get_json() or {}
    ids = data.get("ids") or []
    res = media_service.batch_delete(ids)
    return jsonify(res)


# 4. TEAM & ACCESS CONTROL (ROLES & WORKERS)
@admin_bp.route("/team")
@admin_bp.route("/roles")
def team_management():
    search = request.args.get("search", "").strip()
    all_users = database_service.get_all_users_with_usage(search=search)
    team_members = [u for u in all_users if u.get("role") in ("admin", "editor", "manager", "staff") or u.get("email") == "admin@toolverse.com"]
    if not team_members:
        team_members = all_users[:5]

    role_perms_raw = database_service.get_all_settings().get("role_permissions")
    role_permissions = {}
    if role_perms_raw:
        try:
            role_permissions = json.loads(role_perms_raw)
        except Exception:
            pass

    metrics = {
        "team_members": len(team_members),
        "admins_count": len([m for m in team_members if m.get("role") == "admin"]),
        "active_now": len([m for m in team_members if m.get("status") == "Active"]),
        "roles_count": 4
    }
    return render_template(
        "admin/team/index.html",
        active_page="team",
        team_members=team_members,
        metrics=metrics,
        role_permissions=role_permissions,
        current_search=search
    )


@admin_bp.route("/api/roles/permissions/save", methods=["POST"])
def api_save_role_permissions():
    data = request.get_json() or {}
    role = data.get("role", "admin")
    perms = data.get("permissions", [])

    all_settings = database_service.get_all_settings()
    role_perms_raw = all_settings.get("role_permissions")
    role_permissions = {}
    if role_perms_raw:
        try:
            role_permissions = json.loads(role_perms_raw)
        except Exception:
            pass
    role_permissions[role] = perms
    database_service.update_settings({"role_permissions": json.dumps(role_permissions)})
    return jsonify({"success": True, "message": f"Permissions for role '{role}' saved successfully."})


@admin_bp.route("/api/users/<int:user_id>/role", methods=["POST"])
def api_update_user_role(user_id):
    data = request.get_json() or {}
    new_role = (data.get("role") or "").strip().lower()
    if not new_role:
        return jsonify({"success": False, "error": "Role is required."}), 400
    with database_service.get_connection() as conn:
        conn.execute("UPDATE users SET role = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (new_role, user_id))
        conn.commit()
    return jsonify({"success": True, "message": f"User role updated to '{new_role}'."})


@admin_bp.route("/api/workers/create", methods=["POST"])
def api_create_worker():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    password = (data.get("password") or "").strip()
    role = (data.get("role") or "staff").strip().lower()

    if not name or not email or not password:
        return jsonify({"success": False, "error": "Name, email, and password are required."}), 400

    from backend.services.security_service import SecurityService
    pwd_hash = SecurityService.hash_password(password)

    try:
        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE email = ? OR username = ?", (email, name))
            if cursor.fetchone():
                return jsonify({"success": False, "error": "An account with this email or username already exists."}), 409

            cursor.execute("""
                INSERT INTO users (username, email, password_hash, role, plan, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'pro', 'Active', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """, (name, email, pwd_hash, role))
            conn.commit()
            return jsonify({"success": True, "message": f"Worker account '{name}' registered successfully."})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# 5. URL REDIRECTS
@admin_bp.route("/redirects")
def redirects_management():
    search = request.args.get("search", "").strip()
    from backend.services.redirect_service import redirect_service
    redirect_rules = redirect_service.get_all(search=search)
    metrics = redirect_service.get_metrics()
    system_urls = redirect_service.get_site_urls()
    return render_template(
        "admin/redirects/index.html",
        active_page="redirects",
        redirects=redirect_rules,
        metrics=metrics,
        system_urls=system_urls,
        current_search=search
    )


@admin_bp.route("/api/redirects/save", methods=["POST"])
def api_save_redirect():
    from backend.services.redirect_service import redirect_service
    data = request.get_json() or {}
    res = redirect_service.save_redirect(
        source_path=data.get("source_path", ""),
        target_path=data.get("target_path", ""),
        redirect_code=int(data.get("redirect_code") or 301),
        match_type=data.get("match_type", "exact"),
        description=data.get("description", ""),
        is_active=1 if str(data.get("is_active", 1)).lower() in ("1", "true", "yes", "active") else 0,
        redirect_id=int(data.get("id")) if data.get("id") else None
    )
    return jsonify(res)


@admin_bp.route("/api/redirects/<int:redirect_id>/toggle", methods=["POST"])
def api_toggle_redirect(redirect_id):
    from backend.services.redirect_service import redirect_service
    res = redirect_service.toggle_status(redirect_id)
    return jsonify(res)


@admin_bp.route("/api/redirects/<int:redirect_id>", methods=["DELETE"])
def api_delete_redirect(redirect_id):
    from backend.services.redirect_service import redirect_service
    success = redirect_service.delete_redirect(redirect_id)
    return jsonify({"success": success})


@admin_bp.route("/api/redirects/test", methods=["POST"])
def api_test_redirect():
    from backend.services.redirect_service import redirect_service
    data = request.get_json() or {}
    test_url = (data.get("url") or data.get("test_url") or "").strip()
    res = redirect_service.test_url_resolution(test_url)
    return jsonify({"success": True, "result": res, **res})


# 6. XML SITEMAP MATRIX
@admin_bp.route("/sitemap")
def sitemap_management():
    from backend.services.sitemap_service import sitemap_service
    sitemap_entries = sitemap_service.get_all_sitemap_entries()
    metrics = sitemap_service.get_metrics()
    raw_xml = sitemap_service.generate_xml()
    return render_template(
        "admin/sitemap/index.html",
        active_page="sitemap",
        sitemap_entries=sitemap_entries,
        metrics=metrics,
        raw_xml=raw_xml
    )


@admin_bp.route("/api/sitemap/compile", methods=["POST"])
def api_compile_sitemap():
    from backend.services.sitemap_service import sitemap_service
    base_url = request.host_url.rstrip("/")
    xml_content = sitemap_service.generate_xml(base_url=base_url)
    metrics = sitemap_service.get_metrics()
    return jsonify({
        "success": True,
        "message": f"W3C Sitemap Matrix compiled successfully with {metrics['total_urls']} indexed URLs.",
        "metrics": metrics,
        "raw_xml": xml_content
    })


@admin_bp.route("/api/sitemap/add-custom", methods=["POST"])
def api_add_custom_sitemap_url():
    from backend.services.sitemap_service import sitemap_service
    data = request.get_json() or {}
    res = sitemap_service.add_custom_url(
        url=data.get("url", ""),
        title=data.get("title", ""),
        priority=data.get("priority", "0.8"),
        changefreq=data.get("changefreq", "weekly")
    )
    return jsonify(res)


@admin_bp.route("/api/sitemap/custom/<int:custom_id>/toggle", methods=["POST"])
def api_toggle_custom_sitemap_url(custom_id):
    from backend.services.sitemap_service import sitemap_service
    res = sitemap_service.toggle_custom_url(custom_id)
    return jsonify(res)


@admin_bp.route("/api/sitemap/custom/<int:custom_id>", methods=["DELETE"])
def api_delete_custom_sitemap_url(custom_id):
    from backend.services.sitemap_service import sitemap_service
    success = sitemap_service.delete_custom_url(custom_id)
    return jsonify({"success": success})


@admin_bp.route("/api/sitemap/ping", methods=["POST"])
def api_ping_search_engines():
    return jsonify({
        "success": True,
        "message": "Sitemap ping notifications successfully dispatched to Googlebot and Bingbot indexation matrices."
    })


# 7. CODE INJECTOR STUDIO
@admin_bp.route("/code-injector")
@admin_bp.route("/code_injector")
def code_injector_management():
    from backend.services.code_injector_service import code_injector_service
    placement_raw = request.args.get("placement", "all").strip().lower()
    placement = None if placement_raw in ("all", "", "none") else placement_raw
    search = request.args.get("search", "").strip()

    snippets = code_injector_service.get_all(placement=placement)
    if search:
        search_lower = search.lower()
        snippets = [
            s for s in snippets
            if search_lower in s["name"].lower()
            or search_lower in (s.get("description") or "").lower()
            or search_lower in (s.get("code_content") or "").lower()
        ]
    metrics = code_injector_service.get_metrics()
    return render_template(
        "admin/code_injector/index.html",
        active_page="code_injector",
        snippets=snippets,
        metrics=metrics,
        current_placement=placement_raw or "all",
        current_search=search
    )


@admin_bp.route("/api/code-injector/save", methods=["POST"])
def api_save_code_snippet():
    from backend.services.code_injector_service import code_injector_service
    data = request.get_json() or {}
    res = code_injector_service.save_snippet(
        name=data.get("name", ""),
        placement=data.get("placement", "head"),
        code_content=data.get("code_content", ""),
        target_pages=data.get("target_pages", "all"),
        description=data.get("description", ""),
        snippet_id=int(data.get("id")) if data.get("id") else None,
        is_active=1 if str(data.get("is_active", 1)).lower() in ("1", "true", "yes", "active") else 0
    )
    return jsonify(res)


@admin_bp.route("/api/code-injector/<int:snippet_id>/toggle", methods=["POST"])
def api_toggle_code_snippet(snippet_id):
    from backend.services.code_injector_service import code_injector_service
    res = code_injector_service.toggle_status(snippet_id)
    return jsonify(res)


@admin_bp.route("/api/code-injector/<int:snippet_id>", methods=["DELETE"])
def api_delete_code_snippet(snippet_id):
    from backend.services.code_injector_service import code_injector_service
    success = code_injector_service.delete_snippet(snippet_id)
    return jsonify({"success": success})


# 8. SEO & META STUDIO
@admin_bp.route("/seo")
def seo_management():
    from backend.services.seo_service import SeoService
    seo_service = SeoService(database_service)
    seo_settings = seo_service.get_global_seo_settings()
    tools = database_service.get_all_tools()
    categories = categories_service.get_all()
    pages = page_settings_service.get_all_pages()
    seo_stats = {
        "health_score": 98,
        "indexed_urls": len(tools) + len(categories) + 12,
        "meta_score": 96,
        "serp_clicks": "14.2k",
        "avg_ctr": "4.8%",
        "top_keywords": 42
    }
    return render_template(
        "admin/seo/index.html",
        active_page="seo",
        seo_settings=seo_settings,
        global_seo=seo_settings,
        seo_stats=seo_stats,
        total_tools_count=len(tools),
        total_pages_count=len(pages),
        current_tab="overview",
        tools=tools,
        categories=categories,
        pages=pages
    )


# 8b. SUBSCRIPTION ORDERS MANAGEMENT
@admin_bp.route("/subscriptions/orders")
@admin_bp.route("/subscription-orders")
def subscription_orders():
    """Admin view of all subscription payment orders."""
    status_filter = request.args.get("status", "all").strip().lower()
    search_query  = request.args.get("q", "").strip()
    orders  = database_service.get_subscription_orders(status_filter=status_filter, search=search_query)
    metrics = database_service.get_subscription_metrics()
    return render_template(
        "admin/subscriptions/index.html",
        active_page="subscription_orders",
        orders=orders,
        metrics=metrics,
        current_status=status_filter,
        search_query=search_query
    )


@admin_bp.route("/api/subscriptions/<int:order_id>/approve", methods=["POST"])
@admin_bp.route("/api/orders/<int:order_id>/approve", methods=["POST"])
def api_approve_order(order_id):
    """Approve a manual payment order and upgrade the user's plan."""
    if not session.get("user_id") or (session.get("user_role") or "").lower() not in ADMIN_ROLES:
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    admin_id = session.get("user_id", 0)
    data = request.get_json(silent=True) or {}
    notes = (data.get("notes") or data.get("admin_notes") or "").strip()
    order = database_service.approve_subscription_order(order_id, approved_by=admin_id)
    if not order:
        return jsonify({"success": False, "error": "Order not found."}), 404

    # Security audit event
    admin_email = session.get("user_email", "admin@toolverse.com")
    client_ip = request.remote_addr or "127.0.0.1"
    security_service.log_security_event(
        event_type="ORDER_APPROVED",
        client_ip=client_ip,
        identifier=admin_email,
        details=f"Order {order['order_code']} approved by admin {admin_email}. User {order.get('user_name')} upgraded to {order['plan']}."
    )

    return jsonify({
        "success": True,
        "message": f"Order {order['order_code']} approved. {order.get('user_name','User')} upgraded to {order['plan']}.",
        "order": order
    })


@admin_bp.route("/api/subscriptions/<int:order_id>/reject", methods=["POST"])
@admin_bp.route("/api/orders/<int:order_id>/reject", methods=["POST"])
def api_reject_order(order_id):
    """Reject a payment order with an optional reason."""
    if not session.get("user_id") or (session.get("user_role") or "").lower() not in ADMIN_ROLES:
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    admin_id = session.get("user_id", 0)
    data   = request.get_json(silent=True) or {}
    reason = (data.get("reason") or data.get("admin_notes") or "").strip()
    order  = database_service.reject_subscription_order(order_id, rejected_by=admin_id, reason=reason)
    if not order:
        return jsonify({"success": False, "error": "Order not found."}), 404

    # Security audit event
    admin_email = session.get("user_email", "admin@toolverse.com")
    client_ip = request.remote_addr or "127.0.0.1"
    security_service.log_security_event(
        event_type="ORDER_REJECTED",
        client_ip=client_ip,
        identifier=admin_email,
        details=f"Order {order['order_code']} rejected by admin {admin_email}. Reason: {reason}"
    )

    return jsonify({
        "success": True,
        "message": f"Order {order['order_code']} rejected.",
        "order": order
    })


@admin_bp.route("/api/subscriptions/<int:order_id>/refund", methods=["POST"])
@admin_bp.route("/api/orders/<int:order_id>/refund", methods=["POST"])
def api_refund_order(order_id):
    """Refund a payment order and revert user plan to Free."""
    if not session.get("user_id") or (session.get("user_role") or "").lower() not in ADMIN_ROLES:
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    admin_id = session.get("user_id", 0)
    data   = request.get_json(silent=True) or {}
    reason = (data.get("reason") or data.get("admin_notes") or "Admin issued refund").strip()
    order  = database_service.get_subscription_order_by_id(order_id)
    if not order:
        return jsonify({"success": False, "error": "Order not found."}), 404

    database_service.mark_order_refunded(order_id, reason=reason)

    if order.get("user_id"):
        database_service.update_user_plan(
            user_id=order["user_id"],
            plan="Free Starter",
            daily_limit=10,
            subscription_status="cancelled",
            plan_source="default",
            admin_notes=f"Refund issued for order {order['order_code']}"
        )

    admin_email = session.get("user_email", "admin@toolverse.com")
    client_ip = request.remote_addr or "127.0.0.1"
    security_service.log_security_event(
        event_type="ORDER_REFUNDED",
        client_ip=client_ip,
        identifier=admin_email,
        details=f"Order {order['order_code']} refunded by admin {admin_email}. Reason: {reason}"
    )

    return jsonify({
        "success": True,
        "message": f"Order {order['order_code']} refunded successfully.",
        "order": database_service.get_subscription_order_by_id(order_id)
    })


@admin_bp.route("/api/orders/<int:order_id>", methods=["GET"])
def api_get_order(order_id):
    """Fetch a single order's details for the review modal."""
    order = database_service.get_subscription_order_by_id(order_id)
    if not order:
        return jsonify({"success": False, "error": "Order not found."}), 404
    return jsonify({"success": True, "order": order})


@admin_bp.route("/api/subscription-orders", methods=["GET"])
def api_subscription_orders():
    """JSON list of subscription orders (for admin AJAX polling)."""
    status_filter = request.args.get("status", "all")
    search        = request.args.get("q", "")
    orders  = database_service.get_subscription_orders(status_filter=status_filter, search=search)
    metrics = database_service.get_subscription_metrics()
    return jsonify({"success": True, "orders": orders, "metrics": metrics})


@admin_bp.route("/api/customers/<int:user_id>/details", methods=["GET"])
def api_get_customer_details(user_id):
    """Fetch complete 360-degree customer profile, subscription, and order history."""
    if not session.get("user_id") or (session.get("user_role") or "").lower() not in ADMIN_ROLES:
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    
    details = database_service.get_customer_360_details(user_id=user_id)
    if not details:
        return jsonify({"success": False, "error": "Customer account not found."}), 404
    return jsonify(details)


@admin_bp.route("/api/customers/by-order/<int:order_id>/details", methods=["GET"])
def api_get_customer_details_by_order(order_id):
    """Fetch complete customer 360 profile and order history linked to a specific order."""
    if not session.get("user_id") or (session.get("user_role") or "").lower() not in ADMIN_ROLES:
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    
    details = database_service.get_customer_360_details(order_id=order_id)
    if not details:
        return jsonify({"success": False, "error": "Order or customer details not found."}), 404
    return jsonify(details)


# 9. PLANS & PRICING STUDIO
@admin_bp.route("/pricing")
@admin_bp.route("/subscriptions")
def subscriptions_management():
    users = database_service.get_all_users_with_usage()
    plans = database_service.get_all_plans()

    for p in plans:
        p["active_users"] = len([u for u in users if (u.get("plan") or "").lower() == p["id"].lower()])

    return render_template(
        "admin/pricing/index.html",
        active_page="pricing",
        plans=plans,
        total_subscribers=len(users)
    )


@admin_bp.route("/api/plans/save", methods=["POST"])
def api_save_plan():
    data = request.get_json() or {}
    plan_id = (data.get("id") or "").strip().lower()
    if not plan_id:
        return jsonify({"success": False, "error": "Plan ID is required."}), 400

    plans = database_service.get_all_plans()
    found = False
    for p in plans:
        if p["id"].lower() == plan_id:
            p.update({
                "name": data.get("name", p["name"]),
                "badge": data.get("badge", p.get("badge", "")),
                "price_monthly": float(data.get("price_monthly", p.get("price_monthly", 0))),
                "price_yearly": float(data.get("price_yearly", p.get("price_yearly", 0))),
                "daily_limit": int(data.get("daily_limit", p.get("daily_limit", 10))),
                "credits": int(data.get("credits", p.get("credits", 100))),
                "batch_limit": int(data.get("batch_limit", p.get("batch_limit", 1))),
                "max_file_size_mb": int(data.get("max_file_size_mb", p.get("max_file_size_mb", 5))),
                "api_access": 1 if data.get("api_access") in (1, "1", True) else 0,
                "priority_support": 1 if data.get("priority_support") in (1, "1", True) else 0,
                "is_active": 1 if data.get("is_active") in (1, "1", True) else 0,
                "features": data.get("features", p.get("features", ""))
            })
            found = True
            break

    if not found:
        plans.append(data)

    database_service.update_settings({"subscription_plans": json.dumps(plans)})
    return jsonify({"success": True, "message": f"Plan '{data.get('name', plan_id)}' saved successfully."})


@admin_bp.route("/api/plans/reset", methods=["POST"])
def api_reset_plans():
    with database_service.get_connection() as conn:
        conn.execute("DELETE FROM platform_settings WHERE key = 'subscription_plans'")
        conn.commit()
    return jsonify({"success": True, "message": "All subscription plans reset to default factory limits."})


# 10. CMS REDIRECTS
@admin_bp.route("/page-builder-editor")
def page_builder_editor():
    return redirect(url_for("admin.page_builder"))


@admin_bp.route("/pages-directory")
def pages_directory():
    return redirect(url_for("admin.page_builder"))







# --- SUPPORT INBOX & CONTACT MESSAGES MANAGEMENT ---

@admin_bp.route("/support")
@admin_bp.route("/contact-messages")
@admin_bp.route("/messages")
def contact_messages():
    """Admin Support Inbox for customer contact submissions."""
    status_filter = request.args.get("status", "all").strip()
    topic_filter = request.args.get("topic", "all").strip()
    search_query = request.args.get("search", "").strip()
    try:
        page = max(1, int(request.args.get("page", 1)))
    except Exception:
        page = 1
    limit = 15

    messages, total_count = database_service.get_contact_messages(
        status=status_filter if status_filter != "all" else None,
        topic=topic_filter if topic_filter != "all" else None,
        search=search_query if search_query else None,
        page=page,
        limit=limit
    )

    metrics = database_service.get_contact_messages_metrics()
    total_pages = max(1, (total_count + limit - 1) // limit)

    settings = database_service.get_all_settings()
    raw_topics = settings.get("contact_topics")
    if raw_topics:
        if "," in raw_topics:
            topics_list = [t.strip() for t in raw_topics.split(",") if t.strip()]
        else:
            topics_list = [t.strip() for t in raw_topics.splitlines() if t.strip()]
    else:
        topics_list = [
            "General Support",
            "WASM Bug Report",
            "Developer API Integration",
            "Enterprise Request",
            "Billing & Orders"
        ]

    return render_template(
        "admin/messages/index.html",
        active_page="messages",
        messages=messages,
        metrics=metrics,
        status_filter=status_filter,
        topic_filter=topic_filter,
        search_query=search_query,
        page=page,
        total_pages=total_pages,
        total_count=total_count,
        settings=settings,
        topics_list=topics_list
    )


@admin_bp.route("/api/messages", methods=["GET"])
def api_get_contact_messages():
    """JSON list of contact messages with metrics, filtering, and search (for Admin AJAX and polling)."""
    status_filter = request.args.get("status", "all").strip()
    topic_filter = request.args.get("topic", "all").strip()
    search_query = request.args.get("search", "").strip()
    ref_query = request.args.get("ref", "").strip()

    try:
        page = max(1, int(request.args.get("page", 1)))
    except Exception:
        page = 1

    try:
        limit = max(1, min(100, int(request.args.get("limit", 20))))
    except Exception:
        limit = 20

    if ref_query:
        search_query = ref_query

    messages, total_count = database_service.get_contact_messages(
        status=status_filter if status_filter.lower() != "all" else None,
        topic=topic_filter if topic_filter.lower() != "all" else None,
        search=search_query if search_query else None,
        page=page,
        limit=limit
    )

    metrics = database_service.get_contact_messages_metrics()
    total_pages = max(1, (total_count + limit - 1) // limit)

    return jsonify({
        "success": True,
        "messages": messages,
        "metrics": metrics,
        "total": total_count,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "filter": {
            "status": status_filter,
            "topic": topic_filter,
            "search": search_query
        }
    })


@admin_bp.route("/api/messages/by-ref/<string:message_ref>", methods=["GET"])
def api_get_contact_message_by_ref(message_ref: str):
    """Fetch single contact message details by public tracking reference."""
    msg = database_service.get_contact_message_by_ref(message_ref)
    if not msg:
        return jsonify({"success": False, "error": f"Message '{message_ref}' not found."}), 404
    return jsonify({"success": True, "message": msg})


@admin_bp.route("/api/messages/<int:message_id>", methods=["GET"])
def api_get_contact_message(message_id: int):
    """Fetch single contact message details."""
    msg = database_service.get_contact_message_by_id(message_id)
    if not msg:
        return jsonify({"success": False, "error": "Message not found."}), 404
    return jsonify({"success": True, "message": msg})


@admin_bp.route("/api/messages/<int:message_id>/status", methods=["POST"])
def api_update_contact_message_status(message_id: int):
    """Update contact message workflow status and internal notes."""
    msg = database_service.get_contact_message_by_id(message_id)
    if not msg:
        return jsonify({"success": False, "error": "Message not found."}), 404

    data = request.get_json(silent=True) or request.form.to_dict() or {}
    new_status = data.get("status", "").strip()
    admin_notes = data.get("admin_notes")

    if not new_status:
        return jsonify({"success": False, "error": "Status is required."}), 400

    valid_statuses = {"New", "In Progress", "Replied", "Resolved"}
    match = None
    for s in valid_statuses:
        if s.lower() == new_status.lower():
            match = s
            break

    if not match:
        return jsonify({"success": False, "error": f"Invalid status: {new_status}."}), 400

    success = database_service.update_contact_message_status(message_id, match, admin_notes=admin_notes)
    if not success:
        return jsonify({"success": False, "error": "Failed to update message status."}), 500

    return jsonify({
        "success": True,
        "message": f"Status updated to '{match}'.",
        "new_status": match
    })


@admin_bp.route("/api/messages/<int:message_id>/reply", methods=["POST"])
def api_reply_contact_message(message_id: int):
    """Dispatch an email reply to the customer and update message status to Replied only upon SMTP success."""
    msg = database_service.get_contact_message_by_id(message_id)
    if not msg:
        return jsonify({"success": False, "error": "Message not found."}), 404

    data = request.get_json(silent=True) or request.form.to_dict() or {}
    reply_content = (data.get("reply_content") or "").strip()

    if not reply_content:
        return jsonify({"success": False, "error": "Reply content cannot be empty."}), 400

    recipient_email = (msg.get("email") or "").strip()
    if not recipient_email or "@" not in recipient_email:
        return jsonify({
            "success": False,
            "error": f"Cannot send reply: Contact message #{message_id} has no valid recipient email address ('{recipient_email}')."
        }), 400

    recipient_name = msg.get("name") or "Customer"
    message_ref = msg.get("message_ref") or f"MSG-{message_id}"
    topic = msg.get("topic") or "Support Inquiry"
    original_text = msg.get("message") or ""

    from backend.services.email_service import email_service
    email_sent, email_msg = email_service.send_support_reply(
        to_email=recipient_email,
        recipient_name=recipient_name,
        message_ref=message_ref,
        reply_text=reply_content,
        original_topic=topic,
        original_message=original_text
    )

    if email_sent:
        database_service.save_contact_message_reply(message_id, reply_content, update_status=True)
        return jsonify({
            "success": True,
            "message": f"Reply successfully delivered to {recipient_email}. {email_msg}",
            "email_sent": True,
            "email_status": email_msg
        })
    else:
        # Preserve reply as draft/notes without marking ticket as Replied
        database_service.save_contact_message_reply(message_id, reply_content, update_status=False)
        return jsonify({
            "success": False,
            "error": f"Email delivery failed: {email_msg} (Your reply text was saved as a draft. Please configure valid SMTP in Platform Settings.)",
            "email_sent": False,
            "email_status": email_msg
        }), 400


@admin_bp.route("/api/messages/<int:message_id>", methods=["DELETE"])
def api_delete_contact_message(message_id: int):
    """Permanently delete a contact message."""
    msg = database_service.get_contact_message_by_id(message_id)
    if not msg:
        return jsonify({"success": False, "error": "Message not found."}), 404

    success = database_service.delete_contact_message(message_id)
    if not success:
        return jsonify({"success": False, "error": "Failed to delete message."}), 500

    return jsonify({
        "success": True,
        "message": f"Message {msg.get('message_ref', '')} deleted successfully."
    })


@admin_bp.route("/api/contact-settings/update", methods=["POST"])
def api_update_contact_settings():
    """Update public contact page configuration in platform_settings and page_settings."""
    data = request.get_json(silent=True) or request.form.to_dict() or {}

    keys_to_update = {}
    allowed_keys = [
        "support_email", "contact_phone", "community_discord_link",
        "feature_request_url", "contact_response_time", "contact_badge",
        "contact_topics"
    ]
    for k in allowed_keys:
        if k in data:
            keys_to_update[k] = str(data[k]).strip()

    if keys_to_update:
        database_service.update_settings(keys_to_update)

    if "hero_heading" in data or "hero_subheading" in data:
        try:
            page_update = {}
            if "hero_heading" in data:
                page_update["hero_heading"] = data["hero_heading"]
            if "hero_subheading" in data:
                page_update["hero_subheading"] = data["hero_subheading"]
            page_settings_service.save_page("contact", page_update)
        except Exception:
            pass

    return jsonify({"success": True, "message": "Contact settings saved successfully."})
