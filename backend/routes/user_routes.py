from pathlib import Path
from flask import Blueprint, render_template, render_template_string, abort, request, jsonify, send_from_directory, redirect, url_for, session

from backend.services import database_service, categories_service, tool_registry, blog_service
from backend.services.tool_dispatcher import tool_dispatcher
from backend.services.auth_service import auth_service


user_bp = Blueprint("user", __name__)


BASE_DIR = Path(__file__).resolve().parent.parent.parent
TOOLS_DIR = BASE_DIR / "tools"
PUBLIC_TEMPLATES_DIR = BASE_DIR / "frontend" / "public"
if not PUBLIC_TEMPLATES_DIR.exists() and (BASE_DIR / "app" / "templates" / "public").exists():
    PUBLIC_TEMPLATES_DIR = BASE_DIR / "app" / "templates" / "public"


@user_bp.context_processor
def inject_global_public_context():
    try:
        categories = categories_service.get_all()
        tools = database_service.get_all_tools(only_active=True)
    except Exception:
        categories = []
        tools = []
    
    user_id = session.get("user_id")
    current_user = auth_service.get_user_by_id(user_id) if user_id else None
    return dict(categories=categories, tools=tools, current_user=current_user)


# --- CORE PUBLIC HOME & PAGES ---

@user_bp.route("/")
@user_bp.route("/home")
@user_bp.route("/home.html")
def home():
    """Main Public Landing Page (New Designer Theme)."""
    raw_tools = database_service.get_all_tools(only_active=True)
    categories = categories_service.get_all()
    all_tools = []
    for t in raw_tools:
        t_copy = dict(t)
        t_copy["icon"] = _resolve_tool_icon(
            slug=t_copy.get("slug", ""),
            name=t_copy.get("name", ""),
            category=t_copy.get("category", ""),
            current_icon=t_copy.get("icon", "build")
        )
        all_tools.append(t_copy)

    # Fetch published blog posts for the homepage section
    try:
        published_posts = blog_service.get_all_posts(status="Published")
    except Exception:
        published_posts = []

    return render_template(
        "public/home.html",
        tools=all_tools,
        categories=categories,
        blog_posts=published_posts
    )



@user_bp.route("/screens")
@user_bp.route("/screens.html")
@user_bp.route("/index.html")
def screens_launcher():
    """Live 25-Screen Launcher / Directory."""
    return render_template("public/index.html")


def _resolve_tool_icon(slug: str = "", name: str = "", category: str = "", current_icon: str = "build") -> str:
    """Smart icon resolver so tools don't all show the default wrench icon."""
    if current_icon and current_icon not in ("build", "wrench", "settings", "home"):
        return current_icon

    s = (slug or "").lower()
    n = (name or "").lower()
    c = (category or "").lower()

    # Image tools (check image first to prevent 'age' inside 'image' collision)
    if "compress" in s or "compress" in n:
        return "compress"
    if "crop" in s or "crop" in n:
        return "crop"
    if "favicon" in s or "favicon" in n:
        return "star"
    if "convert" in s or "to-jpg" in s or "to-png" in s or "avif" in s:
        return "transform"
    if "jpg" in s or "png" in s or "photo" in s or "image" in s or "image" in c:
        return "photo_size_select_actual"

    # Calculators
    if "age-calculator" in s or "age calc" in n:
        return "cake"
    if "domain-age" in s:
        return "history"
    if "hour" in s or "time" in s:
        return "schedule"
    if "calc" in s or "calc" in c:
        return "calculate"

    # Domains & Web
    if "whois" in s or "hosting" in s:
        return "dns"
    if "domain" in s or "domain" in c:
        return "language"
    if "facebook" in s or "video" in s or "download" in s:
        return "download_for_offline"
    if "meta" in s or "tag" in s:
        return "label"
    if "qr" in s or "barcode" in s:
        return "qr_code"

    # Security & Generators
    if "password" in s or "pass" in s:
        return "key"
    if "credit" in s or "card" in s:
        return "credit_card"
    if "name" in s or "fake" in s:
        return "badge"
    if "binary" in s or "hex" in s or "md5" in s or "hash" in s:
        return "pin"
    if "text" in s or "word" in s or "case" in s:
        return "text_fields"
    if "json" in s or "code" in s or "dev" in c:
        return "code"
    return "auto_awesome"


