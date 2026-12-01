const { createClient } = require('@supabase/supabase-js');
require('dotenv').config();

const supabaseUrl = process.env.SUPABASE_URL || '';
const supabaseKey = process.env.SUPABASE_ANON_KEY || '';

const isConfigured = supabaseUrl && supabaseKey && !supabaseUrl.includes('your-supabase-project');

let supabase = null;
if (isConfigured) {
  try {
    supabase = createClient(supabaseUrl, supabaseKey);
  } catch (err) {
    console.warn('Supabase client initialization warning:', err.message);
  }
}

// In-memory fallback array for local operation
const inMemoryHistory = [];

async function saveTestResult(data) {
  const record = {
    id: data.id || 'speed_' + Date.now() + '_' + Math.random().toString(36).substring(2, 7),
    url: data.url,
    domain: data.domain,
    strategy: data.strategy || 'desktop',
    performance_score: data.performanceScore,
    core_web_vitals: data.coreWebVitals,
    timing_metrics: data.timingMetrics,
    page_stats: data.pageStats,
    detailed_tables: data.detailedTables,
    opportunities: data.opportunities,
    diagnostics: data.diagnostics,
    created_at: new Date().toISOString()
  };

  // Always keep in memory fallback
  inMemoryHistory.unshift(record);
  if (inMemoryHistory.length > 50) inMemoryHistory.pop();

  if (supabase) {
    try {
      const { data: inserted, error } = await supabase
        .from('speed_tests')
        .insert([record])
        .select();

      if (error) {
        console.warn('Supabase insert warning (falling back to memory):', error.message);
      } else if (inserted && inserted[0]) {
        return inserted[0];
      }
    } catch (e) {
      console.warn('Supabase save error:', e.message);
    }
  }

  return record;
}

async function getRecentHistory(limit = 10) {
  if (supabase) {
    try {
      const { data, error } = await supabase
        .from('speed_tests')
        .select('*')
        .order('created_at', { ascending: false })
        .limit(limit);

      if (!error && data && data.length > 0) {
        return data;
      }
    } catch (e) {
      console.warn('Supabase fetch error:', e.message);
    }
  }

  return inMemoryHistory.slice(0, limit);
}

async function getTestById(id) {
  if (supabase) {
    try {
      const { data, error } = await supabase
        .from('speed_tests')
        .select('*')
        .eq('id', id)
        .single();

      if (!error && data) {
        return data;
      }
    } catch (e) {
      console.warn('Supabase getById error:', e.message);
    }
  }

  return inMemoryHistory.find(item => item.id === id) || null;
}

module.exports = {
  saveTestResult,
  getRecentHistory,
  getTestById
};
