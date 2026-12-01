from flask import Blueprint, jsonify, request, session
from backend.services.html_sanitizer import sanitize_article_html

from backend.services import (
    database_service,
    tool_registry,
    categories_service,
    telemetry_service
)

api_bp = Blueprint("api", __name__, url_prefix="/api")



# --- DYNAMIC TOOL REGISTRY APIS ---

@api_bp.route("/tools", methods=["GET"])
def get_tools():
    category = request.args.get("category", "all")
    search = request.args.get("search", "")
    only_active = request.args.get("active_only", "false").lower() == "true"
    tools = database_service.get_all_tools(category=category, search=search, only_active=only_active)
    return jsonify({"success": True, "data": {"tools": tools, "total": len(tools)}})


@api_bp.route("/tools/rescan", methods=["POST"])
def rescan_tools():
    """Trigger dynamic filesystem discovery for new tools added to tools/ directory."""
    result = tool_registry.discover_and_register()
    tools = database_service.get_all_tools()
    return jsonify({
        "success": True,
        "message": f"Discovered {result['discovered']} tools ({result['errors']} errors).",
        "details": result,
        "tools": tools
    })


@api_bp.route("/tools/<string:tool_id>/toggle-active", methods=["POST"])
def toggle_tool_active(tool_id):
    """Toggle tool active status persistently in SQLite database."""
    tool = database_service.get_tool_by_id_or_slug(tool_id)
    if not tool:
        return jsonify({"success": False, "message": "Tool not found"}), 404

    new_state = not tool["is_active"]
    database_service.set_tool_active_status(tool["id"], new_state)
    return jsonify({
        "success": True,
        "is_active": new_state,
        "message": f"Tool '{tool['name']}' is now {'Active' if new_state else 'Inactive'}"
    })


@api_bp.route("/tools/<string:tool_id>/toggle-visible", methods=["POST"])
def toggle_tool_visible(tool_id):
    """Toggle tool visibility in public frontend."""
    tool = database_service.get_tool_by_id_or_slug(tool_id)
    if not tool:
        return jsonify({"success": False, "message": "Tool not found"}), 404

    new_state = not tool["is_visible"]
    database_service.set_tool_visible_status(tool["id"], new_state)
    return jsonify({
        "success": True,
        "is_visible": new_state,
        "message": f"Tool '{tool['name']}' is now {'Visible' if new_state else 'Hidden'} on frontend"
    })


@api_bp.route("/tools/<string:tool_id>/edit", methods=["POST", "PUT"])
def edit_tool_info(tool_id):
    """Edit tool name, description, icon, or category."""
    data = request.get_json() or {}
    updated = database_service.update_tool_info(tool_id, data)
    if updated:
        tool = database_service.get_tool_by_id_or_slug(tool_id)
        return jsonify({"success": True, "data": tool, "message": "Tool info updated successfully"})
    return jsonify({"success": False, "message": "Tool not found"}), 404


@api_bp.route("/tools/<string:tool_id>/pricing", methods=["POST", "PUT"])
def update_tool_pricing_api(tool_id):
    """Update individual tool pricing model (Free, Freemium, Pro), price, and features."""
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    price_type = data.get("price_type", "Free")
    price = data.get("price", "$0")
    price_period = data.get("price_period", "/mo" if price_type != "Free" else "free")
    price_features = data.get("price_features", "")
    is_featured = bool(data.get("is_featured", False))

    success = database_service.update_tool_pricing(
        tool_id=tool_id,
        price_type=price_type,
        price=price,
        price_period=price_period,
        price_features=price_features,
        is_featured=is_featured
    )
    if success:
        tool = database_service.get_tool_by_id_or_slug(tool_id)
        return jsonify({
            "success": True,
            "data": tool,
            "message": f"Pricing updated for '{tool['name']}' to {price} ({price_type})"
        })
    return jsonify({"success": False, "message": "Tool not found or update failed"}), 404


@api_bp.route("/tools/<string:tool_id>/execute", methods=["POST"])
def execute_tool(tool_id):
    """Execute Python tool code with parameters."""
    params = request.get_json() or {}
    result = tool_registry.execute_tool(tool_id, params)
    return jsonify(result)


# --- TELEMETRY & AUDIT APIS ---

@api_bp.route("/telemetry/stats", methods=["GET"])
def get_stats():
    return jsonify({"success": True, "data": telemetry_service.get_dashboard_stats()})


@api_bp.route("/telemetry/ticker", methods=["GET"])
def get_ticker():
    return jsonify({"success": True, "data": telemetry_service.get_live_ticker()})


# --- CATEGORIES APIS ---

