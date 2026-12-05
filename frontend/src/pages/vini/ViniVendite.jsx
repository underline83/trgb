// src/pages/vini/ViniVendite.jsx
// Modulo: vini
// @version: v2.7-classifica — riquadro «Classifica»: per utente, bottiglie intere e bottiglie aperte al calice (separate) nel periodo (vini 4.22, 2026-12-05)
// v2.6-hook-condiviso — registrazione vendita spostata in useRegistraVenditaVino (stessa della Home sommelier), avvisi nel messaggio del form invece di alert (2026-11-05)
// v2.5-scanner-qr — 📷 Scansiona QR etichetta → vino selezionato (vini 3.93)
// @version: v2.4-matrice-celle — vendita da Matrice guidata dalle celle reali, non dal testo LOCAZIONE_3 (vini 3.89). v2.3: M.I primitives
// Hub Vendite — registrazione vendita bottiglia o calici, storico vendite, KPI

import React, { useState, useEffect, useCallback, useRef, useMemo } from "react";
import { useNavigate } from "react-router-dom";
import { API_BASE, apiFetch } from "../../config/api";
import Tooltip from "../../components/Tooltip";
import ViniNav from "./ViniNav";
import { Btn } from "../../components/ui";
import CaliciDisponibiliCard from "../../components/widgets/CaliciDisponibiliCard";
import DecidiPrezzoCalice from "../../components/vini/DecidiPrezzoCalice";
import useRegistraVenditaVino, {
  MODALITA, buildLocOptions, defaultPrezzoCalice, prezzoCaliceSalvato,
} from "../../hooks/useRegistraVenditaVino";
import QrScanner from "../../components/QrScanner";
import MatriceCelleVendita from "../../components/vini/MatriceCelleVendita";

// ─────────────────────────────────────────────────────────────
// COSTANTI
// ─────────────────────────────────────────────────────────────
// MODALITA: solo le due modalità REGISTRABILI dal form Vendite (tab Bottiglia
// e Calici). La costante è iterata per generare le tab del form, quindi NON
// va estesa con eventi non-registrabili (regressione vini 3.63 → fix 3.65).
// (MODALITA vive in hooks/useRegistraVenditaVino.js dal 2026-11-05)

// BADGE_TIPI: superset di MODALITA usato SOLO per il rendering del badge nella
// tabella Storico vendite. Include ATTIVAZIONE che è un evento tracciato (non
// una vendita: deriva da `[CALICI-RESIDUO]` in update_bottiglia_aperta, vini
// 3.63). Compare nello storico ma non tra le tab di registrazione.
const BADGE_TIPI = {
  ...MODALITA,
  ATTIVAZIONE: { label: "Attivazione", icon: "🥂↻", desc: "Bottiglia aperta per servizio al calice (non è una vendita)", color: "bg-amber-50 text-amber-800 border-amber-200" },
};

function formatDate(isoStr) {
  if (!isoStr) return "—";
  try {
    const d = new Date(isoStr);
    return d.toLocaleString("it-IT", {
      day: "2-digit", month: "2-digit", year: "2-digit",
      hour: "2-digit", minute: "2-digit",
    });
  } catch {
    return isoStr;
  }
}

/** Riconosce la modalità da una nota di movimento */
function parseModalita(note) {
  if (!note) return null;
  // L'ordine conta: [CALICI-RESIDUO] include la sottostringa [CALICI] e va
  // intercettato prima.
  if (note.includes("[CALICI-RESIDUO]")) return "ATTIVAZIONE";
  if (note.includes("[CALICI]")) return "CALICI";
  if (note.includes("[BOTTIGLIA]")) return "BOTTIGLIA";
  return null;
}