@user_bp.route("/all-tools")
@user_bp.route("/tools")
def public_tools_directory():
    """All Tools Public Directory."""
    category = request.args.get("category", "all")
    search = request.args.get("search", "")
    raw_tools = database_service.get_all_tools(only_active=True)
    categories = categories_service.get_all()

    # Enhance tools with smart icons if needed
    all_tools = []
    for t in raw_tools:
        t_copy = dict(t)
        t_copy["icon"] = _resolve_tool_icon(
            slug=t_copy.get("slug", ""),
            name=t_copy.get("name", ""),
            category=t_copy.get("category", ""),
            current_icon=t_copy.get("icon", "build")
        )
        all_tools.append(t_copy)

    # Group tools by category for shelf display
    tools_by_cat = {}
    for t in all_tools:
        c_name = t.get("category") or "Other Tools"
        if c_name not in tools_by_cat:
            tools_by_cat[c_name] = []
        tools_by_cat[c_name].append(t)

    grouped_categories = []
    for cat in categories:
        c_name = cat["name"]
        cat_tools = tools_by_cat.get(c_name, [])
        if cat_tools:
            grouped_categories.append({
                "name": c_name,
                "icon": cat.get("icon", "grid_view"),
                "description": cat.get("description", f"Curated on-device tools for {c_name}"),
                "tool_count": len(cat_tools),
                "tools": cat_tools
            })

    # Add any tools in categories not registered in default categories
    registered_names = set(c["name"] for c in categories)
    for c_name, c_tools in tools_by_cat.items():
        if c_name not in registered_names and c_tools:
            grouped_categories.append({
                "name": c_name,
                "icon": "auto_awesome",
                "description": f"Curated tools in {c_name}",
                "tool_count": len(c_tools),
                "tools": c_tools
            })

    # Extract curated Popular Tools & Discover More Tools for sidebar
    popular_slugs = ["age-calculator", "avif-to-jpg", "compress-jpeg-to-100kb", "domain-hosting-checker", "binary-to-text"]
    popular_tools = [t for t in all_tools if t.get("slug") in popular_slugs]
    if len(popular_tools) < 5:
        seen = set(t.get("slug") for t in popular_tools)
        for t in all_tools:
            if t.get("slug") not in seen:
                popular_tools.append(t)
                seen.add(t.get("slug"))
                if len(popular_tools) >= 5:
                    break

    popular_slug_set = set(t.get("slug") for t in popular_tools)
    discover_candidates = ["domain-age-checker", "facebook-video-downloader", "fake-name-generator", "credit-card-generator", "crop-image", "hours-calculator", "favicon-generator", "compress-png"]
    discover_tools = [t for t in all_tools if t.get("slug") in discover_candidates and t.get("slug") not in popular_slug_set]
    if len(discover_tools) < 6:
        for t in all_tools:
            if t.get("slug") not in popular_slug_set and t not in discover_tools:
                discover_tools.append(t)
                if len(discover_tools) >= 6:
                    break

    if (PUBLIC_TEMPLATES_DIR / "all-tools.html").exists():
        return render_template(
            "public/all-tools.html",
            tools=all_tools,
            popular_tools=popular_tools,
            discover_tools=discover_tools,
            categories=categories,
            grouped_categories=grouped_categories,
            current_category=category,
            current_search=search
        )


    
    tools = database_service.get_all_tools(category=category, search=search, only_active=True)
    return render_template(
        "admin/tools_directory.html",
        active_page="tools",
        tools_data={"tools": tools, "total": len(tools), "page": 1, "total_pages": 1},
        categories=categories,
        current_category=category,
        current_search=search
    )



# --- CATEGORY HUB ROUTES ---

CATEGORY_TEMPLATE_MAP = {
    "development": "category-development.html",
    "developer-tools": "category-development.html",
    "text-analysis": "category-text-analysis.html",
    "calculators": "category-calculators.html",
    "design-studio": "category-design-studio.html",
    "domains": "category-domains.html",
    "image-editing": "category-image-editing.html",
    "keywords": "category-keywords.html",
    "meta-tags": "category-meta-tags.html",
    "pdf-tools": "category-pdf-tools.html",
    "utilities": "category-utilities.html",
    "web-management": "category-web-management.html",
    "web-tracking": "category-web-tracking.html",
    "backlinks": "category-backlinks.html"
}

@user_bp.route("/category/<string:cat_slug>")
@user_bp.route("/categories/<string:cat_slug>")
@user_bp.route("/<string:cat_file>.html")
def view_category(cat_slug=None, cat_file=None):
    """View Category Hubs with custom designer screens."""
    key = (cat_slug or cat_file or "").lower().replace("category-", "").replace(".html", "").replace("_", "-")
    template_name = CATEGORY_TEMPLATE_MAP.get(key) or f"category-{key}.html"
    
    if (PUBLIC_TEMPLATES_DIR / template_name).exists():
        tools = database_service.get_all_tools(only_active=True)
        return render_template(f"public/{template_name}", tools=tools)
    
    # Check if direct html file exists in public/
    direct_file = f"{cat_slug or cat_file}.html"
    if (PUBLIC_TEMPLATES_DIR / direct_file).exists():
        return render_template(f"public/{direct_file}")

    return redirect("/all-tools")


# --- STATIC PAGES (PRICING, ABOUT, AUTH, DOCS) ---

@user_bp.route("/pricing")
@user_bp.route("/pricing.html")
def pricing():
    tools = database_service.get_all_tools(only_active=True)
    categories = categories_service.get_all()
    plans = database_service.get_all_plans(only_active=True)
    return render_template("public/pricing.html", tools=tools, categories=categories, plans=plans)


# ---------------------------------------------------------------------------
# SUBSCRIPTION CHECKOUT FLOW
# ---------------------------------------------------------------------------

def _get_plan_safe(plan_id: str):
    """Return a validated plan dict or None. Never trusts client-supplied price."""
    if not plan_id:
        return None
    p = database_service.get_plan_by_id(plan_id)
    if not p or not p.get("is_active", 1):
        return None
    return p