@api_bp.route("/categories", methods=["GET"])
def get_categories():
    return jsonify({"success": True, "data": categories_service.get_all()})


@api_bp.route("/categories", methods=["POST"])
def create_category():
    data = request.get_json() or {}
    cat = categories_service.add_category(data)
    return jsonify({"success": True, "data": cat, "message": "Category created"}), 201


@api_bp.route("/categories/<int:cat_id>", methods=["DELETE"])
def delete_category(cat_id):
    deleted = categories_service.delete_category(cat_id)
    if deleted:
        return jsonify({"success": True, "message": "Category deleted successfully"})
    return jsonify({"success": False, "message": "Category not found"}), 404


@api_bp.route("/categories/<int:cat_id>/visibility", methods=["POST"])
def toggle_category_visibility(cat_id):
    data = request.get_json() or {}
    show = data.get("show_in_nav", True)
    cat = categories_service.toggle_visibility(cat_id, show)
    if cat:
        return jsonify({"success": True, "data": cat})
    return jsonify({"success": False, "message": "Category not found"}), 404


@api_bp.route("/categories/<int:cat_id>", methods=["GET"])
def get_category_api(cat_id):
    cat = categories_service.get_by_id(cat_id)
    if cat:
        return jsonify({"success": True, "data": cat})
    return jsonify({"success": False, "message": "Category not found"}), 404


@api_bp.route("/categories/<int:cat_id>", methods=["PUT", "POST"])
@api_bp.route("/categories/<int:cat_id>/edit", methods=["POST", "PUT"])
def update_category_api(cat_id):
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400

    name = data.get("name")
    if name is not None and not str(name).strip():
        return jsonify({"success": False, "message": "Category name cannot be empty"}), 400

    updated = categories_service.update_category(cat_id, data)
    if updated:
        return jsonify({
            "success": True,
            "message": f"Category '{updated.get('name')}' updated successfully",
            "data": updated
        })
    return jsonify({"success": False, "message": "Category not found or update failed"}), 404


def _require_admin_or_editor():
    """Ensure current session belongs to an authorized staff role."""
    role = session.get("user_role")
    return role in ("admin", "editor", "manager", "staff")


# --- SEO & METADATA APIS ---

@api_bp.route("/seo/global", methods=["POST"])
def update_global_seo():
    if not _require_admin_or_editor():
        return jsonify({"success": False, "error": "Unauthorized: Administrator privileges required."}), 401
    from backend.services.seo_service import SeoService
    seo_service = SeoService(database_service)
    data = request.get_json() or {}
    success = seo_service.update_global_seo_settings(data)
    if success:
        return jsonify({"success": True, "message": "Global SEO configuration saved successfully."})
    return jsonify({"success": False, "error": "Failed to save global SEO settings."}), 500


@api_bp.route("/seo/robots", methods=["POST"])
def update_robots_txt():
    if not _require_admin_or_editor():
        return jsonify({"success": False, "error": "Unauthorized: Administrator privileges required."}), 401
    from backend.services.seo_service import SeoService
    seo_service = SeoService(database_service)
    data = request.get_json() or {}
    rules = data.get("robots_custom_rules") or data.get("rules") or data.get("content") or ""
    success = seo_service.update_global_seo_settings({"robots_custom_rules": rules})
    if success:
        return jsonify({"success": True, "message": "Robots.txt directives saved successfully."})
    return jsonify({"success": False, "error": "Failed to save robots.txt directives."}), 500


@api_bp.route("/seo/tools/<string:tool_id>/ai-generate", methods=["POST"])
def ai_generate_tool_seo(tool_id):
    if not _require_admin_or_editor():
        return jsonify({"success": False, "error": "Unauthorized: Administrator privileges required."}), 401
    from backend.services.seo_service import SeoService
    seo_service = SeoService(database_service)
    tool = database_service.get_tool_by_id_or_slug(tool_id)
    if not tool:
        return jsonify({"success": False, "error": "Tool not found"}), 404
    ai_seo = seo_service.generate_ai_tool_seo(dict(tool))
    return jsonify({"success": True, "data": ai_seo})


@api_bp.route("/seo/tools/<string:tool_id>", methods=["POST"])
def save_tool_seo(tool_id):
    if not _require_admin_or_editor():
        return jsonify({"success": False, "error": "Unauthorized: Administrator privileges required."}), 401
    data = request.get_json() or {}
    tool = database_service.get_tool_by_id_or_slug(tool_id)
    if not tool:
        return jsonify({"success": False, "error": "Tool not found"}), 404
    
    # Update tool record in SQLite
    real_id = tool["id"]
    seo_title = (data.get("seo_title") or "").strip()
    meta_desc = (data.get("meta_description") or "").strip()
    meta_keywords = (data.get("meta_keywords") or "").strip()
    
    with database_service.get_connection() as conn:
        conn.execute("""
            UPDATE tools 
            SET seo_title = ?, meta_description = ?, meta_keywords = ?
            WHERE id = ?
        """, (seo_title or None, meta_desc or None, meta_keywords or None, real_id))
        conn.commit()
    return jsonify({"success": True, "message": "Tool SEO metadata updated successfully."})



