import re
from typing import Dict, Any, Optional, List
from .database_service import DatabaseService


class SeoService:
    """
    Centralized SEO Service Engine.
    Handles global site-wide SEO, tool-by-tool SEO optimization,
    AI-driven metadata generation, and robots directives.
    """
    def __init__(self, db_service: DatabaseService):
        self.db = db_service

    def get_global_seo_settings(self) -> Dict[str, str]:
        """Fetch all global website SEO platform settings."""
        all_settings = self.db.get_all_settings()
        return {
            "meta_title": all_settings.get("meta_title", "ToolVerse — 68+ Free Online Developer, Media & Web Utilities"),
            "meta_description": all_settings.get("meta_description", "Fast, private, client-side developer tools, PDF tools, image compressors, code beautifiers, and calculators with zero lag."),
            "meta_keywords": all_settings.get("meta_keywords", "developer tools, online utilities, pdf converter, image optimizer, json validator, speed test"),
            "robots_indexing": all_settings.get("robots_indexing", "index, follow"),
            "site_title_format": all_settings.get("site_title_format", "{title} — ToolVerse"),
            "canonical_domain": all_settings.get("canonical_domain", "https://museai-tools.com"),
            "og_image_url": all_settings.get("og_image_url", "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?auto=format&fit=crop&w=1200&q=80"),
            "twitter_handle": all_settings.get("twitter_handle", "@toolverse"),
            "google_site_verification": all_settings.get("google_site_verification", "googled7e2918bb1b88e17"),
            "bing_site_verification": all_settings.get("bing_site_verification", "8F3929482810CDE912B"),
            "google_analytics_id": all_settings.get("google_analytics_id", "G-TOOLVERSE01"),
            "robots_custom_rules": all_settings.get("robots_custom_rules", "User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/")
        }

    def update_global_seo_settings(self, data: Dict[str, Any]) -> bool:
        """Update global website SEO configuration."""
        clean_data = {}
        allowed_keys = [
            "meta_title", "meta_description", "meta_keywords", "robots_indexing",
            "site_title_format", "canonical_domain", "og_image_url", "twitter_handle",
            "google_site_verification", "bing_site_verification", "google_analytics_id",
            "robots_custom_rules"
        ]
        for k in allowed_keys:
            if k in data:
                clean_data[k] = str(data[k]).strip()

        return self.db.update_settings(clean_data)

    def generate_ai_tool_seo(self, tool: Dict[str, Any]) -> Dict[str, str]:
        """
        AI-powered SEO meta tag generator for an individual tool.
        Generates click-worthy, Google-optimized Title (<60 chars), Meta Description (145-160 chars),
        and targeted Keywords based on the tool's purpose and category.
        """
        name = tool.get("name", "Online Tool").strip()
        category = tool.get("category", "General").strip()
        slug = tool.get("slug", name.lower().replace(" ", "-")).strip()
        desc = (tool.get("description") or "").strip()

        # Clean title under 60 chars
        primary_title = f"{name} — Free Online {category} Tool | ToolVerse"
        if len(primary_title) > 60:
            primary_title = f"{name} — Free Online Tool | ToolVerse"
        if len(primary_title) > 60:
            primary_title = f"{name} Online | ToolVerse"

        # Punchy, click-optimized meta description (145 - 160 characters target)
        if desc and len(desc) > 30 and len(desc) <= 160:
            meta_desc = desc
            if not meta_desc.endswith("."):
                meta_desc += "."
            if len(meta_desc) < 130:
                meta_desc += f" Fast, 100% private, and free {category} utility with instant output."
        else:
            meta_desc = f"Use {name} online for free. Fast, client-side, and secure {category} utility with instant execution, zero cloud uploads, and 100% data privacy."

        # Keep strictly around ~158 chars max
        if len(meta_desc) > 160:
            meta_desc = meta_desc[:157].rsplit(" ", 1)[0] + "..."

        # High-intent keywords
        kw_set = [
            name.lower(),
            f"free {name.lower()}",
            f"{name.lower()} online",
            f"{category.lower()} tools",
            f"online {category.lower()}",
            "browser tools",
            "developer utilities",
            "client side tools",
            "toolverse"
        ]
        meta_keywords = ", ".join(dict.fromkeys(kw_set))

        # Default canonical URL
        canonical_url = f"/tool/{slug}"

        return {
            "seo_title": primary_title,
            "meta_description": meta_desc,
            "meta_keywords": meta_keywords,
            "canonical_url": canonical_url,
            "robots_meta": "index, follow",
            "schema_type": "SoftwareApplication"
        }

    def generate_ai_page_seo(self, page: Dict[str, Any]) -> Dict[str, str]:
        """
        AI-powered SEO meta tag generator for standard website & CMS pages.
        Generates click-worthy, Google-optimized Title (<60 chars), Meta Description (145-160 chars),
        and targeted Keywords.
        """
        name = page.get("name", "Page").strip()
        slug = page.get("slug", "/").strip()
        desc = (page.get("meta_description") or page.get("hero_subheading") or "").strip()
        page_id = str(page.get("id", "")).lower()

        # Format title based on page type
        if page_id in ["home", "/"]:
            primary_title = "ToolVerse — Free On-Device Online Tools & Utilities"
            schema_type = "WebSite"
        elif page_id == "all-tools":
            primary_title = "All Online Tools & Utilities Directory | ToolVerse"
            schema_type = "CollectionPage"
        elif page_id == "pricing":
            primary_title = "Pricing & Transparent Plans | ToolVerse"
            schema_type = "OfferCatalog"
        elif page_id == "about":
            primary_title = "About Us — Mission & Privacy Architecture | ToolVerse"
            schema_type = "AboutPage"
        elif page_id == "contact":
            primary_title = "Contact Support & Community Hub | ToolVerse"
            schema_type = "ContactPage"
        elif page_id == "blog":
            primary_title = "Blog, Tutorials & Developer Insights | ToolVerse"
            schema_type = "Blog"
        elif page_id == "privacy":
            primary_title = "Privacy Policy & Zero-Logging Guarantee | ToolVerse"
            schema_type = "WebPage"
        elif page_id == "terms":
            primary_title = "Terms of Service & Usage Guidelines | ToolVerse"
            schema_type = "WebPage"
        elif page_id == "security":
            primary_title = "Security Architecture & Sandboxing | ToolVerse"
            schema_type = "WebPage"
        else:
            primary_title = f"{name} — ToolVerse"

        if len(primary_title) > 60:
            primary_title = primary_title[:57].rsplit(" ", 1)[0] + "..."

        # Generate targeted meta description (140-160 chars)
        if desc and len(desc) >= 50 and len(desc) <= 160:
            meta_desc = desc
            if not meta_desc.endswith("."):
                meta_desc += "."
        else:
            if page_id == "home":
                meta_desc = "Discover 64+ fast, on-device browser utilities with zero server uploads, 100% privacy, and instant sub-millisecond execution for creators and developers."
            elif page_id == "all-tools":
                meta_desc = "Explore our complete catalog of free developer tools, converters, encoders, compressors, and calculators running directly in your browser."
            elif page_id == "pricing":
                meta_desc = "Explore simple, transparent pricing for ToolVerse developer API subscriptions, batch processing tiers, and priority cloud execution workers."
            elif page_id == "about":
                meta_desc = "Learn how ToolVerse engineers fast, privacy-first WebAssembly utilities with client-side sandboxing, zero cloud logging, and instant execution."
            elif page_id == "contact":
                meta_desc = "Get in touch with the ToolVerse engineering team for questions, high-concurrency API integrations, custom utilities, and developer support."
            elif page_id == "blog":
                meta_desc = "Read deep-dive technical articles, WebAssembly benchmarks, developer guides, and privacy-first engineering insights from the ToolVerse team."
            else:
                meta_desc = f"Learn more about {name} on ToolVerse. High-performance, on-device online tools and developer utilities with 100% client privacy."

        if len(meta_desc) > 160:
            meta_desc = meta_desc[:157].rsplit(" ", 1)[0] + "..."

        keywords = f"{name.lower()}, online tools, browser utilities, developer tools, web tools, toolverse"

        return {
            "title": primary_title,
            "seo_title": primary_title,
            "meta_description": meta_desc,
            "keywords": keywords,
            "meta_keywords": keywords,
            "canonical_url": slug if slug.startswith("/") else f"/{slug}",
            "robots_meta": "index, follow",
            "schema_type": schema_type
        }

    def get_robots_txt_content(self, domain: str) -> str:
        """Generate custom or default robots.txt content."""
        settings = self.get_global_seo_settings()
        custom_rules = settings.get("robots_custom_rules", "").strip()
        sitemap_url = f"{domain.rstrip('/')}/sitemap.xml"

        if custom_rules:
            if "sitemap:" not in custom_rules.lower():
                return f"{custom_rules}\n\nSitemap: {sitemap_url}\n"
            return f"{custom_rules}\n"

        return f"""User-agent: *
Allow: /
Disallow: /admin/
Disallow: /api/

Sitemap: {sitemap_url}
"""


# Instantiate singleton SEO service
from .database_service import DatabaseService
from backend.config.settings import Config

seo_service = SeoService(DatabaseService())
