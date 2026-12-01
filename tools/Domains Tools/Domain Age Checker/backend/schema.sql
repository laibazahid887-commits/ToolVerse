-- Supabase SQL Schema for Domain Age Checker
-- Execute this SQL script in your Supabase SQL Editor to create the domain_checks table and enable Realtime!

CREATE TABLE IF NOT EXISTS public.domain_checks (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
    domain VARCHAR(255) NOT NULL,
    creation_date VARCHAR(50),
    expiration_date VARCHAR(50),
    age_string VARCHAR(100),
    total_days INT DEFAULT 0,
    registrar VARCHAR(255)
);

-- Enable Row Level Security (RLS)
ALTER TABLE public.domain_checks ENABLE ROW LEVEL SECURITY;

-- Create policy allowing public read access (for real-time live check feed)
CREATE POLICY "Allow public read access" 
ON public.domain_checks FOR SELECT 
USING (true);

-- Create policy allowing public insert access
CREATE POLICY "Allow public insert access" 
ON public.domain_checks FOR INSERT 
WITH CHECK (true);

-- Enable Realtime broadcasting for domain_checks table
ALTER PUBLICATION supabase_realtime ADD TABLE public.domain_checks;