@user_bp.route("/subscription/checkout")
def subscription_checkout():
    """Render the checkout page for a chosen plan + billing cycle."""
    plan_id    = request.args.get("plan", "").strip().lower()
    billing    = request.args.get("billing", "monthly").strip().lower()
    if billing not in ("monthly", "yearly"):
        billing = "monthly"

    plan = _get_plan_safe(plan_id)
    if not plan or plan_id == "free":
        # Free plan — no checkout needed
        return redirect("/all-tools")

    price = float(plan.get(f"price_{billing}", plan.get("price_monthly", 0)))
    settings = database_service.get_all_settings()
    manual_instructions = settings.get("manual_payment_instructions", "")
    import os as _os
    stripe_pub_key = _os.getenv("STRIPE_PUBLISHABLE_KEY", "") if _os.getenv("STRIPE_PUBLISHABLE_KEY", "").startswith("pk_") else ""

    # Build site_settings dict for payment account info on checkout page
    site_settings = {
        "payment_instructions":     manual_instructions,
        "payment_bank_name":        settings.get("payment_bank_name", ""),
        "payment_bank_title":       settings.get("payment_bank_title", ""),
        "payment_bank_account":     settings.get("payment_bank_account", ""),
        "payment_bank_iban":        settings.get("payment_bank_iban", ""),
        "payment_easypaisa_number": settings.get("payment_easypaisa_number", ""),
        "payment_easypaisa_title":  settings.get("payment_easypaisa_title", ""),
        "payment_jazzcash_number":  settings.get("payment_jazzcash_number", ""),
        "payment_jazzcash_title":   settings.get("payment_jazzcash_title", ""),
        "payment_usdt_address":     settings.get("payment_usdt_address", ""),
    }

    # Use configured database plan name with graceful fallbacks
    selected_plan_name = plan.get("name") or {"plus": "Plus Creator", "pro": "Pro Enterprise"}.get(plan_id, plan_id.title())

    # Tier prices for the plan-switcher buttons on the checkout page
    _plus = database_service.get_plan_by_id("plus") or {}
    _pro  = database_service.get_plan_by_id("pro")  or {}
    plus_monthly = float(_plus.get("price_monthly", 12))
    plus_yearly  = float(_plus.get("price_yearly",  99))
    pro_monthly  = float(_pro.get("price_monthly",  19))
    pro_yearly   = float(_pro.get("price_yearly",  169))

    return render_template(
        "public/checkout/index.html",
        plan=plan,
        billing=billing,
        price=price,
        manual_instructions=manual_instructions,
        stripe_pub_key=stripe_pub_key,
        selected_plan=plan_id,
        selected_plan_name=selected_plan_name,
        selected_amount=price,
        selected_cycle=billing,
        site_settings=site_settings,
        plus_monthly=plus_monthly,
        plus_yearly=plus_yearly,
        pro_monthly=pro_monthly,
        pro_yearly=pro_yearly,
        current_user=auth_service.get_user_by_id(session.get("user_id")) if session.get("user_id") else None
    )


@user_bp.route("/subscription/initiate", methods=["POST"])
def subscription_initiate():
    """
    POST: Customer submits a manual payment request.
    Validates all fields server-side, creates a Pending order, returns confirmation.
    """
    from backend.services.security_service import security_service
    plan_id  = request.form.get("plan_id", "").strip().lower()
    billing  = request.form.get("billing_cycle", "monthly").strip().lower()
    txn_id   = request.form.get("transaction_id", "").strip()
    notes    = request.form.get("notes", "").strip()

    if billing not in ("monthly", "yearly"):
        billing = "monthly"

    plan = _get_plan_safe(plan_id)
    if not plan or plan_id == "free":
        return redirect("/all-tools")

    # Require login for paid subscriptions
    user_id   = session.get("user_id")
    user_name = session.get("user_name", "Guest")
    user_email = session.get("user_email", "")

    if not user_id:
        return redirect(f"/login?next=/subscription/checkout?plan={plan_id}&billing={billing}")

    user_obj = auth_service.get_user_by_id(user_id)
    if user_obj:
        user_name  = user_obj.get("name", user_name)
        user_email = user_obj.get("email", user_email)

    # Validate transaction ID
    if not txn_id:
        plan_price = float(plan.get(f"price_{billing}", plan.get("price_monthly", 0)))
        settings   = database_service.get_all_settings()
        return render_template(
            "public/checkout/index.html",
            plan=plan,
            billing=billing,
            price=plan_price,
            manual_instructions=settings.get("manual_payment_instructions", ""),
            stripe_pub_key="",
            current_user=user_obj,
            error="Transaction ID is required. Please paste your payment reference."
        )

    # Prevent duplicate transaction ID submission
    if database_service.check_duplicate_transaction(txn_id):
        plan_price = float(plan.get(f"price_{billing}", plan.get("price_monthly", 0)))
        settings   = database_service.get_all_settings()
        return render_template(
            "public/checkout/index.html",
            plan=plan,
            billing=billing,
            price=plan_price,
            manual_instructions=settings.get("manual_payment_instructions", ""),
            stripe_pub_key="",
            current_user=user_obj,
            error="This transaction ID has already been submitted. If you believe this is an error, please contact support."
        )

    # Canonical server-side price — never trust client
    amount = float(plan.get(f"price_{billing}", plan.get("price_monthly", 0)))

    # Save order to DB
    order = database_service.create_subscription_order(
        user_id=user_id,
        user_name=user_name,
        user_email=user_email,
        plan=plan.get("name", plan_id),
        billing_cycle=billing,
        amount=amount,
        payment_method="Manual Bank Transfer",
        transaction_id=txn_id,
        notes=notes,
        payment_type="manual",
        status="Pending"
    )

    security_service.log_security_event(
        "MANUAL_PAYMENT_SUBMITTED",
        request.remote_addr or "unknown",
        user_email,
        f"Order {order.get('order_code')} | Plan: {plan.get('name')} | TxID: {txn_id}"
    )

    return render_template(
        "public/checkout/success.html",
        order=order,
        plan=plan,
        billing=billing,
        amount=amount,
        current_user=user_obj
    )