@api_bp.route("/media/upload", methods=["POST"])
def api_upload_media_file():
    """Upload media/image file for rich text editor and media library."""
    if not _require_admin_or_editor():
        return jsonify({"success": False, "error": "Unauthorized: Administrator privileges required."}), 403

    from backend.services.media_service import media_service
    uploaded_files = request.files.getlist("files[]") or request.files.getlist("file") or request.files.getlist("image")
    if not uploaded_files and request.files:
        uploaded_files = list(request.files.values())

    if not uploaded_files:
        return jsonify({"success": False, "error": "No file uploaded."}), 400

    folder = request.form.get("folder", "SEO Articles")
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

    item = saved_items[0] if saved_items else None
    return jsonify({
        "success": True,
        "message": f"Successfully uploaded {len(saved_items)} file(s).",
        "url": item.get("file_url") if item else "",
        "media": item,
        "items": saved_items
    })

@api_bp.route("/seo/tools/<string:tool_id>/content", methods=["GET"])
def get_tool_article_content(tool_id):
    """Retrieve tool-specific editorial SEO article and FAQ content."""
    tool = database_service.get_tool_by_id_or_slug(tool_id)
    if not tool:
        return jsonify({"success": False, "error": "Tool not found"}), 404

    content = database_service.get_tool_seo_content(tool["id"])
    return jsonify({
        "success": True,
        "tool_id": tool["id"],
        "tool_name": tool["name"],
        "has_content": bool(content and (content.get("article_heading") or content.get("article_body_html"))),
        "data": content or {
            "article_heading": "",
            "article_intro": "",
            "article_body_html": "",
            "custom_faqs": "",
            "faqs_list": []
        }
    })


@api_bp.route("/seo/tools/<string:tool_id>/content", methods=["POST", "PUT"])
def save_tool_article_content(tool_id):
    """Save or update tool-specific editorial SEO article with server-side sanitization."""
    if not _require_admin_or_editor():
        return jsonify({"success": False, "error": "Unauthorized: Administrator privileges required."}), 403

    tool = database_service.get_tool_by_id_or_slug(tool_id)
    if not tool:
        return jsonify({"success": False, "error": "Tool not found"}), 404

    data = request.get_json(silent=True) or request.form.to_dict() or {}
    heading = (data.get("article_heading") or "").strip()
    intro = (data.get("article_intro") or "").strip()
    raw_body = (data.get("article_body_html") or "").strip()

    # Server-side HTML Sanitization (Strict XSS & attack prevention)
    clean_body = sanitize_article_html(raw_body)

    # Process structured FAQs if provided
    raw_faqs = data.get("custom_faqs")
    clean_faqs_list = []
    if isinstance(raw_faqs, list):
        for item in raw_faqs:
            if isinstance(item, dict):
                q = str(item.get("question") or "").strip()
                a = str(item.get("answer") or "").strip()
                if q and a:
                    clean_faqs_list.append({"question": q, "answer": a})
    elif isinstance(raw_faqs, str) and raw_faqs.strip():
        try:
            import json
            parsed = json.loads(raw_faqs)
            if isinstance(parsed, list):
                for item in parsed:
                    if isinstance(item, dict):
                        q = str(item.get("question") or "").strip()
                        a = str(item.get("answer") or "").strip()
                        if q and a:
                            clean_faqs_list.append({"question": q, "answer": a})
        except Exception:
            pass

    clean_payload = {
        "article_heading": heading,
        "article_intro": intro,
        "article_body_html": clean_body,
        "custom_faqs": clean_faqs_list
    }

    success = database_service.save_tool_seo_content(tool["id"], clean_payload)
    if success:
        return jsonify({
            "success": True,
            "message": f"In-depth SEO article for '{tool['name']}' saved successfully.",
            "data": clean_payload
        })
    return jsonify({"success": False, "error": "Failed to persist tool SEO article."}), 500


