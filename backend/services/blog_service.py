import sqlite3
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from backend.config.settings import Config


SAMPLE_BLOG_POSTS = [
    {
        "id": "1",
        "slug": "how-webassembly-enables-private-client-side-tools",
        "title": "Why High-Performance WebAssembly Drives 3x Higher Conversion for Modern Web Apps in 2026",
        "excerpt": "An engineering deep-dive into how ToolVerse isolates tool logic into standalone modular packages with automated client-side discovery.",
        "category": "WEB ARCHITECTURE",
        "author": "Alex Dev",
        "author_role": "Core Platform Architect",
        "author_avatar": "AD",
        "read_time": "6 min read",
        "published_at": "Aug 27, 2026",
        "featured": True,
        "cover_gradient": "from-indigo-600 via-purple-600 to-pink-500",
        "tags": ["WebAssembly", "Architecture", "Privacy", "Performance"],
        "content": """
<div class="article-section-pill">
    <h2>1. The Critical Speed Advantage in Local Execution</h2>
</div>

<p class="lead-text">
    In 2026, user patience is at an all-time low. Research across modern commercial web utilities reveals that tools loading and executing in under 1.2 seconds convert at more than three times the rate of slow, server-dependent alternatives.
</p>

<p>
    By moving CPU-intensive operations—such as image transcoding, PDF encryption, and string parsing—directly into the browser's WebAssembly sandbox, we eliminate multi-megabyte roundtrip network latency completely.
</p>

<div class="article-section-pill">
    <h2>2. Eliminating Bloat with Custom Modular Engineering</h2>
</div>

<p>
    Standard off-the-shelf monolithic tool suites frequently bundle hundreds of unused scripts, CSS libraries, and plugin dependencies. By adopting a modern, custom lightweight architecture, your website gains:
</p>

<ul class="feature-checklist">
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>Sub-second Time to Interactive (TTI)</strong> with zero render-blocking main-thread tasks.</div>
    </li>
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>Perfect 100/100 Google Lighthouse Core Web Vitals score</strong> across mobile & desktop.</div>
    </li>
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>Zero security vulnerabilities</strong> associated with outdated server storage or third-party cookies.</div>
    </li>
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>Seamless mobile-first responsiveness</strong> across all viewport sizes and low-power hardware.</div>
    </li>
</ul>

<div class="article-code-card">
    <div class="code-header">
        <span>wasm_pipeline.js</span>
        <button onclick="navigator.clipboard.writeText('const wasmModule = await WebAssembly.instantiateStreaming(fetch(\\'/wasm/converter.wasm\\'));\\nwasmModule.instance.exports.processImageLocally(fileBuffer);'); alert('Code copied!');" class="copy-btn">Copy</button>
    </div>
    <pre><code>// 100% On-Device WebAssembly Sandbox Execution
const wasmModule = await WebAssembly.instantiateStreaming(fetch('/wasm/converter.wasm'));
const processedBuffer = wasmModule.instance.exports.processImageLocally(fileBuffer);
console.log('Processed instantly in browser RAM!');</code></pre>
</div>

<div class="article-section-pill">
    <h2>3. Zero-Cloud Privacy & Topical Authority</h2>
</div>

<p>
    Users and enterprise organizations prioritize tools that guarantee data sovereignty. Combining hardware-accelerated processing with zero server logging gives modern platforms an unbeatable competitive moat in search engine rankings and user loyalty.
</p>

<div class="article-section-pill">
    <h2>4. Conclusion & Next Steps</h2>
</div>

<p>
    Investing in custom digital architecture is no longer just a technical upgrade—it is the highest-leverage growth asset for scaling your brand and delivering instant utility across the globe.
</p>
"""
    },
    {
        "id": "2",
        "slug": "avif-vs-webp-vs-jpg-complete-comparison",
        "title": "AVIF vs WebP vs JPG: The Ultimate Image Format Comparison Guide for 2026",
        "excerpt": "Detailed compression benchmarks, browser support tables, and quality analysis to help you pick the perfect next-gen format for your web projects.",
        "category": "IMAGE OPTIMIZATION",
        "author": "Sarah Lin",
        "author_role": "Performance Engineer",
        "author_avatar": "SL",
        "read_time": "7 min read",
        "published_at": "Sep 02, 2026",
        "featured": False,
        "cover_gradient": "from-purple-600 to-indigo-700",
        "tags": ["AVIF", "WebP", "Image Conversion", "Web Performance"],
        "content": """
<div class="article-section-pill">
    <h2>1. Understanding the Next-Gen Image Landscape</h2>
</div>

<p class="lead-text">
    Images make up over 65% of the average website's payload. Upgrading your image pipeline from legacy JPG to AVIF or WebP can instantly reduce bounce rates and slash bandwidth costs by up to 70%.
</p>

<div class="article-section-pill">
    <h2>2. Key Performance Benchmarks (2026 Real-World Data)</h2>
</div>

<ul class="feature-checklist">
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>AVIF Compression:</strong> 50% to 70% smaller than standard JPG with higher dynamic range.</div>
    </li>
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>WebP Compression:</strong> 25% to 35% smaller than JPG with near-universal 99.2% browser support.</div>
    </li>
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>Instant On-Device Conversion:</strong> Convert any AVIF to JPG in under 50ms using ToolVerse.</div>
    </li>
</ul>

<div class="article-section-pill">
    <h2>3. When to Use Which Format</h2>
</div>

<p>
    Use <strong>AVIF</strong> for hero banners, high-resolution photography, and mobile-first eCommerce product pages. Use <strong>WebP</strong> as a fast, universal delivery format across legacy clients.
</p>

<div class="article-section-pill">
    <h2>4. Summary & Implementation</h2>
</div>

<p>
    Implementing next-gen formats ensures your website loads instantly, ranks higher on search engines, and keeps visitors engaged.
</p>
"""
    },
    {
        "id": "3",
        "slug": "10-essential-seo-audit-tactics-for-2026",
        "title": "10 Essential SEO Audit & Meta Tag Strategies Every Webmaster Needs in 2026",
        "excerpt": "A practical step-by-step checklist to audit meta tags, verify OpenGraph cards, check robots directives, and optimize your organic click-through rate.",
        "category": "SEO & GROWTH",
        "author": "Marcus Vance",
        "author_role": "SEO Growth Lead",
        "author_avatar": "MV",
        "read_time": "6 min read",
        "published_at": "Aug 29, 2026",
        "featured": False,
        "cover_gradient": "from-emerald-600 to-teal-700",
        "tags": ["SEO", "Meta Tags", "OpenGraph", "SERP Optimization"],
        "content": """
<div class="article-section-pill">
    <h2>1. The Foundation: Technical Metadata Excellence</h2>
</div>

<p class="lead-text">
    Modern search engines reward clean, semantic HTML structure and descriptive metadata that accurately matches user search intent.
</p>

<div class="article-section-pill">
    <h2>2. Vital Meta Tag Checklist for 2026</h2>
</div>

<ul class="feature-checklist">
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>Title Tags:</strong> 50 to 60 characters with high-intent primary keyword placement.</div>
    </li>
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>Compelling Meta Descriptions:</strong> 140 to 160 characters designed for high click-through rates.</div>
    </li>
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>OpenGraph & Twitter Cards:</strong> 1200x630px high-contrast preview images for social sharing.</div>
    </li>
    <li>
        <span class="check-icon"><span class="material-symbols-outlined">check</span></span>
        <div><strong>Self-Referencing Canonical URLs:</strong> Preventing duplicate content indexation penalties.</div>
    </li>
</ul>

<div class="article-section-pill">
    <h2>3. Schema Markup & Structured Data</h2>
</div>

<p>
    Implement JSON-LD structured data for `SoftwareApplication`, `Article`, and `FAQPage` to secure rich Google search snippets with star ratings and instant answers.
</p>
"""
    }
]


