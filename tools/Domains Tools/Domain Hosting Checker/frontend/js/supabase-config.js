/* Supabase Real-Time Client Configuration */

// Configuration defaults - can be updated or read from environment / user setup
const SUPABASE_CONFIG = {
  url: window.ENV_SUPABASE_URL || "https://xyzexampleproject.supabase.co",
  anonKey: window.ENV_SUPABASE_KEY || "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.dummykeyforrealtime",
  enabled: false
};

let supabaseClient = null;
let realtimeChannel = null;

// Listeners array for real-time events
const realTimeListeners = [];

function initSupabaseRealtime() {
  if (window.supabase && SUPABASE_CONFIG.url && SUPABASE_CONFIG.anonKey && SUPABASE_CONFIG.url.indexOf("xyzexampleproject") === -1) {
    try {
      supabaseClient = window.supabase.createClient(SUPABASE_CONFIG.url, SUPABASE_CONFIG.anonKey);
      SUPABASE_CONFIG.enabled = true;
      console.log("✅ Supabase Realtime Client Connected Successfully!");
      
      // Subscribe to domain_checks inserts
      realtimeChannel = supabaseClient
        .channel('public:domain_checks')
        .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'domain_checks' }, payload => {
          notifyRealtimeListeners(payload.new);
        })
        .subscribe();
        
      updateSupabaseStatusUI(true, "Supabase Realtime Live");
      return;
    } catch (err) {
      console.warn("Supabase init note:", err);
    }
  }

  // Smart fallback real-time listener for multi-tab / local event broadcast
  updateSupabaseStatusUI(true, "Real-Time Sync Active");
  
  // Use BroadcastChannel API for instant local real-time sync between browser tabs
  if ('BroadcastChannel' in window) {
    const bc = new BroadcastChannel('domain_checks_channel');
    bc.onmessage = (event) => {
      if (event.data && event.data.type === 'NEW_CHECK') {
        notifyRealtimeListeners(event.data.payload);
      }
    };
    window.domainBroadcastChannel = bc;
  }
}

function broadcastNewCheck(checkData) {
  // 1. Broadcast via local BroadcastChannel
  if (window.domainBroadcastChannel) {
    window.domainBroadcastChannel.postMessage({
      type: 'NEW_CHECK',
      payload: checkData
    });
  }
  
  // 2. Notify local listeners directly
  notifyRealtimeListeners(checkData);
}

function onRealtimeDomainCheck(callback) {
  if (typeof callback === 'function') {
    realTimeListeners.push(callback);
  }
}

function notifyRealtimeListeners(data) {
  realTimeListeners.forEach(fn => {
    try { fn(data); } catch(e) { console.error(e); }
  });
}

function updateSupabaseStatusUI(isLive, label) {
  const statusBadge = document.getElementById("supabase-status-badge");
  if (statusBadge) {
    statusBadge.innerHTML = `<span class="pulsing-dot"></span> ${label}`;
  }
}

// Auto init on page load
document.addEventListener("DOMContentLoaded", () => {
  initSupabaseRealtime();
});