@api_bp.route("/seo/tools/<string:tool_id>/content", methods=["DELETE"])
def delete_tool_article_content(tool_id):
    """Clear/remove tool-specific article, safely restoring the universal blueprint fallback."""
    if not _require_admin_or_editor():
        return jsonify({"success": False, "error": "Unauthorized: Administrator privileges required."}), 403

    tool = database_service.get_tool_by_id_or_slug(tool_id)
    if not tool:
        return jsonify({"success": False, "error": "Tool not found"}), 404

    success = database_service.delete_tool_seo_content(tool["id"])
    if success:
        return jsonify({
            "success": True,
            "message": f"Custom article cleared for '{tool['name']}'. Default universal blueprint restored."
        })
    return jsonify({"success": False, "error": "Failed to reset tool SEO article."}), 500


@api_bp.route("/seo/pages/<string:page_id>/ai-generate", methods=["POST"])
def ai_generate_page_seo(page_id):
    if not _require_admin_or_editor():
        return jsonify({"success": False, "error": "Unauthorized: Administrator privileges required."}), 401
    from backend.services.seo_service import SeoService
    seo_service = SeoService(database_service)
    page_data = {"id": page_id, "name": page_id.replace("-", " ").title(), "slug": f"/{page_id}"}
    ai_seo = seo_service.generate_ai_page_seo(page_data)
    return jsonify({"success": True, "data": ai_seo})


@api_bp.route("/seo/pages/<string:page_id>", methods=["POST"])
def save_page_seo(page_id):
    if not _require_admin_or_editor():
        return jsonify({"success": False, "error": "Unauthorized: Administrator privileges required."}), 401
    from backend.services.page_settings_service import page_settings_service
    data = request.get_json() or {}
    result = page_settings_service.save_page(page_id, data)
    if result and result.get("success"):
        return jsonify({
            "success": True,
            "message": f"Page '{page_id}' SEO saved successfully.",
            "data": result.get("page")
        })
    return jsonify({"success": False, "error": "Failed to save page SEO settings."}), 500




# ---------------------------------------------------------------------------
# SUBSCRIPTION & PAYMENT CHECKOUT APIS
# ---------------------------------------------------------------------------

@api_bp.route("/subscription/submit-payment", methods=["POST"])
def api_submit_payment_proof():
    """
    Handle payment proof submission from checkout page (AJAX FormData).
    Validates plan, billing cycle, transaction ID, and optional receipt file.
    Creates a pending subscription order for administrative verification.
    """
    from backend.services.auth_service import auth_service
    from backend.services.security_service import security_service
    import werkzeug.utils
    import uuid

    # Support both FormData and JSON payloads
    if request.is_json:
        payload = request.get_json() or {}
    else:
        payload = request.form.to_dict()

    plan_raw = (payload.get("plan") or payload.get("plan_id") or "").strip()
    billing_cycle = (payload.get("billing_cycle") or "monthly").strip().lower()
    if billing_cycle not in ("monthly", "yearly"):
        billing_cycle = "monthly"

    txn_id = (payload.get("transaction_id") or "").strip()
    payment_method = (payload.get("payment_method") or "Manual Bank Transfer").strip()
    sender_account = (payload.get("sender_account") or "").strip()
    user_notes = (payload.get("user_notes") or payload.get("notes") or "").strip()

    # Resolve plan securely from server-side database
    plan_obj = database_service.get_plan_by_id(plan_raw)
    if not plan_obj or plan_obj.get("id") == "free" or not plan_obj.get("is_active", 1):
        return jsonify({"success": False, "error": f"Invalid or inactive subscription tier: '{plan_raw}'"}), 400

    # User identification: session takes precedence, then submitted email
    user_id = session.get("user_id")
    current_user = auth_service.get_user_by_id(user_id) if user_id else None

    user_name = payload.get("user_name", "").strip()
    user_email = payload.get("user_email", "").strip().lower()

    if current_user:
        user_id = current_user["id"]
        user_name = current_user.get("name") or user_name or "Subscriber"
        user_email = current_user.get("email") or user_email
    elif user_email:
        existing = auth_service.get_user_by_email(user_email)
        if existing:
            user_id = existing["id"]
            user_name = existing.get("name") or user_name or "Subscriber"
        else:
            user_id = None
            if not user_name:
                user_name = user_email.split("@")[0].title()
    else:
        return jsonify({
            "success": False,
            "requires_login": True,
            "error": "Please provide an account email or log in before submitting payment proof."
        }), 401

    if not txn_id:
        return jsonify({
            "success": False,
            "error": "Transaction ID (Reference Number) is required to verify your transfer."
        }), 400

    # Prevent duplicate transaction submissions
    if database_service.check_duplicate_transaction(txn_id):
        return jsonify({
            "success": False,
            "error": f"Transaction ID '{txn_id}' has already been registered in our records."
        }), 409

    # Server-side canonical pricing calculation
    amount = float(plan_obj.get(f"price_{billing_cycle}", plan_obj.get("price_monthly", 0)))

    # Handle receipt screenshot upload if provided
    receipt_proof_url = ""
    receipt_file = request.files.get("receipt_file")
    if receipt_file and receipt_file.filename:
        safe_filename = werkzeug.utils.secure_filename(receipt_file.filename)
        ext = os.path.splitext(safe_filename)[1].lower()
        if ext in (".jpg", ".jpeg", ".png", ".webp", ".pdf"):
            unique_name = f"receipt_{uuid.uuid4().hex[:10]}{ext}"
            upload_dir = os.path.join("frontend", "static", "uploads", "receipts")
            os.makedirs(upload_dir, exist_ok=True)
            file_dest = os.path.join(upload_dir, unique_name)
            receipt_file.save(file_dest)
            receipt_proof_url = f"/static/uploads/receipts/{unique_name}"

    combined_notes = []
    if sender_account:
        combined_notes.append(f"Sender: {sender_account}")
    if user_notes:
        combined_notes.append(user_notes)
    notes_str = " | ".join(combined_notes)

    # Persist order to database with status Pending
    order = database_service.create_subscription_order(
        user_id=user_id,
        user_name=user_name,
        user_email=user_email,
        plan=plan_obj.get("name", plan_raw),
        billing_cycle=billing_cycle,
        amount=amount,
        payment_method=payment_method,
        transaction_id=txn_id,
        receipt_proof=receipt_proof_url,
        notes=notes_str,
        payment_type="manual",
        status="Pending"
    )

    try:
        security_service.log_security_event(
            "SUBSCRIPTION_ORDER_CREATED",
            request.remote_addr or "127.0.0.1",
            user_email,
            f"Order {order.get('order_code')} created for {plan_obj.get('name')} (${amount})"
        )
    except Exception:
        pass

    return jsonify({
        "success": True,
        "order_code": order.get("order_code"),
        "order_id": order.get("id"),
        "plan": plan_obj.get("name"),
        "amount": amount,
        "billing_cycle": billing_cycle,
        "message": f"Payment proof for order {order.get('order_code')} submitted successfully. An administrator will verify and activate your access."
    })