@user_bp.route("/subscription/stripe-initiate", methods=["POST"])
def subscription_stripe_initiate():
    """Create a Stripe checkout session and redirect to Stripe-hosted page."""
    from backend.services.payment_service import payment_service
    plan_id = request.form.get("plan_id", "").strip().lower()
    billing = request.form.get("billing_cycle", "monthly").strip().lower()

    plan = _get_plan_safe(plan_id)
    if not plan or plan_id == "free":
        return redirect("/all-tools")

    user_id = session.get("user_id")
    if not user_id:
        return redirect(f"/login?next=/subscription/checkout?plan={plan_id}&billing={billing}")

    user_obj   = auth_service.get_user_by_id(user_id) or {}
    user_email = user_obj.get("email", "")
    user_name  = user_obj.get("name", "Customer")

    result = payment_service.create_checkout_session(
        user_id=user_id,
        user_email=user_email,
        user_name=user_name,
        plan=plan_id,
        billing_cycle=billing,
        client_ip=request.remote_addr or "127.0.0.1"
    )

    if result.get("success") and result.get("checkout_url"):
        return redirect(result["checkout_url"])

    # Stripe not configured — fall back to manual checkout
    return redirect(f"/subscription/checkout?plan={plan_id}&billing={billing}")


@user_bp.route("/subscription/success")
def subscription_success():
    """Landing page after a Stripe-hosted or manual checkout completes."""
    order_code = request.args.get("order_code", "").strip()
    order = None
    if order_code:
        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM subscription_orders WHERE order_code = ?", (order_code,))
            row = cursor.fetchone()
            if row:
                order = dict(row)
    if not order:
        order = {
            "order_code": order_code or "ORD-PENDING",
            "plan": "Selected Tier",
            "amount": 0.0,
            "status": "Pending"
        }
    user_id = session.get("user_id")
    current_user = auth_service.get_user_by_id(user_id) if user_id else None
    return render_template("public/checkout/success.html", order=order, current_user=current_user)


@user_bp.route("/subscription/cancel")
def subscription_cancel():
    """Customer cancelled from checkout."""
    order_code = request.args.get("order_code", "").strip()
    return render_template("public/checkout/cancel.html", order_code=order_code)


@user_bp.route("/about")
@user_bp.route("/about.html")
def about():
    return render_template("public/about.html")


# Rate limit storage for contact submissions: {ip: [timestamp1, timestamp2, ...]}
_contact_rate_limits = {}

@user_bp.route("/contact")
@user_bp.route("/contact.html")
def contact():
    # Load dynamic page settings for contact
    page_data = None
    try:
        from backend.services import page_settings_service
        page_data = page_settings_service.get_page("contact")
    except Exception:
        pass

    if not page_data:
        page_data = {
            "title": "Contact Support & Community — ToolVerse",
            "meta_description": "Get in touch with the ToolVerse engineering team for questions, feature requests, or partnerships.",
            "hero_heading": "We’d Love to Hear From You",
            "hero_subheading": "Have questions about our WASM tools, developer APIs, or custom tool requests? Drop us a message below!"
        }

    # Load dynamic platform settings
    try:
        settings = database_service.get_all_settings()
    except Exception:
        settings = {}

    support_email = settings.get("support_email") or "support@toolverse.dev"
    contact_phone = settings.get("contact_phone") or ""
    community_discord = settings.get("community_discord_link") or settings.get("social_discord") or "https://discord.gg/toolverse"
    feature_request_url = settings.get("feature_request_url") or "#contactForm"
    contact_response_time = settings.get("contact_response_time") or "within 2 hours"
    contact_badge = settings.get("contact_badge") or "24/7 Global Support"

    # Support topics
    raw_topics = settings.get("contact_topics")
    if raw_topics:
        if "," in raw_topics:
            topics = [t.strip() for t in raw_topics.split(",") if t.strip()]
        else:
            topics = [t.strip() for t in raw_topics.splitlines() if t.strip()]
    else:
        topics = [
            "General Support",
            "WASM Bug Report",
            "Developer API Integration",
            "Enterprise Request",
            "Billing & Orders"
        ]

    return render_template(
        "public/contact.html",
        page=page_data,
        support_email=support_email,
        contact_phone=contact_phone,
        community_discord_link=community_discord,
        feature_request_url=feature_request_url,
        contact_response_time=contact_response_time,
        contact_badge=contact_badge,
        contact_topics=topics,
        platform_settings=settings
    )


