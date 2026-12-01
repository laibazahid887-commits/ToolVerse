-- ==========================================
-- URL SHORTENER SUPABASE REALTIME DATABASE SCHEMA
-- ==========================================

-- 1. Create `urls` table
CREATE TABLE IF NOT EXISTS public.urls (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    original_url TEXT NOT NULL,
    short_code VARCHAR(50) UNIQUE NOT NULL,
    custom_alias VARCHAR(50) UNIQUE,
    title TEXT DEFAULT 'Shortened Link',
    click_count INT DEFAULT 0,
    expires_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Create `url_clicks` table for detailed analytics
CREATE TABLE IF NOT EXISTS public.url_clicks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    url_id UUID REFERENCES public.urls(id) ON DELETE CASCADE,
    short_code VARCHAR(50) NOT NULL,
    clicked_at TIMESTAMPTZ DEFAULT NOW(),
    user_agent TEXT,
    ip_address VARCHAR(45),
    referer TEXT,
    country VARCHAR(100) DEFAULT 'Unknown'
);

-- 3. Create indexes for high performance lookups
CREATE INDEX IF NOT EXISTS idx_urls_short_code ON public.urls(short_code);
CREATE INDEX IF NOT EXISTS idx_urls_custom_alias ON public.urls(custom_alias);
CREATE INDEX IF NOT EXISTS idx_url_clicks_url_id ON public.url_clicks(url_id);
CREATE INDEX IF NOT EXISTS idx_url_clicks_short_code ON public.url_clicks(short_code);

-- 4. Enable Row Level Security (RLS) & Public access policies
ALTER TABLE public.urls ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.url_clicks ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow public read access to urls" ON public.urls FOR SELECT USING (true);
CREATE POLICY "Allow public insert access to urls" ON public.urls FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow public update access to urls" ON public.urls FOR UPDATE USING (true);

CREATE POLICY "Allow public read access to url_clicks" ON public.url_clicks FOR SELECT USING (true);
CREATE POLICY "Allow public insert access to url_clicks" ON public.url_clicks FOR INSERT WITH CHECK (true);

-- 5. Enable Supabase Realtime for live click & link updates
ALTER PUBLICATION supabase_realtime ADD TABLE public.urls;
ALTER PUBLICATION supabase_realtime ADD TABLE public.url_clicks;