@api_bp.route("/subscription/create-checkout-session", methods=["POST"])
def api_create_checkout_session():
    """
    Handle automated checkout session creation (Stripe).
    If Stripe keys are absent, returns graceful status informing user to use manual transfer.
    """
    from backend.services.payment_service import payment_service
    from backend.services.auth_service import auth_service
    import uuid

    data = request.get_json() or {}
    plan_raw = (data.get("plan") or data.get("plan_id") or "pro").strip()
    billing_cycle = (data.get("billing_cycle") or "monthly").strip().lower()
    if billing_cycle not in ("monthly", "yearly"):
        billing_cycle = "monthly"

    plan_obj = database_service.get_plan_by_id(plan_raw)
    if not plan_obj or plan_obj.get("id") == "free" or not plan_obj.get("is_active", 1):
        return jsonify({"success": False, "error": f"Invalid subscription tier '{plan_raw}'"}), 400

    user_id = session.get("user_id")
    current_user = auth_service.get_user_by_id(user_id) if user_id else None
    user_email = (data.get("user_email") or (current_user.get("email") if current_user else "")).strip().lower()
    user_name = current_user.get("name") if current_user else (user_email.split("@")[0].title() if user_email else "Customer")

    if not payment_service.is_configured:
        temp_code = f"ORD-{uuid.uuid4().hex[:6].upper()}"
        return jsonify({
            "success": True,
            "gateway_status": "unconfigured",
            "order_code": temp_code,
            "plan": plan_obj.get("name"),
            "amount": float(plan_obj.get(f"price_{billing_cycle}", plan_obj.get("price_monthly", 0))),
            "message": "Live automated credit card processing requires STRIPE_SECRET_KEY in the environment. Please use the Manual Proof / Bank Transfer tab to submit your transaction reference for express verification."
        })

    result = payment_service.create_checkout_session(
        user_id=user_id or 0,
        user_email=user_email,
        user_name=user_name,
        plan=plan_obj.get("id", plan_raw),
        billing_cycle=billing_cycle,
        client_ip=request.remote_addr or "127.0.0.1"
    )

    if result.get("success"):
        return jsonify({
            "success": True,
            "checkout_url": result.get("checkout_url"),
            "session_id": result.get("session_id"),
            "order_code": result.get("order_code")
        })
    else:
        return jsonify({
            "success": False,
            "error": result.get("error", "Unable to initialize card checkout session.")
        }), 500
