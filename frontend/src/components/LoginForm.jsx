import React, { useState, useEffect, useCallback } from "react";
import PinPad from "./PinPad";
import { destinazioneDopoLogin } from "../utils/dopoLogin";
import { salvaAccesso } from "../config/api";
const API_BASE = import.meta.env.VITE_API_BASE_URL;

/* ── Colori ruolo per bordo tile ── */
const ROLE_COLORS = {
  superadmin: "border-amber-500",
  admin:      "border-amber-500",
  contabile:  "border-cyan-500",
  sommelier:  "border-purple-500",
  capo_sala:  "border-indigo-500",
  sala:       "border-rose-500",
  chef:       "border-emerald-500",
  sous_chef:  "border-orange-500",
  commis:     "border-yellow-500",
  viewer:     "border-slate-400",
};
const ROLE_BG = {
  superadmin: "bg-amber-50",
  admin:      "bg-amber-50",
  contabile:  "bg-cyan-50",
  sommelier:  "bg-purple-50",
  capo_sala:  "bg-indigo-50",
  sala:       "bg-rose-50",
  chef:       "bg-emerald-50",
  sous_chef:  "bg-orange-50",
  commis:     "bg-yellow-50",
  viewer:     "bg-slate-50",
};
const ROLE_LABELS = {
  superadmin: "Admin",
  admin:      "Admin",
  contabile:  "Contabile",
  sommelier:  "Sommelier",
  capo_sala:  "Capo Sala",
  sala:       "Sala",
  chef:       "Chef",
  sous_chef:  "Sous Chef",
  commis:     "Commis",
  viewer:     "Viewer",
};

/* ── Iniziali per avatar ── */
function getInitials(name) {
  return name
    .split(" ")
    .map((w) => w[0])
    .join("")
    .toUpperCase()
    .slice(0, 2);
}

