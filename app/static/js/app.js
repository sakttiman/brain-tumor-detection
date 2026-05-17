/* Global helpers */

// Generic fetch helper with error handling
async function apiFetch(url, options = {}) {
  const defaults = {
    headers: { 'Content-Type': 'application/json' },
  };
  const res = await fetch(url, { ...defaults, ...options });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
  return data;
}

// Auto-dismiss alerts
document.querySelectorAll('[data-auto-dismiss]').forEach((el) => {
  const ms = parseInt(el.dataset.autoDismiss, 10) || 3000;
  setTimeout(() => el.remove(), ms);
});