// ─────────────────────────────────────────────────────────────
// COMPONENTE PRINCIPALE
// ─────────────────────────────────────────────────────────────
export default function ViniVendite() {
  const navigate = useNavigate();

  // ── Stats dalla dashboard ──
  const [stats, setStats] = useState(null);
  // Classifica per utente: si ricarica a ogni vendita registrata
  const [classificaTick, setClassificaTick] = useState(0);

  // ── Registrazione rapida ──
  // La logica di registrazione (ricerca, QR, locazione, Matrice, «decidi prezzo
  // calice») vive in useRegistraVenditaVino: è la stessa del riquadro «Vendi o
  // apri» della Home sommelier (2026-11-05).
  const formRef = useRef(null);
  const {
    searchText, setSearchText, suggestions, showSuggestions, setShowSuggestions,
    selectedVino, setSelectedVino, modalita, setModalita,
    regLoc, setRegLoc, regQta, setRegQta, regNote, setRegNote,
    submitting, submitMsg, setSubmitMsg,
    decidiPrezzo, setDecidiPrezzo, confermaPrezzoCalice,
    searchRef, suggestionsRef, scanOpen, setScanOpen,
    matriceStato, myCelleMatrice, selectedCelle, matriceLoading, usaGriglia, toggleCella,
    selectVino, onScan, clearVino, submitVendita,
  } = useRegistraVenditaVino({
    onRegistrata: () => { fetchMovimenti(true); fetchStats(); setClassificaTick(t => t + 1); },
    onCaliceAttivato: () => { fetchMovimenti(true); fetchStats(); setClassificaTick(t => t + 1); },
    onScanSelezionato: () => formRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }),
  });

  // ── Storico vendite ──
  const [movimenti, setMovimenti] = useState([]);
  const [movTotal, setMovTotal] = useState(0);
  const [movLoading, setMovLoading] = useState(false);
  const [filtroText, setFiltroText] = useState("");
  const [filtroDataDa, setFiltroDataDa] = useState("");
  const [filtroDataA, setFiltroDataA] = useState("");
  const [page, setPage] = useState(0);
  const PAGE_SIZE = 30;

  // ── Ordinamento colonne storico ──
  const [sortKey, setSortKey] = useState(null);
  const [sortDir, setSortDir] = useState("desc");
  const handleSort = (key) => {
    if (sortKey === key) { setSortDir(d => d === "asc" ? "desc" : "asc"); }
    else { setSortKey(key); setSortDir(key === "data" ? "desc" : "asc"); }
  };
  const SortIcon = ({ col }) => {
    if (sortKey !== col) return <span className="text-neutral-300 ml-0.5">↕</span>;
    return <span className="text-amber-600 ml-0.5">{sortDir === "asc" ? "↑" : "↓"}</span>;
  };
  const movimentiOrdinati = useMemo(() => {
    if (!sortKey || !movimenti.length) return movimenti;
    const dir = sortDir === "asc" ? 1 : -1;
    return [...movimenti].sort((a, b) => {
      switch (sortKey) {
        case "data": return ((a.data_mov || "") < (b.data_mov || "") ? -1 : 1) * dir;
        case "qta": return ((a.qta || 0) - (b.qta || 0)) * dir;
        case "vino": return ((a.vino_desc || "").toLowerCase() < (b.vino_desc || "").toLowerCase() ? -1 : 1) * dir;
        case "modalita": {
          const ma = (a.note || "").includes("[CALICI]") ? "C" : "B";
          const mb = (b.note || "").includes("[CALICI]") ? "C" : "B";
          return (ma < mb ? -1 : 1) * dir;
        }
        case "locazione": return ((a.locazione || "") < (b.locazione || "") ? -1 : 1) * dir;
        case "utente": return ((a.utente || "") < (b.utente || "") ? -1 : 1) * dir;
        default: return 0;
      }
    });
  }, [movimenti, sortKey, sortDir]);

  // ── Fetch stats ──
  const fetchStats = useCallback(async () => {
    try {
      const res = await apiFetch(`${API_BASE}/vini/magazzino/dashboard`);
      if (res.ok) setStats(await res.json());
    } catch { /* silenzioso */ }
  }, []);

  // ── Fetch vendite (solo tipo=VENDITA) ──
  const fetchMovimenti = useCallback(async (resetPage = false) => {
    setMovLoading(true);
    const p = resetPage ? 0 : page;
    if (resetPage) setPage(0);

    const params = new URLSearchParams();
    params.set("tipo", "VENDITA");
    if (filtroText) params.set("text", filtroText);
    if (filtroDataDa) params.set("data_da", filtroDataDa);
    if (filtroDataA) params.set("data_a", filtroDataA);
    params.set("limit", PAGE_SIZE);
    params.set("offset", p * PAGE_SIZE);

    try {
      const res = await apiFetch(`${API_BASE}/vini/magazzino/movimenti-globali?${params}`);
      if (res.ok) {
        const data = await res.json();
        setMovimenti(data.items || []);
        setMovTotal(data.total || 0);
      }
    } catch { /* silenzioso */ }
    setMovLoading(false);
  }, [filtroText, filtroDataDa, filtroDataA, page]);

  useEffect(() => { fetchStats(); }, [fetchStats]);
  useEffect(() => { fetchMovimenti(); }, [fetchMovimenti]);

  // ── Registra vendita ──
  // "Attiva calice da bottiglia residua": click dal bottone +🥂 in storico
  // vendite. Caso: bottiglia venduta come intera, il cliente la lascia
  // avanzata, decidiamo di servire i calici residui. NON crea movimento
  // (la bottiglia era già stata venduta), si limita ad attivare il flag
  // BOTTIGLIA_APERTA=1 + DATA_APERTURA. Se il vino non è in carta calici
  // (VENDITA_CALICE != SI), apre il modale DecidiPrezzoCalice per fissare
  // il prezzo manuale. Sessione 2026-05-11.
  const [attivandoCaliceId, setAttivandoCaliceId] = useState(null);
  const attivaCaliceDaResiduo = async (movimento) => {
    if (!movimento?.vino_id) return;
    setAttivandoCaliceId(movimento.id);
    try {
      // Pre-carica il vino completo (lo storico ha solo vino_id/desc/produttore)
      const r = await apiFetch(`${API_BASE}/vini/magazzino/${movimento.vino_id}`);
      if (!r.ok) throw new Error("Vino non trovato");
      const vino = await r.json();
      // Se già aperta, basta un toast informativo
      if (vino.BOTTIGLIA_APERTA) {
        setSubmitMsg(`ℹ ${vino.DESCRIZIONE} è già in mescita.`);
        setTimeout(() => setSubmitMsg(""), 4000);
        return;
      }
      // Se VENDITA_CALICE = 1 → patch diretto BOTTIGLIA_APERTA=1 (V-H.E: INTEGER 0/1)
      if (vino.VENDITA_CALICE === 1) {
        await patchAttivaCalice(vino.id);
        setSubmitMsg(`✅ 🥂 ${vino.DESCRIZIONE} attivato per i calici.`);
        setTimeout(() => setSubmitMsg(""), 4000);
        return;
      }
      // Altrimenti: apri modale DecidiPrezzoCalice
      setDecidiPrezzo({
        vino,
        defaultPrezzo: defaultPrezzoCalice(vino),
        prezzoIniziale: prezzoCaliceSalvato(vino),
        // flag interno per indicare "no movimento, solo attivazione"
        soloAttivazione: true,
      });
    } catch (err) {
      setSubmitMsg(`❌ ${err.message}`);
      setTimeout(() => setSubmitMsg(""), 5000);
    } finally {
      setAttivandoCaliceId(null);
    }
  };

  // ── Annulla attivazione calici da residuo ──
  // Click dal bottone "↩ Annulla" sulla riga ATTIVAZIONE dello storico vendite.
  // DELETE del movimento [CALICI-RESIDUO]: il backend in atomico chiude anche
  // la bottiglia (BOTTIGLIA_APERTA=0). Per "ripristinare" basta ricliccare il
  // +🥂 sulla VENDITA bottiglia originale (la riga torna BOTTIGLIA dopo
  // l'annullamento).
  const [annullandoAttivazioneId, setAnnullandoAttivazioneId] = useState(null);
  const annullaAttivazione = async (movimento) => {
    if (!movimento?.id) return;
    if (!window.confirm(
      "Annulla l'attivazione calici da residuo?\n\n" +
      "Il movimento viene cancellato e la bottiglia torna chiusa. Per riattivare " +
      "ricicca il tasto +🥂 sulla vendita bottiglia originale."
    )) return;
    setAnnullandoAttivazioneId(movimento.id);
    try {
      const r = await apiFetch(`${API_BASE}/vini/magazzino/movimenti/${movimento.id}`, {
        method: "DELETE",
      });
      if (!r.ok) {
        const err = await r.json().catch(() => ({}));
        throw new Error(err.detail || `Errore ${r.status}`);
      }
      setSubmitMsg("✅ Attivazione annullata, bottiglia chiusa.");
      setTimeout(() => setSubmitMsg(""), 4000);
      fetchMovimenti(); // ricarica storico
    } catch (err) {
      setSubmitMsg(`❌ ${err.message}`);
      setTimeout(() => setSubmitMsg(""), 5000);
    } finally {
      setAnnullandoAttivazioneId(null);
    }
  };

  // PATCH che attiva BOTTIGLIA_APERTA=1 (DATA_APERTURA viene gestita backend)
  const patchAttivaCalice = async (vinoId, extra = {}) => {
    const r = await apiFetch(`${API_BASE}/vini/magazzino/${vinoId}/bottiglia-aperta`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ BOTTIGLIA_APERTA: 1, ...extra }),
    });
    if (!r.ok) {
      const err = await r.json().catch(() => ({}));
      throw new Error(err.detail || `Errore ${r.status}`);
    }
    // Refresh storico + widget (CaliciDisponibili si autocarica al prossimo mount,
    // ma forziamo un refetch dei dati lato pagina)
    fetchMovimenti(true);
    fetchStats();
  };

  // Esegue effettivamente la POST del movimento. Estratto da submitVendita
  // perché può essere chiamato sia direttamente sia dopo la conferma del modale
  // "Decidi prezzo calice" (con prezzo+nota aggiuntiva).
  // ── Filtri storico ──
  const applicaFiltri = () => fetchMovimenti(true);
  const resetFiltri = () => {
    setFiltroText(""); setFiltroDataDa(""); setFiltroDataA("");
    setPage(0);
  };

  const totalPages = Math.ceil(movTotal / PAGE_SIZE);

  // ─────────────────────────────────────────────────────────
  // RENDER
  // ─────────────────────────────────────────────────────────
  return (
    <div className="min-h-screen bg-brand-cream">
      <ViniNav current="vendite" />
      <div className="max-w-6xl mx-auto p-4 sm:p-6 space-y-6">

        {/* HEADER */}
        <div className="bg-white rounded-3xl shadow-2xl p-8 border border-neutral-200">
          <div className="flex flex-col sm:flex-row justify-between gap-4">
            <div>
              <h1 className="text-3xl font-bold text-amber-900 font-playfair">
                🛒 Vendite
              </h1>
              <p className="text-neutral-500 text-sm mt-1">
                Registra vendite bottiglia o calici, consulta lo storico
              </p>
            </div>
            <Btn variant="secondary" size="md" type="button" onClick={() => navigate("/vini")} className="self-start">
              ← Menu Vini
            </Btn>
          </div>
        </div>

        {/* ── KPI RAPIDI ──────────────────────────────────── */}
        {stats && (
          <div className="space-y-4">
            {/* Vendite bottiglie */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <KpiTile label="Vendute oggi" value={stats.vendute_oggi ?? 0} unit="bt" color="violet" />
              <KpiTile label="Vendute 7gg" value={stats.vendute_7gg} unit="bt" color="violet" />
              <KpiTile label="Vendute 30gg" value={stats.vendute_30gg} unit="bt" color="violet" />
              <KpiTile label="Bottiglie in cantina" value={stats.total_bottiglie} unit="bt" color="amber" />
            </div>
            {/* Aperte per calici */}
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              <KpiTile label="Aperte oggi" value={stats.aperte_oggi ?? 0} unit="bt" color="rose" />
              <KpiTile label="Aperte 7gg" value={stats.aperte_7gg ?? 0} unit="bt" color="rose" />
              <KpiTile label="Aperte 30gg" value={stats.aperte_30gg ?? 0} unit="bt" color="rose" />
            </div>
          </div>
        )}

        {/* ── CLASSIFICA PER UTENTE (2026-12-05) ──────────── */}
        <ClassificaVendite refreshKey={classificaTick} />

        {/* ── CALICI DISPONIBILI (sessione 58) ────────────── */}
        <CaliciDisponibiliCard
          showResetTimer
          onClick={(v) => navigate(`/vini/magazzino/${v.id}`)}
        />

        {/* ── REGISTRAZIONE VENDITA ───────────────────────── */}
        <div ref={formRef} className="bg-white rounded-3xl shadow-xl p-6 border border-neutral-200 scroll-mt-4">
          <div className="flex items-center justify-between gap-3 mb-4">
            <h2 className="text-lg font-bold text-neutral-800">
              Registra vendita
            </h2>
            <Btn variant="secondary" size="md" type="button" onClick={() => setScanOpen(true)}
              title="Inquadra l'etichetta QR della bottiglia">
              📷 Scansiona QR
            </Btn>
          </div>
          {scanOpen && (
            <QrScanner title="Inquadra l'etichetta della bottiglia" onResult={onScan} onClose={() => setScanOpen(false)} />
          )}

          {/* Toggle Bottiglia / Calici */}
          <div className="flex gap-3 mb-5">
            {Object.entries(MODALITA).map(([key, m]) => (
              <button
                key={key}
                type="button"
                onClick={() => setModalita(key)}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl border-2 font-semibold text-sm transition ${
                  modalita === key
                    ? m.color + " shadow-md"
                    : "bg-neutral-50 border-neutral-200 text-neutral-500 hover:border-neutral-300"
                }`}
              >
                <span className="text-xl">{m.icon}</span>
                <span>{m.label}</span>
                <span className="text-[10px] font-normal opacity-70 hidden sm:inline">— {m.desc}</span>
              </button>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-end">
            {/* Ricerca vino */}
            <div className="md:col-span-5 relative">
              <label className="block text-xs font-semibold text-neutral-500 mb-1 uppercase tracking-wide">
                Vino
              </label>
              <input
                ref={searchRef}
                type="text"
                value={searchText}
                onChange={(e) => { setSearchText(e.target.value); setSelectedVino(null); }}
                onFocus={() => suggestions.length > 0 && setShowSuggestions(true)}
                placeholder="Cerca per nome, produttore o ID..."
                className={`w-full border rounded-xl px-3 py-2.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-violet-300 ${
                  selectedVino ? "border-violet-300 pr-24" : "border-neutral-300"
                }`}
              />
              {selectedVino && (
                <span className="absolute right-3 top-8 flex items-center gap-1.5 text-xs text-violet-600 font-semibold">
                  #{selectedVino.id} — {selectedVino.QTA_TOTALE ?? 0} bt
                  <Tooltip label="Deseleziona vino">
                    <button
                      type="button"
                      onClick={clearVino}
                      className="ml-1 w-5 h-5 flex items-center justify-center rounded-full bg-neutral-200 text-neutral-500 hover:bg-red-100 hover:text-red-600 transition text-xs font-bold"
                    >
                      ✕
                    </button>
                  </Tooltip>
                </span>
              )}

              {/* Dropdown suggerimenti */}
              {showSuggestions && suggestions.length > 0 && (
                <div
                  ref={suggestionsRef}
                  className="absolute z-50 left-0 right-0 mt-1 bg-white border border-neutral-200 rounded-xl shadow-lg max-h-64 overflow-y-auto"
                >
                  {suggestions.map((v) => (
                    <button
                      key={v.id}
                      type="button"
                      onClick={() => selectVino(v)}
                      className="w-full text-left px-4 py-2.5 hover:bg-violet-50 transition border-b border-neutral-100 last:border-0"
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <span className="inline-flex items-center bg-slate-700 text-white text-[10px] font-bold px-1.5 py-0.5 rounded font-mono mr-2">
                            #{v.id}
                          </span>
                          <span className="text-sm font-medium text-neutral-800">
                            {v.DESCRIZIONE}
                          </span>
                          {v.PRODUTTORE && (
                            <span className="text-xs text-neutral-500 ml-1">— {v.PRODUTTORE}</span>
                          )}
                          {v.ANNATA && (
                            <span className="text-xs text-neutral-400 ml-1">({v.ANNATA})</span>
                          )}
                        </div>
                        <div className="text-right ml-3 shrink-0">
                          <span className={`text-sm font-bold ${(v.QTA_TOTALE ?? 0) === 0 ? "text-red-500" : "text-neutral-700"}`}>
                            {v.QTA_TOTALE ?? 0} bt
                          </span>
                          {v.PREZZO_CARTA && (
                            <span className="text-[10px] text-neutral-400 block">€{v.PREZZO_CARTA}</span>
                          )}
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Locazione */}
            <div className="md:col-span-3">
              <label className="block text-xs font-semibold text-neutral-500 mb-1 uppercase tracking-wide">
                Da locazione <span className="text-red-400">*</span>
              </label>
              <select
                value={regLoc}
                onChange={(e) => setRegLoc(e.target.value)}
                disabled={!selectedVino}
                className={`w-full border rounded-xl px-3 py-2.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-violet-300 ${
                  !regLoc && selectedVino ? "border-red-300" : "border-neutral-300"
                } ${!selectedVino ? "opacity-40 cursor-not-allowed" : ""}`}
              >
                <option value="">— Seleziona —</option>
                {selectedVino && buildLocOptions(selectedVino).map((loc) => (
                  <option key={loc.value} value={loc.value}>
                    {loc.label} ({loc.qta} bt)
                  </option>
                ))}
              </select>

            </div>

            {/* Quantità */}
            <div className="md:col-span-1">
              <label className="block text-xs font-semibold text-neutral-500 mb-1 uppercase tracking-wide">
                Qtà
              </label>
              <input
                type="number"
                value={regQta}
                min={1}
                onChange={(e) => setRegQta(e.target.value)}
                readOnly={usaGriglia}
                placeholder="1"
                className={`w-full border border-neutral-300 rounded-xl px-3 py-2.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-violet-300 ${
                  usaGriglia ? "bg-neutral-100 cursor-not-allowed" : ""
                }`}
              />
            </div>

            {/* Bottone registra */}
            <div className="md:col-span-3">
              <button
                type="button"
                onClick={() => submitVendita()}
                disabled={submitting || !selectedVino}
                className={`w-full text-white rounded-xl px-4 py-2.5 font-semibold transition disabled:opacity-40 disabled:cursor-not-allowed shadow-sm ${
                  modalita === "CALICI"
                    ? "bg-rose-600 hover:bg-rose-700"
                    : "bg-violet-700 hover:bg-violet-800"
                }`}
              >
                {submitting ? "Registro..." : `${MODALITA[modalita].icon} Registra ${MODALITA[modalita].label}`}
              </button>
            </div>
          </div>

          {/* Griglia matrice — full width sotto il form */}
          {regLoc === "loc3" && !matriceLoading && myCelleMatrice.length === 0 && (selectedVino?.QTA_LOC3 ?? 0) > 0 && (
            <p className="mt-4 text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2">
              Questo vino risulta in matrice ma non ha celle in griglia: la vendita toglie la bottiglia senza toccare la griglia.
            </p>
          )}
          {regLoc === "loc3" && (matriceLoading || myCelleMatrice.length > 0) && (
            <MatriceCelleVendita
              matriceStato={matriceStato} myCelleMatrice={myCelleMatrice}
              selectedCelle={selectedCelle} matriceLoading={matriceLoading} toggleCella={toggleCella}
            />
          )}

          {/* Note (riga sotto) */}
          <div className="mt-3">
            <input
              type="text"
              value={regNote}
              onChange={(e) => setRegNote(e.target.value)}
              placeholder="Note (opzionali)"
              className="w-full border border-neutral-300 rounded-xl px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-violet-300"
            />
          </div>

          {submitMsg && (
            <p className={`text-sm font-semibold mt-3 ${submitMsg.startsWith("✅") ? "text-emerald-600" : "text-red-600"}`}>
              {submitMsg}
            </p>
          )}
        </div>

        {/* ── STORICO VENDITE ─────────────────────────────── */}
        <div className="bg-white rounded-3xl shadow-xl p-6 border border-neutral-200">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 mb-4">
            <h2 className="text-lg font-bold text-neutral-800">
              Storico vendite
              <span className="text-sm font-normal text-neutral-400 ml-2">
                {movTotal} totali
              </span>
            </h2>
          </div>

          {/* Filtri */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3 mb-4">
            <input
              type="text"
              value={filtroText}
              onChange={(e) => setFiltroText(e.target.value)}
              placeholder="Cerca vino..."
              className="border border-neutral-300 rounded-xl px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-200"
            />

            <input
              type="date"
              value={filtroDataDa}
              onChange={(e) => setFiltroDataDa(e.target.value)}
              className="border border-neutral-300 rounded-xl px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-200"
            />

            <input
              type="date"
              value={filtroDataA}
              onChange={(e) => setFiltroDataA(e.target.value)}
              className="border border-neutral-300 rounded-xl px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-200"
            />

            <div className="flex gap-2">
              <Btn variant="primary" size="md" type="button" onClick={applicaFiltri} className="flex-1">
                Filtra
              </Btn>
              <Btn variant="secondary" size="md" type="button" onClick={resetFiltri}>
                Reset
              </Btn>
            </div>
          </div>

          {/* Tabella vendite */}
          <div className="border border-neutral-200 rounded-2xl overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-neutral-100">
                <tr className="text-xs text-neutral-600 uppercase tracking-wide select-none">
                  <th className="px-3 py-2 text-left cursor-pointer hover:text-amber-700 transition" onClick={() => handleSort("data")}>Data <SortIcon col="data" /></th>
                  <th className="px-3 py-2 text-center cursor-pointer hover:text-amber-700 transition" onClick={() => handleSort("modalita")}>Modalità <SortIcon col="modalita" /></th>
                  <th className="px-3 py-2 text-center cursor-pointer hover:text-amber-700 transition" onClick={() => handleSort("qta")}>Qtà <SortIcon col="qta" /></th>
                  <th className="px-3 py-2 text-left cursor-pointer hover:text-amber-700 transition" onClick={() => handleSort("vino")}>Vino <SortIcon col="vino" /></th>
                  <th className="px-3 py-2 text-left hidden md:table-cell cursor-pointer hover:text-amber-700 transition" onClick={() => handleSort("locazione")}>Locazione <SortIcon col="locazione" /></th>
                  <th className="px-3 py-2 text-left hidden md:table-cell">Note</th>
                  <th className="px-3 py-2 text-left hidden md:table-cell cursor-pointer hover:text-amber-700 transition" onClick={() => handleSort("utente")}>Utente <SortIcon col="utente" /></th>
                  <th className="px-3 py-2 text-center w-16">Azioni</th>
                </tr>
              </thead>
              <tbody>
                {movLoading && movimenti.length === 0 && (
                  <tr>
                    <td colSpan={8} className="px-4 py-8 text-center text-neutral-400">
                      Caricamento...
                    </td>
                  </tr>
                )}

                {!movLoading && movimenti.length === 0 && (
                  <tr>
                    <td colSpan={8} className="px-4 py-8 text-center text-neutral-400">
                      Nessuna vendita trovata.
                    </td>
                  </tr>
                )}

                {movimentiOrdinati.map((m) => {
                  const mod = parseModalita(m.note);
                  const modInfo = mod ? BADGE_TIPI[mod] : null;
                  const isAttivazione = mod === "ATTIVAZIONE";
                  // Rimuovi i tag [BOTTIGLIA] | [CALICI] | [CALICI-RESIDUO] dalla nota visualizzata
                  const notePulita = (m.note || "")
                    .replace(/\[(BOTTIGLIA|CALICI-RESIDUO|CALICI)\]\s*/g, "")
                    .trim();
                  return (
                    <tr key={m.id} className="border-t border-neutral-100 hover:bg-neutral-50 transition">
                      <td className="px-3 py-2.5 text-xs text-neutral-600 whitespace-nowrap">
                        {formatDate(m.data_mov)}
                      </td>
                      <td className="px-3 py-2.5 text-center">
                        {modInfo ? (
                          <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-semibold border ${modInfo.color}`}>
                            {modInfo.icon} {modInfo.label}
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-semibold border bg-violet-100 text-violet-800 border-violet-200">
                            🛒 Vendita
                          </span>
                        )}
                      </td>
                      <td className="px-3 py-2.5 text-center font-bold text-neutral-800">
                        {isAttivazione ? <span className="text-neutral-300">—</span> : m.qta}
                      </td>
                      <td className="px-3 py-2.5">
                        <button
                          type="button"
                          onClick={() => navigate(`/vini/magazzino/${m.vino_id}`)}
                          className="text-left hover:underline"
                        >
                          <span className="inline-flex items-center bg-slate-700 text-white text-[10px] font-bold px-1.5 py-0.5 rounded font-mono mr-1.5">
                            #{m.vino_id}
                          </span>
                          <span className="text-sm text-neutral-800">
                            {m.vino_desc}
                          </span>
                          {m.vino_produttore && (
                            <span className="text-xs text-neutral-400 ml-1">— {m.vino_produttore}</span>
                          )}
                        </button>
                      </td>
                      <td className="px-3 py-2.5 text-xs text-neutral-500 hidden md:table-cell">
                        {m.locazione || "—"}
                      </td>
                      <td className="px-3 py-2.5 text-xs text-neutral-500 hidden md:table-cell max-w-[160px] truncate">
                        {notePulita || "—"}
                      </td>
                      <td className="px-3 py-2.5 text-xs text-neutral-400 hidden md:table-cell">
                        {m.utente || "—"}
                      </td>
                      <td className="px-3 py-2.5 text-center">
                        {mod === "BOTTIGLIA" && (
                          <Tooltip label="Attiva calice da bottiglia residua (es. cliente che lascia bottiglia non finita). Non crea movimento, marca solo la bottiglia come in mescita e ti chiede il prezzo se non è in carta calici.">
                            <button
                              type="button"
                              onClick={() => attivaCaliceDaResiduo(m)}
                              disabled={attivandoCaliceId === m.id}
                              className="inline-flex items-center gap-1 px-2 py-1 rounded-md bg-rose-50 border border-rose-200 text-rose-700 text-[11px] font-semibold hover:bg-rose-100 hover:border-rose-300 transition disabled:opacity-50"
                            >
                              {attivandoCaliceId === m.id ? "…" : "+🥂"}
                            </button>
                          </Tooltip>
                        )}
                        {isAttivazione && (
                          <Tooltip label="Annulla l'attivazione: cancella questo evento dallo storico e chiude la bottiglia in mescita.">
                            <button
                              type="button"
                              onClick={() => annullaAttivazione(m)}
                              disabled={annullandoAttivazioneId === m.id}
                              className="inline-flex items-center gap-1 px-2 py-1 rounded-md bg-neutral-50 border border-neutral-300 text-neutral-700 text-[11px] font-semibold hover:bg-neutral-100 hover:border-neutral-400 transition disabled:opacity-50"
                            >
                              {annullandoAttivazioneId === m.id ? "…" : "↩ Annulla"}
                            </button>
                          </Tooltip>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          {/* Paginazione */}
          {totalPages > 1 && (
            <div className="flex items-center justify-between mt-4">
              <Btn
                variant="secondary"
                size="sm"
                type="button"
                onClick={() => setPage((p) => Math.max(0, p - 1))}
                disabled={page === 0}
              >
                ← Precedente
              </Btn>
              <span className="text-sm text-neutral-500">
                Pagina {page + 1} di {totalPages}
              </span>
              <Btn
                variant="secondary"
                size="sm"
                type="button"
                onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
                disabled={page >= totalPages - 1}
              >
                Successiva →
              </Btn>
            </div>
          )}
        </div>

      </div>

      {/* Modale "Decidi prezzo calice" (sessione 2026-05-11) */}
      {decidiPrezzo && (
        <DecidiPrezzoCalice
          vino={decidiPrezzo.vino}
          defaultPrezzo={decidiPrezzo.defaultPrezzo}
          prezzoIniziale={decidiPrezzo.prezzoIniziale}
          onCancel={() => setDecidiPrezzo(null)}
          onConfirm={async ({ prezzo, nota }) => {
            const soloAtt = decidiPrezzo.soloAttivazione;
            const vino = decidiPrezzo.vino;
            setDecidiPrezzo(null);
            if (soloAtt) {
              // Caso "Attiva calice da bottiglia residua": niente movimento,
              // solo PATCH per attivare la mescita + nuovo prezzo manuale.
              try {
                const extra = {
                  PREZZO_CALICE: prezzo,
                  PREZZO_CALICE_MANUALE: 1,
                };
                if (nota && nota.trim()) {
                  // Concateno la nota motivazione alle NOTE del vino (audit
                  // veloce dal dettaglio scheda). Pattern coerente con i
                  // marker [MOTIV:...] usati nei movimenti vendita.
                  extra.NOTE = `[MOTIV ${new Date().toISOString().slice(0,10)}] ${nota.trim()}`;
                }
                await patchAttivaCalice(vino.id, extra);
                setSubmitMsg(`✅ 🥂 ${vino.DESCRIZIONE} attivato per calici a € ${prezzo.toFixed(2)}.`);
                setTimeout(() => setSubmitMsg(""), 5000);
              } catch (err) {
                setSubmitMsg(`❌ ${err.message}`);
                setTimeout(() => setSubmitMsg(""), 5000);
              }
              return;
            }
            // Caso normale: vendita al calice di un vino NON ancora al calice →
            // registrazione + apertura mescita, nel hook condiviso.
            await confermaPrezzoCalice({ prezzo, nota });
          }}
        />
      )}
    </div>
  );
}


// ─────────────────────────────────────────────────────────────
// CLASSIFICA VENDITE PER UTENTE (2026-12-05)
// Per ciascun utente, nel periodo scelto (GET /vini/magazzino/vendite-per-utente):
// bottiglie vendute intere e bottiglie aperte al calice, due numeri SEPARATI e
// mai sommati (Marco 2026-12-05). L'ordine è sulle bottiglie intere. Conta chi
// ha registrato il movimento in TRGB.
// ─────────────────────────────────────────────────────────────
const PERIODI_CLASSIFICA = [
  { key: "oggi", label: "Oggi" },
  { key: "settimana", label: "Settimana" },
  { key: "mese", label: "Mese" },
  { key: "date", label: "Date…" },
];
const MEDAGLIE = ["🥇", "🥈", "🥉"];

function isoLocale(d) {
  const p = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}

function rangePeriodo(key) {
  const oggi = new Date();
  if (key === "oggi") return [isoLocale(oggi), isoLocale(oggi)];
  if (key === "settimana") {
    const lun = new Date(oggi);
    lun.setDate(oggi.getDate() - ((oggi.getDay() + 6) % 7)); // da lunedì
    return [isoLocale(lun), isoLocale(oggi)];
  }
  return [isoLocale(new Date(oggi.getFullYear(), oggi.getMonth(), 1)), isoLocale(oggi)];
}

function ClassificaVendite({ refreshKey }) {
  const [periodo, setPeriodo] = useState("mese");
  const [dal, setDal] = useState("");
  const [al, setAl] = useState("");
  const [dati, setDati] = useState(null);
  const [errore, setErrore] = useState("");

  useEffect(() => {
    const [da, a] = periodo === "date" ? [dal, al] : rangePeriodo(periodo);
    if (periodo === "date" && !da) { setDati(null); return; }
    const params = new URLSearchParams();
    if (da) params.set("data_da", da);
    if (a) params.set("data_a", a);
    let vivo = true;
    (async () => {
      try {
        const res = await apiFetch(`${API_BASE}/vini/magazzino/vendite-per-utente?${params}`);
        if (!res.ok) throw new Error(`Errore ${res.status}`);
        const json = await res.json();
        if (vivo) { setDati(json); setErrore(""); }
      } catch (e) {
        if (vivo) setErrore(e.message || "Classifica non disponibile");
      }
    })();
    return () => { vivo = false; };
  }, [periodo, dal, al, refreshKey]);

  const items = dati?.items || [];
  const max = items.length ? Math.max(...items.map(i => Math.max(i.bottiglie || 0, i.al_calice || 0)), 1) : 1;
  const larghezza = (n) => (n > 0 ? `${Math.max(3, Math.round((n / max) * 100))}%` : "0%");
  const euro = (v) => Number(v || 0).toLocaleString("it-IT", { maximumFractionDigits: 0 });

  return (
    <div className="bg-white rounded-3xl shadow-xl p-6 border border-neutral-200">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <h2 className="text-lg font-bold text-neutral-800">🏆 Classifica</h2>
        <div className="flex flex-wrap items-center gap-2">
          {PERIODI_CLASSIFICA.map(p => (
            <button
              key={p.key}
              type="button"
              onClick={() => setPeriodo(p.key)}
              className={`min-h-[44px] px-4 rounded-xl border text-sm font-semibold transition ${
                periodo === p.key
                  ? "bg-violet-600 border-violet-600 text-white"
                  : "bg-white border-neutral-300 text-neutral-700 hover:bg-violet-50"
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {periodo === "date" && (
        <div className="flex flex-wrap items-center gap-2 mb-4 text-sm text-neutral-700">
          <span>dal</span>
          <input type="date" value={dal} onChange={e => setDal(e.target.value)}
            className="min-h-[44px] border border-neutral-300 rounded-xl px-3" />
          <span>al</span>
          <input type="date" value={al} onChange={e => setAl(e.target.value)}
            className="min-h-[44px] border border-neutral-300 rounded-xl px-3" />
        </div>
      )}

      {errore && <p className="text-sm text-red-600">{errore}</p>}
      {!errore && periodo === "date" && !dal && (
        <p className="text-sm text-neutral-500">Scegli la data di inizio.</p>
      )}
      {!errore && dati && items.length === 0 && (
        <p className="text-sm text-neutral-500">Nessuna vendita registrata nel periodo.</p>
      )}

      {!errore && items.length > 0 && (
        <>
          <ul className="space-y-2">
            {items.map((i, idx) => (
              <li key={i.utente} className="flex items-start gap-3 min-h-[44px]">
                <span className="w-8 text-center text-xl shrink-0">
                  {MEDAGLIE[idx] || <span className="text-sm text-neutral-400">{idx + 1}</span>}
                </span>
                <div className="flex-1 min-w-0">
                  <p className="font-semibold text-neutral-800 truncate">{i.utente}</p>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="w-24 shrink-0 text-xs text-neutral-600">🍾 Bottiglie</span>
                    <div className="flex-1 h-2 rounded-full bg-violet-50 overflow-hidden">
                      <div className="h-full rounded-full bg-violet-500" style={{ width: larghezza(i.bottiglie) }} />
                    </div>
                    <span className="w-10 text-right text-lg font-bold text-neutral-900">{i.bottiglie}</span>
                  </div>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="w-24 shrink-0 text-xs text-neutral-600">🥂 Al calice</span>
                    <div className="flex-1 h-2 rounded-full bg-rose-50 overflow-hidden">
                      <div className="h-full rounded-full bg-rose-400" style={{ width: larghezza(i.al_calice) }} />
                    </div>
                    <span className="w-10 text-right text-lg font-bold text-neutral-900">{i.al_calice}</span>
                  </div>
                  <p className="text-xs text-neutral-500 mt-1">Bottiglie: € {euro(i.valore)}</p>
                </div>
              </li>
            ))}
          </ul>
          <p className="text-xs text-neutral-500 mt-4 pt-3 border-t border-neutral-100">
            Totale: {dati.totale_bottiglie} bottiglie (€ {euro(dati.totale_valore)}) · {dati.totale_al_calice ?? 0} aperte al calice.
            Classifica sulle bottiglie intere; «al calice» sono le bottiglie aperte per la mescita, non i calici serviti.
            Conta chi ha registrato il movimento.
          </p>
        </>
      )}
    </div>
  );
}


// ─────────────────────────────────────────────────────────────
// KPI TILE
// ─────────────────────────────────────────────────────────────
function KpiTile({ label, value, unit, color = "neutral" }) {
  const palettes = {
    violet: "bg-violet-50 border-violet-200 text-violet-900",
    amber:  "bg-amber-50 border-amber-200 text-amber-900",
    emerald: "bg-emerald-50 border-emerald-200 text-emerald-900",
    rose:   "bg-rose-50 border-rose-200 text-rose-900",
    neutral: "bg-neutral-50 border-neutral-200 text-neutral-800",
  };

  return (
    <div className={`rounded-2xl border p-4 shadow-sm ${palettes[color] || palettes.neutral}`}>
      <p className="text-xs font-semibold uppercase tracking-wide opacity-70">{label}</p>
      <p className="text-2xl font-bold mt-1">
        {value ?? "—"}
        {unit && <span className="text-sm font-normal ml-1 opacity-60">{unit}</span>}
      </p>
    </div>
  );
}
