-- Supabase Schema for Website Page Snooper

-- 1. Snoop History Table
CREATE TABLE IF NOT EXISTS snoop_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    url TEXT NOT NULL,
    title TEXT,
    status_code INTEGER,
    html_content TEXT,
    meta_tags JSONB,
    headers JSONB,
    assets_count JSONB,
    snooped_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for faster URL searches
CREATE INDEX IF NOT EXISTS idx_snoop_history_url ON snoop_history(url);
CREATE INDEX IF NOT EXISTS idx_snoop_history_created_at ON snoop_history(snooped_at DESC);

-- 2. Saved Snapshots / Bookmarks Table
CREATE TABLE IF NOT EXISTS saved_snapshots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    html_snapshot TEXT NOT NULL,
    meta_tags JSONB,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS (Row Level Security) if needed, or allow public read/insert for standalone tool
ALTER TABLE snoop_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE saved_snapshots ENABLE ROW LEVEL SECURITY;

-- Allow public access policy for demo/local use
CREATE POLICY "Allow public read on snoop_history" ON snoop_history FOR SELECT USING (true);
CREATE POLICY "Allow public insert on snoop_history" ON snoop_history FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow public read on saved_snapshots" ON saved_snapshots FOR SELECT USING (true);
CREATE POLICY "Allow public insert on saved_snapshots" ON saved_snapshots FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow public delete on saved_snapshots" ON saved_snapshots FOR DELETE USING (true);