/* ────────────────────────────────────────────── */
export default function LoginForm({ setToken, setRole }) {
  const [users, setUsers]             = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const [error, setError]             = useState("");
  const [loading, setLoading]         = useState(false);

  /* Carica tile utenti */
  useEffect(() => {
    fetch(`${API_BASE}/auth/tiles`)
      .then((r) => r.json())
      .then(setUsers)
      .catch(() => {});
  }, []);

  /* ── Invio PIN ── */
  const submitPin = useCallback(
    async (currentPin) => {
      if (!selectedUser || currentPin.length < 4) return false;
      setLoading(true);
      setError("");
      try {
        const res = await fetch(`${API_BASE}/auth/login`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username: selectedUser.username, password: currentPin }),
        });
        if (res.status === 403) {
          // PIN giusto ma accesso chiuso (dipendente dimesso, mig 267): si dice perché
          const j = await res.json().catch(() => ({}));
          setError(j.detail || "Accesso non più attivo");
          return false;
        }
        if (!res.ok) throw new Error("PIN errato");
        const data = await res.json();
        salvaAccesso(data);
        localStorage.setItem("token", data.access_token);
        localStorage.setItem("role", data.role);
        localStorage.setItem("username", selectedUser.username);
        localStorage.setItem("pin_len", String(currentPin.length)); // per SezionePinGate
        localStorage.setItem("display_name", data.display_name || selectedUser.display_name);
        // Dopo il login: Home, non l'ultima pagina aperta (10/07/2026); ma se si è
        // arrivati da un link (QR, NFC, rubrica, notifica) si continua lì (24/11/2026).
        window.history.replaceState(null, "", destinazioneDopoLogin());
        setToken(data.access_token);
        setRole(data.role);
        return true;
      } catch {
        setError("PIN errato");
        return false;
      } finally {
        setLoading(false);
      }
    },
    [selectedUser, setToken, setRole]
  );

  // Lunghezza PIN: quella reale salvata dal backend (pin_len, da /auth/tiles).
  // Se non e' ancora nota (utente mai loggato dopo il 2026-10-19) si stima dal
  // ruolo ma SENZA invio automatico: si conferma col tasto verde, fino a 6 cifre.
  const knownLen = selectedUser?.pin_len || null;
  const expectedLen =
    knownLen ||
    (selectedUser && ["admin", "superadmin", "contabile"].includes(selectedUser.role) ? 6 : 4);

  /* ══════════════════════════════════════════════
     RENDER: SELEZIONE UTENTE (tile)
     ══════════════════════════════════════════════ */
  if (!selectedUser) {
    return (
      <div className="flex flex-col items-center gap-8 w-full max-w-md">
        {/* Logo / Titolo */}
        <div className="flex flex-col items-center gap-3">
          <div className="flex items-center gap-2.5">
            <svg viewBox="15 28 155 28" className="h-7 w-auto" aria-hidden="true">
              <g fill="none" strokeLinecap="round" strokeLinejoin="round" strokeWidth="5">
                <path d="M 20 50 L 20.3 48.8 L 20.6 47.7 L 21.0 46.5 L 21.4 45.4 L 21.9 44.3 L 22.4 43.2 L 23.0 42.2 L 23.6 41.1 L 24.3 40.1 L 25.0 39.2 L 25.9 38.2 L 26.8 37.3 L 27.7 36.6 L 28.7 35.9 L 29.7 35.3 L 30.7 34.8 L 31.8 34.4 L 32.9 34.1 L 34.1 33.9 L 35.3 33.8 L 36.5 33.8 L 37.7 33.9 L 38.8 34.1 L 40.0 34.2 L 41.1 34.5 L 42.2 34.8 L 43.3 35.2 L 44.3 35.6 L 45.4 36.1 L 46.4 36.6 L 47.4 37.2 L 48.4 37.8 L 49.4 38.4 L 50.4 39.0 L 51.3 39.7 L 52.3 40.3 L 53.3 41.0 L 54.2 41.7 L 55.2 42.4" stroke="#E8402B"/>
                <path d="M 75 50 L 75.3 48.8 L 75.6 47.7 L 76.0 46.5 L 76.4 45.4 L 76.9 44.3 L 77.4 43.2 L 78.0 42.2 L 78.6 41.1 L 79.3 40.1 L 80.0 39.2 L 80.9 38.2 L 81.8 37.3 L 82.7 36.6 L 83.7 35.9 L 84.7 35.3 L 85.7 34.8 L 86.8 34.4 L 87.9 34.1 L 89.1 33.9 L 90.3 33.8 L 91.5 33.8 L 92.7 33.9 L 93.8 34.1 L 95.0 34.2 L 96.1 34.5 L 97.2 34.8 L 98.3 35.2 L 99.3 35.6 L 100.4 36.1 L 101.4 36.6 L 102.4 37.2 L 103.4 37.8 L 104.4 38.4 L 105.4 39.0 L 106.3 39.7 L 107.3 40.3 L 108.3 41.0 L 109.2 41.7 L 110.2 42.4" stroke="#2EB872"/>
                <path d="M 130 50 L 130.3 48.8 L 130.6 47.7 L 131.0 46.5 L 131.4 45.4 L 131.9 44.3 L 132.4 43.2 L 133.0 42.2 L 133.6 41.1 L 134.3 40.1 L 135.0 39.2 L 135.9 38.2 L 136.8 37.3 L 137.7 36.6 L 138.7 35.9 L 139.7 35.3 L 140.7 34.8 L 141.8 34.4 L 142.9 34.1 L 144.1 33.9 L 145.3 33.8 L 146.5 33.8 L 147.7 33.9 L 148.8 34.1 L 150.0 34.2 L 151.1 34.5 L 152.2 34.8 L 153.3 35.2 L 154.3 35.6 L 155.4 36.1 L 156.4 36.6 L 157.4 37.2 L 158.4 37.8 L 159.4 38.4 L 160.4 39.0 L 161.3 39.7 L 162.3 40.3 L 163.3 41.0 L 164.2 41.7 L 165.2 42.4" stroke="#2E7BE8"/>
              </g>
            </svg>
            <span className="text-3xl font-extrabold text-brand-ink tracking-tight" style={{ fontFamily: "'Helvetica Neue', Arial, sans-serif" }}>
              TRGB
            </span>
          </div>
          <p className="text-brand-ink/60 text-sm">Seleziona il tuo profilo</p>
        </div>

        {/* Tile utenti */}
        <div className="flex gap-4 justify-center flex-wrap">
          {users.map((u) => (
            <button
              key={u.username}
              onClick={() => { setSelectedUser(u); setError(""); }}
              className={`
                flex flex-col items-center gap-3 p-6 rounded-2xl border-2
                ${ROLE_COLORS[u.role] || "border-slate-300"}
                ${ROLE_BG[u.role] || "bg-white"}
                hover:shadow-lg hover:scale-105
                transition-all duration-200 cursor-pointer
                w-32
              `}
            >
              {/* Avatar cerchio con iniziali */}
              <div className={`
                w-16 h-16 rounded-full flex items-center justify-center
                text-white text-xl font-bold
                ${u.role === "admin" || u.role === "superadmin" ? "bg-amber-500" :
                  u.role === "contabile" ? "bg-cyan-500" :
                  u.role === "sommelier" ? "bg-purple-500" :
                  u.role === "capo_sala" ? "bg-indigo-500" :
                  u.role === "sala" ? "bg-rose-500" :
                  u.role === "chef" ? "bg-emerald-500" :
                  u.role === "sous_chef" ? "bg-orange-500" :
                  u.role === "commis" ? "bg-yellow-500" : "bg-slate-400"}
              `}>
                {getInitials(u.display_name)}
              </div>
              <span className="font-semibold text-slate-800">{u.display_name}</span>
              <span className="text-xs text-slate-500">{ROLE_LABELS[u.role] || u.role}</span>
            </button>
          ))}
        </div>
      </div>
    );
  }

  /* ══════════════════════════════════════════════
     RENDER: PIN PAD
     ══════════════════════════════════════════════ */
  return (
    <div className="flex flex-col items-center gap-6 w-full max-w-xs">
      {/* Header utente selezionato */}
      <button
        onClick={() => { setSelectedUser(null); setError(""); }}
        className="flex items-center gap-2 text-slate-500 hover:text-slate-700 text-sm self-start"
      >
        <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
        </svg>
        Indietro
      </button>

      <div className="flex flex-col items-center gap-2">
        <div className={`
          w-20 h-20 rounded-full flex items-center justify-center
          text-white text-2xl font-bold
          ${selectedUser.role === "admin" || selectedUser.role === "superadmin" ? "bg-amber-500" :
            selectedUser.role === "contabile" ? "bg-cyan-500" :
            selectedUser.role === "sommelier" ? "bg-purple-500" :
            selectedUser.role === "capo_sala" ? "bg-indigo-500" :
            selectedUser.role === "sala" ? "bg-rose-500" :
            selectedUser.role === "chef" ? "bg-emerald-500" :
            selectedUser.role === "sous_chef" ? "bg-orange-500" :
            selectedUser.role === "commis" ? "bg-yellow-500" : "bg-slate-400"}
        `}>
          {getInitials(selectedUser.display_name)}
        </div>
        <h2 className="text-xl font-bold text-slate-800">{selectedUser.display_name}</h2>
        <p className="text-slate-500 text-sm">Inserisci il PIN</p>
      </div>

      {/* PIN pad condiviso (components/PinPad.jsx) — key: azzera il PIN al cambio utente */}
      <PinPad
        key={selectedUser.username}
        length={expectedLen}
        autoSubmit={!!knownLen}
        onSubmit={submitPin}
        loading={loading}
        error={error}
        onInput={() => setError("")}
        onEscape={() => { setSelectedUser(null); setError(""); }}
      />
    </div>
  );
}