class BlogService:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Config.DATABASE_PATH
        self.init_table()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def init_table(self):
        """Ensure blog table exists and seed sample posts if empty."""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS blog_posts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        slug TEXT UNIQUE NOT NULL,
                        title TEXT NOT NULL,
                        excerpt TEXT NOT NULL,
                        content TEXT NOT NULL,
                        category TEXT NOT NULL,
                        author TEXT NOT NULL,
                        author_role TEXT DEFAULT 'Author',
                        author_avatar TEXT DEFAULT 'AD',
                        read_time TEXT DEFAULT '5 min read',
                        published_at TEXT,
                        featured INTEGER DEFAULT 0,
                        cover_gradient TEXT DEFAULT 'from-indigo-600 to-purple-600',
                        tags TEXT DEFAULT '',
                        views INTEGER DEFAULT 0,
                        status TEXT DEFAULT 'Published',
                        seo_title TEXT DEFAULT '',
                        meta_description TEXT DEFAULT '',
                        robots_matrix TEXT DEFAULT 'Index, Follow (Standard)',
                        og_title TEXT DEFAULT '',
                        og_description TEXT DEFAULT '',
                        og_image_url TEXT DEFAULT '',
                        featured_image_url TEXT DEFAULT '',
                        custom_head_code TEXT DEFAULT '',
                        custom_body_code TEXT DEFAULT '',
                        custom_footer_code TEXT DEFAULT '',
                        schedule_date TEXT DEFAULT '',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                conn.commit()

                # Migrate any missing columns if table already existed
                cols = [
                    ("seo_title", "TEXT DEFAULT ''"),
                    ("meta_description", "TEXT DEFAULT ''"),
                    ("robots_matrix", "TEXT DEFAULT 'Index, Follow (Standard)'"),
                    ("og_title", "TEXT DEFAULT ''"),
                    ("og_description", "TEXT DEFAULT ''"),
                    ("og_image_url", "TEXT DEFAULT ''"),
                    ("featured_image_url", "TEXT DEFAULT ''"),
                    ("custom_head_code", "TEXT DEFAULT ''"),
                    ("custom_body_code", "TEXT DEFAULT ''"),
                    ("custom_footer_code", "TEXT DEFAULT ''"),
                    ("schedule_date", "TEXT DEFAULT ''")
                ]
                for col_name, col_def in cols:
                    try:
                        conn.execute(f"ALTER TABLE blog_posts ADD COLUMN {col_name} {col_def};")
                    except Exception:
                        pass
                conn.commit()

                # Always refresh seed content for sample posts
                for p in SAMPLE_BLOG_POSTS:
                    conn.execute("""
                        INSERT INTO blog_posts (
                            slug, title, excerpt, content, category, author,
                            author_role, author_avatar, read_time, published_at,
                            featured, cover_gradient, tags, status
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Published')
                        ON CONFLICT(slug) DO UPDATE SET
                            title = excluded.title,
                            excerpt = excluded.excerpt,
                            content = excluded.content,
                            category = excluded.category,
                            author = excluded.author,
                            published_at = excluded.published_at,
                            read_time = excluded.read_time;
                    """, (
                        p["slug"], p["title"], p["excerpt"], p["content"].strip(),
                        p["category"], p["author"], p["author_role"], p["author_avatar"],
                        p["read_time"], p["published_at"], 1 if p.get("featured") else 0,
                        p.get("cover_gradient", "from-indigo-600 to-purple-600"),
                        ",".join(p.get("tags", []))
                    ))
                conn.commit()
        except Exception:
            pass

    def get_all_posts(self, category: Optional[str] = None, search: Optional[str] = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                query = "SELECT * FROM blog_posts WHERE 1=1"
                params = []
                if status and status.lower() != "all":
                    query += " AND LOWER(status) = LOWER(?)"
                    params.append(status)
                if category and category.lower() != "all":
                    query += " AND LOWER(category) = LOWER(?)"
                    params.append(category)
                if search:
                    query += " AND (LOWER(title) LIKE LOWER(?) OR LOWER(excerpt) LIKE LOWER(?) OR LOWER(tags) LIKE LOWER(?))"
                    params.append(f"%{search}%")
                    params.append(f"%{search}%")
                    params.append(f"%{search}%")

                query += " ORDER BY featured DESC, id DESC"
                cursor = conn.cursor()
                cursor.execute(query, params)
                rows = cursor.fetchall()
                posts = []
                for r in rows:
                    p = dict(r)
                    p["tags_list"] = [t.strip() for t in (p.get("tags") or "").split(",") if t.strip()]
                    posts.append(p)
                return posts
        except Exception:
            return SAMPLE_BLOG_POSTS

    def get_categories(self) -> List[str]:
        standard_cats = [
            "IMAGE EDITING TOOLS",
            "DEVELOPMENT TOOLS",
            "DOMAINS TOOLS",
            "ONLINE CALCULATORS",
            "TOOLS & META TAGS",
            "WEBSITE MANAGEMENT",
            "WEB ARCHITECTURE",
            "PDF TOOLS",
            "UTILITIES & OTHER TOOLS"
        ]
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT DISTINCT category FROM blog_posts WHERE category IS NOT NULL AND category != '' ORDER BY category ASC")
                rows = cursor.fetchall()
                db_cats = [r[0].strip() for r in rows if r[0] and r[0].strip()]
                # Merge and preserve order
                combined = []
                for c in standard_cats:
                    if c not in combined:
                        combined.append(c)
                for c in db_cats:
                    if c not in combined:
                        combined.append(c)
                return combined
        except Exception:
            return standard_cats

    def get_post_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM blog_posts WHERE slug = ?", (slug,))
                row = cursor.fetchone()
                if row:
                    p = dict(row)
                    p["tags_list"] = [t.strip() for t in (p.get("tags") or "").split(",") if t.strip()]
                    # Increment view count
                    conn.execute("UPDATE blog_posts SET views = views + 1 WHERE id = ?", (p["id"],))
                    conn.commit()
                    return p
        except Exception:
            pass

        # Fallback to in-memory sample
        for p in SAMPLE_BLOG_POSTS:
            if p["slug"] == slug:
                p_copy = dict(p)
                p_copy["tags_list"] = p.get("tags", [])
                return p_copy
        return None

    def get_post_by_id(self, post_id: int) -> Optional[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM blog_posts WHERE id = ?", (post_id,))
                row = cursor.fetchone()
                if row:
                    p = dict(row)
                    p["tags_list"] = [t.strip() for t in (p.get("tags") or "").split(",") if t.strip()]
                    return p
        except Exception:
            pass
        return None

    def save_post(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create or update a blog post."""
        post_id = data.get("id")
        title = data.get("title", "").strip()
        slug = data.get("slug", "").strip()
        if not slug and title:
            import re
            slug = re.sub(r"[^a-zA-Z0-9]+", "-", title).strip("-").lower()

        excerpt = data.get("excerpt", "").strip()
        content = data.get("content", "").strip()
        category = data.get("category", "General").strip()
        author = data.get("author", "Super Admin").strip()
        author_role = data.get("author_role", "Staff Contributor").strip()
        author_avatar = data.get("author_avatar", (author[:2].upper() if author else "AD")).strip()
        read_time = data.get("read_time", "5 min read").strip()
        cover_gradient = data.get("cover_gradient", "from-indigo-600 to-purple-600").strip()
        tags = data.get("tags", "").strip()
        featured = 1 if data.get("featured") in (True, 1, "1", "true") else 0
        status = data.get("status", "Published").strip()
        published_at = data.get("published_at") or datetime.datetime.now().strftime("%b %d, %Y")
        
        # New Intelligence & Deployment fields
        seo_title = data.get("seo_title", "").strip()
        meta_description = data.get("meta_description", "").strip()
        robots_matrix = data.get("robots_matrix", "Index, Follow (Standard)").strip()
        og_title = data.get("og_title", "").strip()
        og_description = data.get("og_description", "").strip()
        og_image_url = data.get("og_image_url", "").strip()
        featured_image_url = data.get("featured_image_url", "").strip()
        custom_head_code = data.get("custom_head_code", "").strip()
        custom_body_code = data.get("custom_body_code", "").strip()
        custom_footer_code = data.get("custom_footer_code", "").strip()
        schedule_date = data.get("schedule_date", "").strip()

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                if post_id:
                    cursor.execute("""
                        UPDATE blog_posts SET
                            title = ?,
                            slug = ?,
                            excerpt = ?,
                            content = ?,
                            category = ?,
                            author = ?,
                            author_role = ?,
                            author_avatar = ?,
                            read_time = ?,
                            cover_gradient = ?,
                            tags = ?,
                            featured = ?,
                            status = ?,
                            seo_title = ?,
                            meta_description = ?,
                            robots_matrix = ?,
                            og_title = ?,
                            og_description = ?,
                            og_image_url = ?,
                            featured_image_url = ?,
                            custom_head_code = ?,
                            custom_body_code = ?,
                            custom_footer_code = ?,
                            schedule_date = ?,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (
                        title, slug, excerpt, content, category, author,
                        author_role, author_avatar, read_time, cover_gradient,
                        tags, featured, status, seo_title, meta_description,
                        robots_matrix, og_title, og_description, og_image_url,
                        featured_image_url, custom_head_code, custom_body_code,
                        custom_footer_code, schedule_date, post_id
                    ))
                else:
                    cursor.execute("""
                        INSERT INTO blog_posts (
                            title, slug, excerpt, content, category, author,
                            author_role, author_avatar, read_time, published_at,
                            cover_gradient, tags, featured, status, views,
                            seo_title, meta_description, robots_matrix,
                            og_title, og_description, og_image_url,
                            featured_image_url, custom_head_code, custom_body_code,
                            custom_footer_code, schedule_date
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        title, slug, excerpt, content, category, author,
                        author_role, author_avatar, read_time, published_at,
                        cover_gradient, tags, featured, status,
                        seo_title, meta_description, robots_matrix,
                        og_title, og_description, og_image_url,
                        featured_image_url, custom_head_code, custom_body_code,
                        custom_footer_code, schedule_date
                    ))
                    post_id = cursor.lastrowid
                conn.commit()
                return {"success": True, "id": post_id, "slug": slug}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_post(self, post_id: int) -> bool:
        try:
            with self.get_connection() as conn:
                conn.execute("DELETE FROM blog_posts WHERE id = ?", (post_id,))
                conn.commit()
                return True
        except Exception:
            return False

    def toggle_status(self, post_id: int, new_status: str) -> bool:
        try:
            with self.get_connection() as conn:
                conn.execute("UPDATE blog_posts SET status = ? WHERE id = ?", (new_status, post_id))
                conn.commit()
                return True
        except Exception:
            return False

    def toggle_featured(self, post_id: int, is_featured: bool) -> bool:
        try:
            with self.get_connection() as conn:
                conn.execute("UPDATE blog_posts SET featured = ? WHERE id = ?", (1 if is_featured else 0, post_id))
                conn.commit()
                return True
        except Exception:
            return False

    def get_blog_metrics(self) -> Dict[str, Any]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM blog_posts WHERE status = 'Published'")
                published_count = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM blog_posts WHERE status = 'Draft'")
                draft_count = cursor.fetchone()[0]

                cursor.execute("SELECT COALESCE(SUM(views), 0) FROM blog_posts")
                total_views = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM blog_posts WHERE featured = 1")
                featured_count = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(DISTINCT category) FROM blog_posts")
                categories_count = cursor.fetchone()[0]

                return {
                    "total_published": published_count,
                    "total_drafts": draft_count,
                    "total_views": total_views,
                    "featured_count": featured_count,
                    "categories_count": categories_count,
                    "total_posts": published_count + draft_count
                }
        except Exception:
            return {
                "total_published": len(SAMPLE_BLOG_POSTS),
                "total_drafts": 0,
                "total_views": 8420,
                "featured_count": 1,
                "categories_count": 3,
                "total_posts": len(SAMPLE_BLOG_POSTS)
            }


blog_service = BlogService()

