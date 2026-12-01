// Supabase Client Initialization & Real-Time Listener
// Add your Supabase credentials here or configure them via backend

const SUPABASE_URL = "https://your-supabase-url.supabase.co";
const SUPABASE_ANON_KEY = "your-supabase-anon-key";

let supabaseClient = null;

if (window.supabase && SUPABASE_URL !== "https://your-supabase-url.supabase.co") {
  try {
    supabaseClient = window.supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY);
    console.log("Supabase Client initialized successfully.");
  } catch (err) {
    console.warn("Supabase init error:", err);
  }
}

/**
 * Subscribe to real-time domain check events in Supabase.
 * Calls callback(newRecord) when a new domain age check occurs.
 */
function subscribeToDomainChecks(onNewCheck) {
  if (!supabaseClient) {
    console.log("Real-time listener running in local fallback mode.");
    return null;
  }

  try {
    const channel = supabaseClient
      .channel('public:domain_checks')
      .on(
        'postgres_changes',
        { event: 'INSERT', schema: 'public', table: 'domain_checks' },
        (payload) => {
          if (payload.new && typeof onNewCheck === 'function') {
            onNewCheck(payload.new);
          }
        }
      )
      .subscribe();

    return channel;
  } catch (e) {
    console.error("Supabase subscription error:", e);
    return null;
  }
}
