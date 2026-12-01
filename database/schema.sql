-- ToolVerse SQLite Database Schema

CREATE TABLE IF NOT EXISTS tools (
    id TEXT PRIMARY KEY,
    slug TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    category TEXT NOT NULL,
    icon TEXT DEFAULT 'build',
    version TEXT DEFAULT '1.0.0',
    is_active INTEGER DEFAULT 1,
    is_visible INTEGER DEFAULT 1,
    runtime TEXT DEFAULT 'Python Native',
    avg_speed_ms REAL DEFAULT 0.0,
    execution_count INTEGER DEFAULT 0,
    folder_path TEXT,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tool_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tool_id TEXT NOT NULL,
    execution_time_ms REAL,
    status TEXT NOT NULL,
    error_message TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(tool_id) REFERENCES tools(id)
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    slug TEXT NOT NULL,
    icon TEXT DEFAULT 'folder',
    description TEXT DEFAULT '',
    status TEXT DEFAULT 'Active',
    show_in_nav INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);



CREATE TABLE IF NOT EXISTS page_settings (
    id TEXT PRIMARY KEY,
    slug TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    title TEXT NOT NULL,
    meta_description TEXT,
    keywords TEXT,
    hero_heading TEXT,
    hero_subheading TEXT,
    cta_text TEXT,
    cta_link TEXT,
    status TEXT DEFAULT 'Published',
    show_search INTEGER DEFAULT 1,
    show_categories INTEGER DEFAULT 1,
    show_tools INTEGER DEFAULT 1,
    show_faq INTEGER DEFAULT 1,
    icon TEXT DEFAULT 'article',
    template_file TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT DEFAULT 'user',
    avatar_url TEXT DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
