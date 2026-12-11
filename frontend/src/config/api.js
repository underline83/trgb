// frontend/src/config/api.js
import { segnaSessioneViva, ricordaIngressoSeLink } from "../utils/dopoLogin";

export const API_BASE = import.meta.env.VITE_API_BASE_URL;

/**
 * apiFetch — wrapper di fetch con gestione automatica token e 401.
 *
 * Uso: identico a fetch(url, options), ma:
 *  - inietta automaticamente `Authorization: Bearer <token>` se presente
 *  - su 401: cancella token/role da localStorage e rimanda a /login
 *    (se si era appena arrivati da un link, dopo il PIN si torna lì: utils/dopoLogin)
 *
 * Esempi:
 *   const res = await apiFetch(`${API_BASE}/endpoint`)
 *   const res = await apiFetch(`${API_BASE}/endpoint`, { method: "POST", body: JSON.stringify(data) })
 *   const res = await apiFetch(url, { headers: { "Content-Type": "application/json" } })
 */
// Dimessi (mig 267, 2026-12-11): l'utente di un dipendente dimesso entra per qualche
// mese solo per le sue buste paga. Il backend lo dice in login e refresh
// (accesso: "pieno" | "solo_buste", accesso_fino: AAAA-MM-GG); qui si ricorda, e
// App.jsx mostra il guscio ridotto. È cortesia: il blocco vero è nel backend.
export function salvaAccesso(data) {
  if (data?.accesso === "solo_buste") {
    localStorage.setItem("accesso", "solo_buste");
    localStorage.setItem("accesso_fino", data.accesso_fino || "");
  } else {
    localStorage.removeItem("accesso");
    localStorage.removeItem("accesso_fino");
  }
}

export async function apiFetch(url, options = {}) {
  const token = localStorage.getItem("token");

  const headers = {
    ...(options.headers || {}),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  const response = await fetch(url, { ...options, headers });

  if (response.status === 401) {
    // Log QUALE endpoint ha provocato il 401 — fondamentale per debug
    console.error(`[apiFetch] 401 su: ${url}`);
    console.error(`[apiFetch] Token presente: ${!!token}, lunghezza: ${token?.length || 0}`);
    // «Vedi come» scaduto (2026-11-06): non si esce, si torna al superadmin
    if (localStorage.getItem("vedi_come") && localStorage.getItem("vero_token")) {
      import("../utils/vediCome").then((m) => m.tornaAMe({ scaduto: true }));
      throw new Error("«Vedi come» scaduto: torno al tuo utente.");
    }
    localStorage.removeItem("token");
    localStorage.removeItem("role");
    ricordaIngressoSeLink();
    window.location.href = "/login";
    // Lancia un errore per interrompere la catena .then() del chiamante
    throw new Error(`Sessione scaduta (401 su ${url}). Reindirizzamento al login.`);
  }

  // Moduli a caldo (2026-12-11): il backend ha risposto «modulo_non_attivo» (un
  // modulo spento mentre la pagina era aperta) → rileggo l'elenco dei moduli così
  // il menu si aggiorna. Si guarda una copia: la risposta resta intera per chi chiama.
  if (response.status === 404) {
    response.clone().json()
      .then((corpo) => {
        if (corpo?.detail?.codice === "modulo_non_attivo") {
          import("../utils/activeModules").then((m) => m.refreshActiveModules());
        }
      })
      .catch(() => {});
  }

  if (token && response.ok) segnaSessioneViva();
  return response;
}

// ─── Auto-refresh token ───────────────────────────────────
// Rinnova il token ogni 30 minuti finché la pagina è aperta.
// Così anche se l'utente si allontana per un po', il token resta valido.

const REFRESH_INTERVAL_MS = 30 * 60 * 1000; // 30 minuti

async function refreshToken() {
  const token = localStorage.getItem("token");
  if (!token) return; // non loggato, skip

  try {
    const res = await fetch(`${API_BASE}/auth/refresh`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    });

    if (res.ok) {
      const data = await res.json();
      localStorage.setItem("token", data.access_token);
      if (data.role) localStorage.setItem("role", data.role);
      // Dimessi (mig 267): se nel frattempo il dipendente è stato dimesso (o riassunto)
      // l'accesso cambia a sessione aperta → si riparte dalla radice col guscio giusto.
      if (data.accesso && data.accesso !== (localStorage.getItem("accesso") || "pieno")) {
        salvaAccesso(data);
        window.location.replace("/");
      }
    }
    // Se 401 non facciamo nulla — scatterà al prossimo apiFetch
  } catch {
    // Errore di rete, riproverà al prossimo intervallo
  }
}

// Avvia il timer di refresh
setInterval(refreshToken, REFRESH_INTERVAL_MS);

// Refresh anche quando la pagina torna in primo piano (dopo tab switch / resume laptop)
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible") {
    refreshToken();
  }
});