@user_bp.route("/api/contact/submit", methods=["POST"])
@user_bp.route("/api/contact", methods=["POST"])
def submit_contact_message():
    """Handle public customer contact form submissions with validation and spam protection."""
    import time
    import re
    from flask import request, jsonify

    # 1. Parse payload (JSON or Form-data)
    data = request.get_json(silent=True) or request.form.to_dict() or {}

    # 2. Honeypot check (anti-bot trap)
    honeypot = data.get("_hp_check", "")
    if honeypot:
        return jsonify({"success": False, "error": "Submission rejected."}), 400

    # 3. IP Rate Limiting (max 5 per 5 minutes per IP)
    client_ip = request.headers.get("X-Forwarded-For", request.remote_addr) or "127.0.0.1"
    if "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

    now = time.time()
    ip_history = _contact_rate_limits.get(client_ip, [])
    ip_history = [t for t in ip_history if now - t < 300]
    if len(ip_history) >= 5:
        return jsonify({"success": False, "error": "Too many requests. Please wait a few minutes before submitting another message."}), 429
    ip_history.append(now)
    _contact_rate_limits[client_ip] = ip_history

    # 4. Field validation
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    topic = (data.get("topic") or "").strip()
    message = (data.get("message") or "").strip()

    if not name or len(name) < 2 or len(name) > 100:
        return jsonify({"success": False, "error": "Please provide a valid name (2 to 100 characters)."}), 400

    email_pattern = r"^[\w\.\-\+]+@[\w\.\-]+\.[a-zA-Z]{2,}$"
    if not email or not re.match(email_pattern, email) or len(email) > 120:
        return jsonify({"success": False, "error": "Please provide a valid email address."}), 400

    if not topic:
        topic = "General Support"
    if len(topic) > 100:
        topic = topic[:100]

    if not message or len(message) < 5 or len(message) > 5000:
        return jsonify({"success": False, "error": "Please provide a detailed message (between 5 and 5000 characters)."}), 400

    user_agent = request.headers.get("User-Agent", "")[:250]

    # 5. Persist to database
    try:
        created = database_service.create_contact_message(
            name=name,
            email=email,
            topic=topic,
            message=message,
            ip_address=client_ip,
            user_agent=user_agent
        )
    except Exception as e:
        return jsonify({"success": False, "error": f"Failed to save message: {str(e)}"}), 500

    # 6. Verify record is in database
    msg_ref = created.get("message_ref")
    persisted = database_service.get_contact_message_by_ref(msg_ref)
    if not persisted:
        return jsonify({"success": False, "error": "Failed to verify saved message in database."}), 500

    return jsonify({
        "success": True,
        "message_ref": msg_ref,
        "message": "Thank you! Your message has been received. Our team will review and respond shortly."
    }), 200


@user_bp.route("/blog")
@user_bp.route("/blog.html")
def blog():
    """ToolVerse Insights, Tutorials & Blog Page."""
    category = request.args.get("category", "all")
    search = request.args.get("search", "").strip()

    all_published_posts = blog_service.get_all_posts(status="Published")
    posts = blog_service.get_all_posts(category=category if category != "all" else None, search=search if search else None, status="Published")
    
    # Calculate category counts dynamically
    cat_names = blog_service.get_categories()
    structured_categories = [{"name": "All", "count": len(all_published_posts)}]
    for cname in cat_names:
        c_count = len([p for p in all_published_posts if (p.get("category") or "").upper() == cname.upper()])
        if c_count > 0 or cname in ["IMAGE EDITING TOOLS", "DEVELOPMENT TOOLS", "TOOLS & META TAGS", "PDF TOOLS", "WEB ARCHITECTURE"]:
            structured_categories.append({"name": cname, "count": c_count})
    
    # Identify featured post
    featured_post = None
    for p in posts:
        if p.get("featured"):
            featured_post = p
            break
    if not featured_post and posts:
        featured_post = posts[0]

    return render_template(
        "public/blog.html",
        posts=posts,
        featured_post=featured_post,
        blog_categories=structured_categories,
        current_category=category,
        current_search=search
    )


@user_bp.route("/blog/<string:slug>")
@user_bp.route("/blog/<string:slug>.html")
def blog_detail(slug):
    """Single Blog Post Article Reader."""
    clean_slug = slug.replace(".html", "")
    post = blog_service.get_post_by_slug(clean_slug)
    if not post:
        return redirect("/blog")
    # Only published posts are accessible to the public unless an admin is previewing
    if post.get("status", "").lower() != "published":
        user_id = session.get("user_id")
        is_admin = session.get("is_admin") or (auth_service.get_user_by_id(user_id) if user_id else None)
        if not is_admin:
            return redirect("/blog")
    return render_template("public/blog-detail.html", post=post)



@user_bp.route("/privacy")
@user_bp.route("/privacy.html")
def privacy():
    """Privacy Policy Page."""
    return render_template("public/privacy.html")


@user_bp.route("/terms")
@user_bp.route("/terms.html")
def terms():
    """Terms of Service Page."""
    return render_template("public/terms.html")


@user_bp.route("/security")
@user_bp.route("/security.html")
def security():
    """Security Shield Page."""
    return render_template("public/security.html")


@user_bp.route("/api-docs")
@user_bp.route("/api-docs.html")
@user_bp.route("/docs")
def api_docs():
    """API Docs / Prompts Manifest Page."""
    return render_template("public/prompts-manifest.html")


