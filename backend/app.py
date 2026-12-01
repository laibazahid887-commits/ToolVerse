from flask import Flask, request, redirect

from backend.config.settings import Config
from backend.routes.admin_routes import admin_bp
from backend.routes.user_routes import user_bp
from backend.routes.api_routes import api_bp
from backend.services import database_service, categories_service, blog_service



def create_app(config_class=None) -> Flask:
    """Application factory for the modular ToolVerse platform."""
    if config_class is None:
        config_class = Config

    app = Flask(
        __name__,
        template_folder=config_class.TEMPLATE_FOLDER,
        static_folder=config_class.STATIC_FOLDER
    )
    app.config.from_object(config_class)

    # Register Blueprints
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(user_bp)

    @app.before_request
    def validate_csrf_and_origin():
        """OWASP CSRF & Cross-Site State-Changing Request Defense."""
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return None

        # Exempt external webhooks that receive verified third-party server callbacks
        if request.path == "/webhook/stripe" or request.path.startswith("/webhook/"):
            return None

        # Block cross-site browser requests (CSRF protection)
        sec_fetch_site = request.headers.get("Sec-Fetch-Site")
        if sec_fetch_site == "cross-site":
            return {"error": "Cross-site request blocked by CSRF policy."}, 403

        return None

    @app.before_request
    def handle_url_redirects():
        """Public URL Redirect Interceptor."""
        if request.method not in ("GET", "HEAD"):
            return None
        path = request.path
        if (
            path.startswith("/admin") or
            path.startswith("/api") or
            path.startswith("/static") or
            path == "/robots.txt" or
            path == "/sitemap.xml"
        ):
            return None

        try:
            from backend.services.redirect_service import redirect_service
            resolved = redirect_service.match_and_resolve(path)
            if resolved:
                target, code, _ = resolved
                if target and target != path:
                    return redirect(target, code=code)
        except Exception:
            pass
        return None

    @app.context_processor
    def inject_global_context():
        tools = database_service.get_all_tools()
        active_tools_count = len([t for t in tools if t.get("is_active")])
        try:
            cats = categories_service.get_all()
            total_cats = len(cats)
        except Exception:
            total_cats = 5

        try:
            blog_stats = blog_service.get_blog_metrics()
            total_blog_posts = blog_stats.get("total_posts", 3)
        except Exception:
            total_blog_posts = 3

        try:
            sub_metrics = database_service.get_subscription_metrics()
            pending_orders_count = sub_metrics.get("pending", 0)
        except Exception:
            pending_orders_count = 0

        try:
            contact_metrics = database_service.get_contact_messages_metrics()
            new_messages_count = contact_metrics.get("new", 0)
            total_messages_count = contact_metrics.get("total", 0)
        except Exception:
            new_messages_count = 0
            total_messages_count = 0

        # Load dynamic platform settings
        try:
            all_settings = database_service.get_all_settings()
            site_name = all_settings.get("site_name") or app.config.get("APP_NAME", "ToolVerse Platform")
            site_tagline = all_settings.get("site_tagline", "")
        except Exception:
            site_name = app.config.get("APP_NAME", "ToolVerse Platform")
            site_tagline = ""

        # Load active code injections for public and admin templates
        try:
            from backend.services.code_injector_service import code_injector_service
            injections = code_injector_service.get_active_injections_for_render()
        except Exception:
            injections = {
                "head_code": "",
                "body_start_code": "",
                "body_end_code": "",
                "custom_css_code": ""
            }

        return {
            "app_name": site_name,
            "site_name": site_name,
            "site_tagline": site_tagline,
            "app_version": app.config.get("APP_VERSION", "3.0.0"),
            "total_tools": len(tools),
            "active_tools_count": active_tools_count,
            "total_categories": total_cats,
            "total_pages": 9,
            "total_blog_posts": total_blog_posts,
            "pending_orders_count": pending_orders_count,
            "new_messages_count": new_messages_count,
            "total_messages_count": total_messages_count,
            **injections
        }

    return app
