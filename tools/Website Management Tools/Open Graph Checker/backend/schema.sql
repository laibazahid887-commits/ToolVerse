-- Schema for Open Graph Checker in Supabase

CREATE TABLE IF NOT EXISTS public.og_checks (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    url TEXT NOT NULL,
    domain TEXT NOT NULL,
    title TEXT,
    description TEXT,
    og_title TEXT,
    og_description TEXT,
    og_image TEXT,
    og_url TEXT,
    og_type TEXT,
    og_site_name TEXT,
    twitter_card TEXT,
    score INTEGER DEFAULT 0,
    warnings_count INTEGER DEFAULT 0,
    passed_count INTEGER DEFAULT 0,
    meta_data JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- Index for domain search and order by recent
CREATE INDEX IF NOT EXISTS idx_og_checks_domain ON public.og_checks(domain);
CREATE INDEX IF NOT EXISTS idx_og_checks_created_at ON public.og_checks(created_at DESC);
