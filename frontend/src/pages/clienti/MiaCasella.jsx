// @version: v1.0 (2026-12-02) — «✉️ La mia casella»: ogni utente collega la PROPRIA casella aziendale (marco@…)
// Modulo: platform (mattone M.D, lettura) — pagina dentro Clienti › Posta — [core]
//
// Marco, 2/12/2026: «una casella di posta personale legata al mio utente; in teoria potrebbe essere
// attivata su ogni utente». La casella nasce legata a chi la crea (GET/POST /email/mie/): in Posta la
// vedono lui e il superadmin, e la legge Q. Stesso modulo di Impostazioni › Email, senza le scelte
// dell'amministratore (di chi è, se la legge l'AI). La password non torna mai indietro.
import React, { useState, useEffect, useCallback } from "react";
import { API_BASE, apiFetch } from "../../config/api";
import { Btn, Modal, FieldLabel, TextInput, StatusBadge } from "../../components/ui";

const VUOTA = { id: "", indirizzo: "", nome: "", imap_host: "", imap_port: "993", utente: "" };
const fmt = (s) => (s ? `${s.slice(8, 10)}/${s.slice(5, 7)} ${s.slice(11, 16)}` : "—");

export default function MiaCasella({ open, onClose, onCambiata }) {
  const [caselle, setCaselle] = useState(null);
  const [chiave, setChiave] = useState(true);
  const [form, setForm] = useState(null);
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [errore, setErrore] = useState("");
  const [msg, setMsg] = useState({});

  const carica = useCallback(() => {
    apiFetch(`${API_BASE}/email/mie/`)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error("Non riesco a leggere le tue caselle"))))
      .then((d) => {
        setCaselle(d.caselle || []);
        setChiave(d.chiave_cifratura !== false);
        if (!(d.caselle || []).length) setForm((f) => f || { ...VUOTA });
      })
      .catch((e) => setErrore(e.message));
  }, []);

  useEffect(() => {
    if (!open) return;
    setErrore(""); setMsg({}); setForm(null); setPassword("");
    carica();
  }, [open, carica]);

  const apri = (c) => {
    setErrore(""); setPassword("");
    setForm(c ? { id: c.id, indirizzo: c.indirizzo, nome: c.nome || "", imap_host: c.imap_host || "",
                  imap_port: String(c.imap_port || 993), utente: c.utente || "", ha_password: c.ha_password }
              : { ...VUOTA });
  };

  const salva = async () => {
    setBusy(true); setErrore("");
    try {
      const body = { nome: form.nome, imap_host: form.imap_host, imap_port: form.imap_port, utente: form.utente };
      if (form.id) body.id = form.id; else body.indirizzo = form.indirizzo;
      if (password) body.password = password;
      const r = await apiFetch(`${API_BASE}/email/mie/`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Errore salvataggio");
      setForm(null); setPassword("");
      setMsg({ [d.id]: "Salvata. Premi «Prova» per vedere se entra." });
      carica();
      onCambiata?.();
    } catch (e) {
      setErrore(e.message);
    } finally {
      setBusy(false);
    }
  };

  const prova = async (id) => {
    setBusy(true); setMsg((m) => ({ ...m, [id]: "Provo…" }));
    try {
      const r = await apiFetch(`${API_BASE}/email/caselle/${encodeURIComponent(id)}/prova`, { method: "POST" });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || `Errore ${r.status}`);
      setMsg((m) => ({ ...m, [id]: d.ok
        ? `Entra. Cartelle: ${Object.entries(d.cartelle_trovate || {}).map(([k, v]) => `${k} → ${v.length ? v.join(", ") : "—"}`).join(" · ")}. La prima lettura parte da sola entro pochi minuti.`
        : `Non entra — ${d.errore}` }));
    } catch (e) {
      setMsg((m) => ({ ...m, [id]: e.message }));
    } finally {
      setBusy(false);
    }
  };

  const accendi = async (c, attiva) => {
    setBusy(true);
    try {
      const r = await apiFetch(`${API_BASE}/email/mie/`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id: c.id, attiva }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Errore");
      carica();
      onCambiata?.();
    } catch (e) {
      setErrore(e.message);
    } finally {
      setBusy(false);
    }
  };

  const set = (k) => (v) => setForm((f) => ({ ...f, [k]: v }));

  return (
    <Modal open={open} onClose={onClose} title="✉️ La mia casella" size="lg"
      subtitle="La tua casella aziendale, letta da TRGB: in Posta la vedi tu (e il superadmin)."
      footer={<Btn variant="secondary" onClick={onClose}>Chiudi</Btn>}>
      <div className="space-y-4">
        <div className="px-3 py-2 rounded-lg text-xs bg-violet-50 border border-violet-200 text-violet-900">
          È una casella dell'azienda legata a te: TRGB la legge ogni pochi minuti senza cancellare né spostare niente,
          e <strong>la legge anche Q</strong> (l'assistente AI del locale) per il giro della posta e per preparare
          le bozze di risposta. Se Q la legge o no lo decide l'amministratore.
        </div>

        {errore && <div className="px-3 py-2 rounded-lg text-sm bg-red-50 border border-red-200 text-red-800 whitespace-pre-wrap">{errore}</div>}

        {(caselle || []).map((c) => (
          <div key={c.id} className="bg-neutral-50 border border-neutral-200 rounded-xl p-4 text-sm">
            <div className="flex flex-wrap items-center gap-2">
              <strong className="text-neutral-800">{c.indirizzo}</strong>
              <StatusBadge dot
                tone={!c.attiva ? "neutral" : c.mancanti?.length || c.errori_di_fila > 0 ? "warning" : c.ultimo_ok ? "success" : "neutral"}>
                {!c.attiva ? "Spenta" : c.mancanti?.length ? `Manca: ${c.mancanti.join(", ")}`
                  : c.errori_di_fila > 0 ? "Errori" : c.ultimo_ok ? "Attiva" : "Mai letta"}
              </StatusBadge>
              <span className="text-[10px] px-1.5 py-0.5 rounded bg-violet-100 text-violet-700 font-medium">
                {c.q === false ? "Q non la legge" : "la legge anche Q"}
              </span>
            </div>
            <div className="text-xs text-neutral-600 mt-2">
              {c.imap_host}:{c.imap_port} · ultima lettura riuscita <strong>{fmt(c.ultimo_ok)}</strong>
            </div>
            {c.ultimo_errore && (
              <div className="mt-2 px-3 py-2 rounded-lg text-xs bg-amber-50 border border-amber-200 text-amber-800">
                {c.errori_di_fila} letture fallite di fila — {c.ultimo_errore}
              </div>
            )}
            {msg[c.id] && <div className="text-xs text-neutral-700 mt-2">{msg[c.id]}</div>}
            <div className="flex flex-wrap gap-2 mt-3">
              <Btn size="md" variant="secondary" onClick={() => apri(c)} disabled={busy}>Modifica</Btn>
              <Btn size="md" variant="secondary" onClick={() => prova(c.id)} disabled={busy || c.mancanti?.length > 0}>Prova</Btn>
              <Btn size="md" variant="ghost" onClick={() => accendi(c, !c.attiva)} disabled={busy}>
                {c.attiva ? "Spegni la lettura" : "Riaccendi"}
              </Btn>
            </div>
          </div>
        ))}

        {form && (
          <div className="bg-white border border-neutral-300 rounded-xl p-4 space-y-3">
            <h3 className="font-semibold text-neutral-800">{form.id ? `Modifica ${form.indirizzo}` : "Collega la tua casella"}</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {form.id
                ? <FieldLabel label="Indirizzo"><div className="py-2 text-sm">{form.indirizzo}</div></FieldLabel>
                : <FieldLabel label="Indirizzo" required>
                    <TextInput type="email" value={form.indirizzo} onChange={set("indirizzo")} placeholder="nome@tuodominio.it" autoComplete="off" />
                  </FieldLabel>}
              <FieldLabel label="Nome breve" hint="Come compare nei pulsanti della Posta">
                <TextInput value={form.nome} onChange={set("nome")} placeholder="marco" />
              </FieldLabel>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div className="col-span-2">
                <FieldLabel label="Server IMAP" required hint="Aruba: imaps.aruba.it">
                  <TextInput value={form.imap_host} onChange={set("imap_host")} placeholder="imaps.aruba.it" autoComplete="off" />
                </FieldLabel>
              </div>
              <FieldLabel label="Porta">
                <TextInput value={form.imap_port} onChange={set("imap_port")} placeholder="993" inputMode="numeric" />
              </FieldLabel>
            </div>
            <FieldLabel label="Utente" hint="Vuoto = l'indirizzo">
              <TextInput value={form.utente} onChange={set("utente")} placeholder={form.indirizzo || ""} autoComplete="off" />
            </FieldLabel>
            <FieldLabel label="Password"
              hint={`${form.ha_password ? "Già impostata: scrivi solo per sostituirla. " : ""}Salvata cifrata: non esce mai da qui, nemmeno verso Q.${chiave ? "" : " Manca la chiave di cifratura sul server: al salvataggio ti dico cosa chiedere all'amministratore."}`}>
              <TextInput type="password" value={password} onChange={setPassword}
                placeholder={form.ha_password ? "••••••••" : "password della casella"} autoComplete="new-password" />
            </FieldLabel>
            <div className="flex flex-wrap gap-2 pt-1">
              <Btn size="md" onClick={salva} loading={busy} disabled={busy || (!form.id && !form.indirizzo.trim()) || !form.imap_host.trim()}>Salva</Btn>
              {(caselle || []).length > 0 && <Btn size="md" variant="secondary" onClick={() => setForm(null)} disabled={busy}>Annulla</Btn>}
            </div>
          </div>
        )}

        {!form && caselle && (
          <Btn size="md" variant="secondary" onClick={() => apri(null)} disabled={busy}>+ Collega un'altra casella</Btn>
        )}
      </div>
    </Modal>
  );
}
