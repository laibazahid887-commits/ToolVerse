/* ==========================================================================
   SUPABASE REAL-TIME CLIENT INTEGRATION
   Handles Live Broadcasts, Speed Test Log Persistence, and Fallbacks
   Zero Language Names on UI Rule Strictly Enforced
   ========================================================================== */

class SupabaseService {
  constructor() {
    this.client = null;
    this.isRealtimeActive = false;
    this.listeners = [];
    this.init();
  }

  init() {
    // Check if Supabase SDK is loaded via CDN
    if (window.supabase && typeof window.supabase.createClient === 'function') {
      // Configuration parameters (can be configured via environment or setup)
      const SUPABASE_URL = window.SUPABASE_CONFIG?.url || 'https://example-supabase-project.supabase.co';
      const SUPABASE_KEY = window.SUPABASE_CONFIG?.key || 'example-anon-key';

      if (SUPABASE_URL && !SUPABASE_URL.includes('example-supabase')) {
        try {
          this.client = window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY);
          this.setupRealtimeSubscription();
          console.log('Real-time database service initialized successfully.');
        } catch (e) {
          console.warn('Real-time database connection standby. Operating in local mode.');
        }
      }
    }
  }

  setupRealtimeSubscription() {
    if (!this.client) return;

    try {
      const channel = this.client
        .channel('speed_tests_realtime')
        .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'speed_tests' }, (payload) => {
          this.notifyListeners(payload.new);
        })
        .subscribe((status) => {
          if (status === 'SUBSCRIBED') {
            this.isRealtimeActive = true;
            this.updateLiveBadgeStatus(true);
          }
        });
    } catch (err) {
      console.warn('Real-time broadcast subscription paused.');
    }
  }

  onRecordAdded(callback) {
    if (typeof callback === 'function') {
      this.listeners.push(callback);
    }
  }

  notifyListeners(record) {
    this.listeners.forEach((fn) => {
      try { fn(record); } catch (e) {}
    });
  }

  updateLiveBadgeStatus(active) {
    const indicator = document.getElementById('liveStatusIndicator');
    const label = document.getElementById('liveStatusLabel');
    if (indicator && label) {
      if (active) {
        indicator.style.background = '#10B981';
        label.textContent = 'Real-Time Sync Active';
      } else {
        indicator.style.background = '#64748B';
        label.textContent = 'Telemetry Stream';
      }
    }
  }

  async getApiUrl(endpoint) {
    if (window.speedEngine && typeof window.speedEngine.getApiBase === 'function') {
      const base = await window.speedEngine.getApiBase();
      if (base !== 'OFFLINE') return `${base}${endpoint}`;
    }
    return `http://127.0.0.1:5000/api${endpoint}`;
  }

  async saveRecord(testData) {
    // 1. Try sending to Backend API endpoint
    try {
      const url = await this.getApiUrl('/history');
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(testData)
      });
      if (response.ok) {
        const result = await response.json();
        return result.record;
      }
    } catch (e) {
      // Backend api offline fallback
    }

    // 2. Direct Supabase Client fallback if configured
    if (this.client) {
      try {
        const { data, error } = await this.client.from('speed_tests').insert([testData]).select();
        if (!error && data && data.length > 0) {
          return data[0];
        }
      } catch (err) {
        console.warn('Database save error:', err);
      }
    }

    // 3. Local fallback record format
    return {
      id: 'local-' + Date.now(),
      timestamp: new Date().toISOString(),
      ...testData
    };
  }

  async fetchHistory() {
    // 1. Try API Endpoint
    try {
      const url = await this.getApiUrl('/history');
      const res = await fetch(url);
      if (res.ok) {
        return await res.json();
      }
    } catch (e) {}

    // 2. Try Direct Supabase Client
    if (this.client) {
      try {
        const { data, error } = await this.client
          .from('speed_tests')
          .select('*')
          .order('timestamp', { ascending: false })
          .limit(10);
        if (!error && data) return data;
      } catch (e) {}
    }

    // 3. Telemetry history fallback
    return [];
  }
}

window.supabaseService = new SupabaseService();