@user_bp.route("/login", methods=["GET", "POST"])
@user_bp.route("/login.html", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        if session.get("user_role") == "admin":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("user.user_dashboard"))
    
    error = None
    email = ""
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        res = auth_service.authenticate_user(email, password)
        if res["success"]:
            user = res["user"]
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_role"] = user.get("role", "user")
            session["user_plan"] = user.get("plan", "Free")
            session.permanent = remember

            # If admin logs in, take them straight to Admin Studio; otherwise User Dashboard
            if user.get("role") == "admin":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("user.user_dashboard"))
        else:
            error = res.get("error", "Invalid credentials")

    return render_template("public/login.html", error=error, email=email)


@user_bp.route("/register", methods=["GET", "POST"])
@user_bp.route("/register.html", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("user.user_dashboard"))

    error = None
    name = ""
    email = ""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        res = auth_service.register_user(name, email, password, role="user", plan="Free", daily_limit=5)
        if res["success"]:
            user = res["user"]
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_role"] = "user"
            session["user_plan"] = "Free"
            return redirect(url_for("user.user_dashboard"))
        else:
            error = res.get("error", "Registration failed")

    return render_template("public/register.html", error=error, name=name, email=email)


@user_bp.route("/forgot-password")
@user_bp.route("/forgot-password.html")
def forgot_password():
    return render_template("public/forgot-password.html")


@user_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("user.home"))


@user_bp.route("/user-dashboard")
@user_bp.route("/user-dashboard.html")
@user_bp.route("/dashboard")
@user_bp.route("/dashboard.html")
def user_dashboard():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("user.login"))

    user = auth_service.get_user_by_id(user_id)
    if not user:
        session.clear()
        return redirect(url_for("user.login"))

    user_stats = database_service.get_user_stats(user_id)
    recent_runs = database_service.get_user_recent_runs(user_id, limit=8)
    favorites = database_service.get_user_favorites(user_id)
    all_tools = database_service.get_all_tools(only_active=True)

    return render_template(
        "public/dashboard.html",
        user=user,
        stats=user_stats,
        recent_runs=recent_runs,
        favorites=favorites,
        tools=all_tools
    )


def extract_tool_components(index_path: Path, tool_slug: str):
    """
    Intelligently extracts the interactive workspace, custom styles,
    SEO section, and scripts from any tool's raw index.html, rewriting asset URLs.
    """
    try:
        from bs4 import BeautifulSoup
        html = index_path.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "html.parser")

        # 1. Process and rewrite stylesheet links & style tags
        head_elements = []
        for link in soup.find_all("link", rel="stylesheet"):
            href = link.get("href", "")
            if href and not href.startswith(("http://", "https://", "//", "/static/")):
                link["href"] = f"/tool/{tool_slug}/{href.lstrip('./')}"
            head_elements.append(str(link))

        for style in soup.find_all("style"):
            head_elements.append(str(style))

        # 2. Extract Full Main Content / Interactive Tool Workspace
        main_elem = soup.find("main") or soup.find("body")
        if main_elem:
            container = BeautifulSoup(str(main_elem), "html.parser")
            target = container.find("main") or container.find("body")
            
            # Remove redundant outer headers, footers & breadcrumbs only
            for junk in target.find_all(["header", "footer"]):
                junk.decompose()
            for junk in target.find_all(class_=lambda c: c and any(k in c for k in ["app-header", "app-footer", "breadcrumb", "site-header", "site-footer"])):
                junk.decompose()

            # Rewrite relative asset paths
            for el in target.find_all(["img", "audio", "video", "source"]):
                src = el.get("src", "")
                if src and not src.startswith(("http://", "https://", "//", "/static/", "data:")):
                    el["src"] = f"/tool/{tool_slug}/{src.lstrip('./')}"

            # Remove scripts inside the container (they will be injected in scripts slot)
            for s in target.find_all("script"):
                s.decompose()

            workspace_html = "".join(str(c) for c in target.children if str(c).strip())
        else:
            workspace_html = ""

        # 3. Extract Scripts & rewrite relative paths
        script_elements = []
        for script in soup.find_all("script"):
            src = script.get("src", "")
            if src and not src.startswith(("http://", "https://", "//", "/static/")):
                script["src"] = f"/tool/{tool_slug}/{src.lstrip('./')}"
            script_elements.append(str(script))

        return {
            "head": "\n".join(head_elements),
            "workspace": workspace_html,
            "seo": "",
            "scripts": "\n".join(script_elements)
        }
    except Exception as e:
        print(f"Error extracting tool components for {tool_slug}: {e}")
        return None


# --- INDIVIDUAL TOOL ROUTE ---

@user_bp.route("/tool/<string:tool_id_or_slug>/")
@user_bp.route("/tool/<string:tool_id_or_slug>")
def view_tool(tool_id_or_slug):
    """View and run an individual tool wrapped in the Master Theme Layout."""
    tool = database_service.get_tool_by_id_or_slug(tool_id_or_slug)
    if not tool:
        abort(404, "Tool not found.")

    tool_folder = Path(tool.get("folder_path") or (TOOLS_DIR / tool["id"]))
    workspace_file = tool_folder / "workspace.html"
    frontend_dir = tool_folder / "frontend"
    custom_index = frontend_dir / "index.html"

    categories = categories_service.get_all()
    all_tools = database_service.get_all_tools(only_active=True)
    other_tools = [t for t in all_tools if t["id"] != tool["id"] and t.get("category") == tool.get("category")][:4]
    if len(other_tools) < 4:
        fallback_tools = [t for t in all_tools if t["id"] != tool["id"] and t not in other_tools]
        other_tools.extend(fallback_tools[:(4 - len(other_tools))])

    # Fetch tool-specific editorial SEO content (loaded strictly on-demand for this tool only)
    tool_seo = database_service.get_tool_seo_content(tool["id"])

    # Check if tool is favorited by current logged-in user
    user_id = session.get("user_id")
    is_favorite = False
    if user_id:
        try:
            with database_service.get_connection() as conn:
                cur = conn.cursor()
                cur.execute("SELECT id FROM user_favorites WHERE user_id = ? AND tool_id = ?", (user_id, tool["id"]))
                if cur.fetchone():
                    is_favorite = True
        except Exception:
            pass

    # 1. Modular Workspace file (Priority 1)
    if workspace_file.exists():
        content = workspace_file.read_text(encoding="utf-8")
        return render_template_string(
            content,
            current_tool=tool,
            tool_seo=tool_seo,
                is_favorite=is_favorite,
            categories=categories,
            all_tools=all_tools,
            tools=all_tools,
            other_tools=other_tools
        )

    # 2. Automatically Adapt Standalone Frontends into Master Theme Layout
    if custom_index.exists():
        extracted = extract_tool_components(custom_index, tool["slug"])
        if extracted and extracted.get("workspace"):
            return render_template(
                "public/tool_master_layout.html",
                current_tool=tool,
                tool_seo=tool_seo,
                is_favorite=is_favorite,
                categories=categories,
                all_tools=all_tools,
                other_tools=other_tools,
                dynamic_head=extracted.get("head", ""),
                dynamic_workspace=extracted.get("workspace", ""),
                dynamic_seo=extracted.get("seo", ""),
                dynamic_scripts=extracted.get("scripts", "")
            )
        # Fallback to direct raw HTML if parsing fails
        if not request.path.endswith("/"):
            return redirect(request.path + "/", code=302)
        return send_from_directory(frontend_dir, "index.html")

    # 3. Dynamic Studio / Default Master Layout Fallback
    inputs = tool_registry.get_tool_inputs(tool["id"])
    return render_template(
        "public/tool_master_layout.html",
        current_tool=tool,
        tool_seo=tool_seo,
                is_favorite=is_favorite,
        inputs=inputs,
        categories=categories,
        all_tools=all_tools,
        other_tools=other_tools
    )


@user_bp.route("/tool/<string:tool_id_or_slug>/<path:filename>")
def tool_custom_static(tool_id_or_slug, filename):
    """Serve custom static assets (style.css, app.js, images) for custom tool frontends."""
    tool = database_service.get_tool_by_id_or_slug(tool_id_or_slug)
    if not tool:
        abort(404)

    tool_folder = Path(tool.get("folder_path") or (TOOLS_DIR / tool["id"]))
    frontend_dir = tool_folder / "frontend"
    if (frontend_dir / filename).exists():
        return send_from_directory(frontend_dir, filename)
    abort(404)


@user_bp.route("/s/<string:code>")
def handle_short_url_redirect(code):
    """Handle redirection for shortened URLs."""
    return tool_dispatcher.dispatch("url_shortener", request, subpath=f"/s/{code}")


# --- UNIVERSAL TOOL API DISPATCHER ---

@user_bp.route("/tool/<string:tool_id_or_slug>/api/<path:action>", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"])
@user_bp.route("/api/<path:action>", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"])
def handle_tool_api_dispatch(tool_id_or_slug=None, action=None):
    """Universal Execution Dispatcher for all tools (Flask and FastAPI)."""
    action_path = f"/api/{action}" if action else request.path

    # 1. Determine tool ID/Slug from URL param
    target_tool = tool_id_or_slug

    # 2. Check HTTP request headers
    if not target_tool:
        target_tool = request.headers.get("X-Tool-Id") or request.headers.get("X-Tool-Slug")

    # 3. Check query parameters
    if not target_tool:
        target_tool = request.args.get("tool_id") or request.args.get("tool_slug") or request.args.get("tool")

    # 3. Check Form Data
    if not target_tool and request.form:
        target_tool = request.form.get("tool_id") or request.form.get("tool_slug") or request.form.get("tool")

    # 4. Check JSON payload
    if not target_tool and request.is_json:
        json_body = request.get_json(silent=True) or {}
        if isinstance(json_body, dict):
            target_tool = json_body.get("tool_id") or json_body.get("tool_slug") or json_body.get("tool")

    # 5. Extract from Referer header (e.g. http://localhost:5000/tool/website-seo-score-checker/)
    if not target_tool:
        referer = request.headers.get("Referer", "")
        if "/tool/" in referer:
            parts = referer.split("/tool/")[1].split("/")
            if parts and parts[0]:
                target_tool = parts[0]

    if target_tool:
        target_tool = str(target_tool).split("?")[0].split("#")[0].rstrip("/").strip()

    # 6. Fallback matching if unknown
    if not target_tool:
        # Check action signature and payload before defaulting to json_viewer
        if action == "calculate":
            json_body = (request.get_json(silent=True) or {}) if request.is_json else {}
            if "dob" in json_body or "targetDate" in json_body or "dob" in request.args or "dob" in request.form:
                target_tool = "age_calculator"
            elif "startTime" in json_body or "endTime" in json_body or "startTime" in request.args or "startTime" in request.form:
                target_tool = "hours_calculator"
            else:
                target_tool = "age_calculator"
        elif action == "generate":
            json_body = (request.get_json(silent=True) or {}) if request.is_json else {}
            if "card_type" in json_body or "cardType" in json_body or "credit" in request.args:
                target_tool = "credit_card_generator"
            else:
                target_tool = "fake_name_generator"
        elif action == "shorten":
            target_tool = "url_shortener"
        elif action == "ping":
            target_tool = "online_ping_website_tool"
        elif action in ("speed-test", "history"):
            target_tool = "page_speed_test"
        else:
            target_tool = "json_viewer"

    # Record user usage if logged in
    user_id = session.get("user_id")
    if user_id:
        try:
            database_service.record_user_tool_run(user_id, target_tool)
        except Exception:
            pass

    return tool_dispatcher.dispatch(target_tool, request, subpath=action_path)


# --- USER PROFILE & FAVORITES APIS ---

@user_bp.route("/api/user/profile", methods=["POST"])
def update_user_profile():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"success": False, "error": "Not authenticated"}), 401

    data = request.get_json(silent=True) or request.form.to_dict() or {}
    new_name = (data.get("name") or "").strip()
    if not new_name or len(new_name) < 2:
        return jsonify({"success": False, "error": "Name must be at least 2 characters"}), 400

    with database_service.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET name = ? WHERE id = ?", (new_name, user_id))
        conn.commit()

    session["user_name"] = new_name
    return jsonify({"success": True, "name": new_name})


@user_bp.route("/api/user/password", methods=["POST"])
def update_user_password():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"success": False, "error": "Not authenticated"}), 401

    from werkzeug.security import generate_password_hash, check_password_hash
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    current_pass = data.get("current_password", "")
    new_pass = data.get("new_password", "")

    if not new_pass or len(new_pass) < 6:
        return jsonify({"success": False, "error": "New password must be at least 6 characters"}), 400

    with database_service.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if not row or not check_password_hash(row["password_hash"], current_pass):
            return jsonify({"success": False, "error": "Current password is incorrect"}), 400

        cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(new_pass), user_id))
        conn.commit()

    return jsonify({"success": True, "message": "Password updated successfully"})


@user_bp.route("/api/user/favorite/toggle", methods=["POST"])
def toggle_user_favorite_api():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"success": False, "error": "Not authenticated"}), 401

    data = request.get_json(silent=True) or request.form.to_dict() or {}
    tool_id = (data.get("tool_id") or data.get("tool_slug") or "").strip()
    if not tool_id:
        return jsonify({"success": False, "error": "Tool ID required"}), 400

    with database_service.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM user_favorites WHERE user_id = ? AND tool_id = ?", (user_id, tool_id))
        existing = cursor.fetchone()
        if existing:
            cursor.execute("DELETE FROM user_favorites WHERE id = ?", (existing["id"],))
            conn.commit()
            return jsonify({"success": True, "is_favorite": False})
        else:
            cursor.execute("INSERT INTO user_favorites (user_id, tool_id) VALUES (?, ?)", (user_id, tool_id))
            conn.commit()
            return jsonify({"success": True, "is_favorite": True})


@user_bp.route("/api/ping")
def api_ping():
    return jsonify({"status": "ok", "timestamp": request.args.get("t")})


@user_bp.route("/api/ip-info")
def api_ip_info():
    client_ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    return jsonify({
        "ip": client_ip if client_ip and client_ip != "127.0.0.1" else "182.185.142.68",
        "isp": "PTCL Broadband Network",
        "city": "Islamabad",
        "country": "Pakistan",
        "location": "Islamabad, Pakistan"
    })


@user_bp.route("/webhook/stripe", methods=["POST"])
def stripe_webhook():
    """Stripe automated payment webhook. Activates subscription after verified payment."""
    from backend.services.payment_service import payment_service
    from flask import Response
    payload   = request.get_data()
    sig_header = request.headers.get("Stripe-Signature", "")
    client_ip  = request.remote_addr or "unknown"
    status_code, result = payment_service.process_webhook_event(payload, sig_header, client_ip=client_ip)
    return jsonify(result), status_code

@user_bp.route("/sitemap.xml")
def public_sitemap_xml():
    """W3C XML Sitemap for search engine crawlers and public SEO indexation."""
    from flask import Response
    from backend.services.sitemap_service import sitemap_service
    base_url = request.host_url.rstrip("/")
    xml_content = sitemap_service.generate_xml(base_url=base_url)
    return Response(xml_content, mimetype="application/xml")


@user_bp.route("/robots.txt")
def public_robots_txt():
    """Standard robots.txt directives for search engine crawlers."""
    from flask import Response
    from backend.services.seo_service import SeoService
    seo_service = SeoService(database_service)
    global_seo = seo_service.get_global_seo_settings()
    rules = global_seo.get("robots_custom_rules", "User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/")
    sitemap_line = f"Sitemap: {request.host_url.rstrip('/')}/sitemap.xml"
    if "Sitemap:" not in rules:
        rules = f"{rules.strip()}\n\n{sitemap_line}\n"
    return Response(rules, mimetype="text/plain")

