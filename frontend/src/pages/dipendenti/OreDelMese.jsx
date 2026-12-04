// @version: v1.0 — Ore del mese: griglia dipendenti × giorni, correzioni, export PDF/Excel che ufficializza (2026-12-04)
// Modulo: dipendenti (sotto-modulo turni) — [core]
//
// A cosa serve: sistemare le ore lavorate del mese e mandarle allo studio paghe.
// - La griglia parte dai turni veri (pausa già tolta dal backend).
// - Tocco una cella → correggo entrata/uscita, segno un turno non fatto, ne aggiungo
//   uno, metto un'assenza. Finché il mese è in bozza i turni veri non cambiano.
// - PDF / Excel: l'export rende il mese UFFICIALE e porta le correzioni sui turni veri.
//   Da lì in poi ogni correzione va subito sul turno vero.
// Backend: /turni/ore-mese/ (turni_ore_mese_router.py). Solo admin.

import React, { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { API_BASE, apiFetch } from "../../config/api";
import DipendentiNav from "./DipendentiNav";
import { Btn, Modal } from "../../components/ui";

const MESI = [
  "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno",
  "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre",
];
const ASSENZE = [
  { tipo: "", label: "Nessuna" },
  { tipo: "FERIE", label: "Ferie", sigla: "F" },
  { tipo: "MALATTIA", label: "Malattia", sigla: "M" },
  { tipo: "PERMESSO", label: "Permesso", sigla: "P" },
];
const SIGLA = { FERIE: "F", MALATTIA: "M", PERMESSO: "P" };
const NOME_SERVIZIO = { PRANZO: "Pranzo", CENA: "Cena" };

function fmtOre(v) {
  if (!v) return "";
  return String(Math.round(v * 100) / 100).replace(".", ",");
}

function meseScorso() {
  const d = new Date();
  const m = d.getMonth(); // 0-based = mese scorso in 1-based
  return m === 0 ? { anno: d.getFullYear() - 1, mese: 12 } : { anno: d.getFullYear(), mese: m };
}

function shiftMese({ anno, mese }, delta) {
  const idx = anno * 12 + (mese - 1) + delta;
  return { anno: Math.floor(idx / 12), mese: (idx % 12) + 1 };
}

function dataIt(iso) {
  const [a, m, g] = iso.split("-");
  return `${g}/${m}/${a}`;
}

function descriviRighe(righe) {
  const fatte = (righe || []).filter((r) => r.lavorato);
  if (!fatte.length) return "nessun turno";
  return fatte
    .map((r) => `${(NOME_SERVIZIO[r.servizio] || r.servizio).toLowerCase()} ${r.ora_inizio}–${r.ora_fine}`)
    .join(", ");
}

async function leggiErrore(res) {
  try {
    const j = await res.json();
    return j?.detail || `Errore ${res.status}`;
  } catch {
    return `Errore ${res.status}`;
  }
}

export default function OreDelMese() {
  const navigate = useNavigate();
  const [periodo, setPeriodo] = useState(() => {
    try {
      const salvato = JSON.parse(sessionStorage.getItem("ore_mese_periodo") || "null");
      if (salvato?.anno && salvato?.mese) return salvato;
    } catch { /* niente */ }
    return meseScorso();
  });
  const [dati, setDati] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [repartoId, setRepartoId] = useState("");
  const [aperta, setAperta] = useState(null);       // { dip, giorno }
  const [chiedeExport, setChiedeExport] = useState(null); // "pdf" | "xlsx"
  const [esportando, setEsportando] = useState(null);
  const [toast, setToast] = useState(null);

  useEffect(() => {
    sessionStorage.setItem("ore_mese_periodo", JSON.stringify(periodo));
  }, [periodo]);

  useEffect(() => {
    if (!toast) return undefined;
    const t = setTimeout(() => setToast(null), 5000);
    return () => clearTimeout(t);
  }, [toast]);

  const carica = useCallback(async () => {
    setLoading(true); setError(null);
    try {
      const res = await apiFetch(`${API_BASE}/turni/ore-mese/?anno=${periodo.anno}&mese=${periodo.mese}`);
      if (!res.ok) throw new Error(await leggiErrore(res));
      setDati(await res.json());
    } catch (e) {
      setError(e.message || "Errore nel caricamento");
      setDati(null);
    } finally {
      setLoading(false);
    }
  }, [periodo]);

  useEffect(() => { carica(); }, [carica]);

  const gruppi = useMemo(() => {
    const tutti = (dati?.dipendenti || []).filter(
      (d) => !repartoId || String(d.reparto_id) === String(repartoId),
    );
    // Chi non ha niente nel mese e non è attivo non arriva dal backend; gli attivi
    // senza turni restano in fondo al loro gruppo così si può aggiungere una giornata.
    return [
      { titolo: "Fissi", righe: tutti.filter((d) => !d.a_chiamata) },
      { titolo: "A chiamata", righe: tutti.filter((d) => d.a_chiamata) },
    ].filter((g) => g.righe.length);
  }, [dati, repartoId]);

  const ufficiale = !!dati?.stato?.ufficiale;
  const bozze = dati?.correzioni_in_bozza || 0;

  async function esporta(formato) {
    setChiedeExport(null);
    setEsportando(formato);
    try {
      const res = await apiFetch(
        `${API_BASE}/turni/ore-mese/esporta?anno=${periodo.anno}&mese=${periodo.mese}&formato=${formato}`,
        { method: "POST" },
      );
      if (!res.ok) throw new Error(await leggiErrore(res));
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `ore_${periodo.anno}-${String(periodo.mese).padStart(2, "0")}.${formato}`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
      setToast({ ok: true, testo: `${formato === "pdf" ? "PDF" : "Excel"} scaricato` });
      await carica();
    } catch (e) {
      setToast({ ok: false, testo: e.message || "Export non riuscito" });
    } finally {
      setEsportando(null);
    }
  }

  function chiediExport(formato) {
    if (ufficiale) esporta(formato);
    else setChiedeExport(formato);
  }

  const giorni = dati?.giorni || [];

  return (
    <div className="min-h-screen bg-brand-cream">
      <DipendentiNav current="turni" />
      <div className="p-4 sm:p-6">
        <div className="max-w-[1800px] mx-auto">
          {/* HEADER: mese · viste · export */}
          <div className="flex items-center gap-2 flex-wrap mb-3">
            <div className="flex items-center gap-2 flex-shrink-0">
              <button onClick={() => setPeriodo((p) => shiftMese(p, -1))}
                className="min-h-[44px] px-3 bg-white border border-neutral-300 rounded-lg hover:bg-neutral-50"
                title="Mese precedente">◀</button>
              <div className="min-h-[44px] px-3 flex items-center bg-white border border-neutral-300 rounded-lg text-sm">
                <span className="text-neutral-900 font-medium">{MESI[periodo.mese - 1]} {periodo.anno}</span>
              </div>
              <button onClick={() => setPeriodo((p) => shiftMese(p, 1))}
                className="min-h-[44px] px-3 bg-white border border-neutral-300 rounded-lg hover:bg-neutral-50"
                title="Mese successivo">▶</button>
              {(dati?.reparti || []).length > 1 && (
                <select value={repartoId} onChange={(e) => setRepartoId(e.target.value)}
                  className="min-h-[44px] px-2 bg-white border border-neutral-300 rounded-lg text-sm">
                  <option value="">Tutti i reparti</option>
                  {dati.reparti.map((r) => <option key={r.id} value={r.id}>{r.nome}</option>)}
                </select>
              )}
            </div>

            <div className="flex-1 flex justify-center min-w-[260px]">
              <div className="inline-flex bg-neutral-200 rounded-lg p-1 gap-1">
                {[
                  ["Settimana", "/dipendenti/turni"],
                  ["Mese", "/dipendenti/turni/mese"],
                  ["Per dipendente", "/dipendenti/turni/dipendente"],
                ].map(([label, path]) => (
                  <button key={path} onClick={() => navigate(path)}
                    className="min-h-[38px] px-4 rounded-md text-sm font-medium text-neutral-600 hover:text-neutral-900 hover:bg-white/60">
                    {label}
                  </button>
                ))}
                <button className="min-h-[38px] px-4 rounded-md text-sm font-medium bg-white text-neutral-900 shadow-sm cursor-default">
                  Ore del mese
                </button>
              </div>
            </div>

            <div className="flex items-center gap-2 flex-shrink-0">
              <Btn variant="secondary" size="md" onClick={() => chiediExport("pdf")}
                disabled={!dati} loading={esportando === "pdf"}>📄 PDF</Btn>
              <Btn variant="secondary" size="md" onClick={() => chiediExport("xlsx")}
                disabled={!dati} loading={esportando === "xlsx"}>📊 Excel</Btn>
            </div>
          </div>

          {/* STATO DEL MESE */}
          {dati && (
            <div className={`mb-3 px-3 py-2 rounded-lg text-sm border ${
              ufficiale ? "bg-emerald-50 border-emerald-200 text-emerald-900"
                        : "bg-amber-50 border-amber-200 text-amber-900"}`}>
              {ufficiale ? (
                <>✅ <b>Mese ufficiale</b> dal {dataIt(dati.stato.ufficiale_il.slice(0, 10))}
                  {dati.stato.ufficiale_da ? ` (${dati.stato.ufficiale_da})` : ""}. Ogni correzione cambia subito il turno vero.</>
              ) : (
                <>✏️ <b>Bozza</b>{bozze ? ` — ${bozze} ${bozze === 1 ? "correzione" : "correzioni"}` : ""}.
                  {" "}I turni veri non cambiano finché non esporti: l'export rende il mese ufficiale.</>
              )}
            </div>
          )}

          {error && <div className="mb-3 p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg">{error}</div>}
          {loading && !dati && <div className="text-center py-10 text-neutral-500">Caricamento…</div>}

          {dati && (
            <div className="bg-white rounded-xl shadow overflow-x-auto">
              <table className="border-collapse text-xs w-full">
                <thead>
                  <tr>
                    <th className="sticky left-0 z-10 bg-neutral-100 border border-neutral-200 text-left px-2 py-2 min-w-[150px]">
                      Dipendente
                    </th>
                    {giorni.map((g) => (
                      <th key={g.data}
                        title={g.nome_festivo || (g.chiuso ? "Chiuso" : g.nome)}
                        className={`border border-neutral-200 px-0 py-1 min-w-[34px] font-normal ${
                          g.domenica || g.festivo ? "bg-neutral-200 text-neutral-900"
                            : g.chiuso ? "bg-neutral-50 text-neutral-400" : "bg-neutral-100 text-neutral-600"}`}>
                        <div>{g.sigla}</div><div className="font-semibold">{g.giorno}</div>
                      </th>
                    ))}
                    {["Giorni", "Ore", "Dom. fest.", "F / M / P"].map((t) => (
                      <th key={t} className="border border-neutral-200 bg-neutral-100 px-2 py-2 min-w-[56px] whitespace-nowrap">{t}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {gruppi.map((gr) => (
                    <React.Fragment key={gr.titolo}>
                      <tr>
                        <td colSpan={giorni.length + 5}
                          className="sticky left-0 bg-brand-cream border border-neutral-200 px-2 py-1 font-semibold text-neutral-700">
                          {gr.titolo}
                        </td>
                      </tr>
                      {gr.righe.map((d) => (
                        <tr key={d.id}>
                          <td className="sticky left-0 z-10 bg-white border border-neutral-200 px-2 py-1 whitespace-nowrap">
                            <div className="font-medium text-neutral-900">{d.cognome} {d.nome}</div>
                            <div className="text-[10px] text-neutral-500">{d.tipo}{d.reparto ? ` · ${d.reparto}` : ""}</div>
                          </td>
                          {giorni.map((g) => {
                            const c = d.celle[g.data];
                            const sig = c?.assenza ? SIGLA[c.assenza] : "";
                            const ore = c ? fmtOre(c.ore) : "";
                            let bg = "";
                            if (c?.bozza) bg = "bg-amber-200";
                            else if (c?.corretta) bg = "bg-amber-50";
                            else if (c?.assenza) bg = "bg-sky-100";
                            else if (g.domenica || g.festivo) bg = "bg-neutral-100";
                            else if (g.chiuso) bg = "bg-neutral-50";
                            return (
                              <td key={g.data} className={`border border-neutral-200 p-0 ${bg}`}>
                                <button
                                  onClick={() => setAperta({ dip: d, giorno: g })}
                                  title={c?.corretta ? "Corretta a mano" : undefined}
                                  className="w-full min-h-[40px] px-0.5 text-center hover:bg-brand-blue/10 focus:outline-none focus:ring-2 focus:ring-brand-blue">
                                  {sig && <span className="font-bold text-sky-900">{sig}{ore ? " " : ""}</span>}
                                  <span className="text-neutral-900">{ore}</span>
                                </button>
                              </td>
                            );
                          })}
                          <td className="border border-neutral-200 text-center px-2">{d.totali.giorni || ""}</td>
                          <td className="border border-neutral-200 text-center px-2 font-bold">{fmtOre(d.totali.ore)}</td>
                          <td className="border border-neutral-200 text-center px-2">{fmtOre(d.totali.ore_festive)}</td>
                          <td className="border border-neutral-200 text-center px-2 whitespace-nowrap">
                            {(d.totali.ferie || d.totali.malattia || d.totali.permesso)
                              ? `${d.totali.ferie} / ${d.totali.malattia} / ${d.totali.permesso}` : ""}
                          </td>
                        </tr>
                      ))}
                    </React.Fragment>
                  ))}
                  {!gruppi.length && (
                    <tr><td colSpan={giorni.length + 5} className="p-6 text-center text-neutral-500">
                      Nessun dipendente con turni in questo mese.
                    </td></tr>
                  )}
                </tbody>
              </table>
            </div>
          )}

          {dati && (
            <div className="mt-3 flex flex-wrap gap-x-5 gap-y-1 text-xs text-neutral-600">
              <span><span className="inline-block w-3 h-3 rounded-sm bg-amber-200 align-middle mr-1" />Corretta, in bozza</span>
              <span><span className="inline-block w-3 h-3 rounded-sm bg-amber-50 border border-amber-200 align-middle mr-1" />Corretta, già sul turno vero</span>
              <span><span className="inline-block w-3 h-3 rounded-sm bg-sky-100 align-middle mr-1" />Ferie (F), malattia (M), permesso (P)</span>
              <span><span className="inline-block w-3 h-3 rounded-sm bg-neutral-200 align-middle mr-1" />Domenica o festivo</span>
              <span>Ore nette: pausa pasto già tolta. 7,5 = 7 ore e 30 minuti.</span>
            </div>
          )}
        </div>
      </div>

      {aperta && (
        <SchedaCella
          dip={aperta.dip}
          giorno={aperta.giorno}
          ufficiale={ufficiale}
          onClose={() => setAperta(null)}
          onFatto={async (testo) => { setAperta(null); setToast({ ok: true, testo }); await carica(); }}
        />
      )}

      <Modal open={!!chiedeExport} onClose={() => setChiedeExport(null)} tone="amber" size="md"
        title={`Esportare ${dati?.titolo || ""}?`}
        subtitle="L'export rende il mese ufficiale"
        footer={<>
          <Btn variant="secondary" onClick={() => setChiedeExport(null)}>Annulla</Btn>
          <Btn onClick={() => esporta(chiedeExport)}>Esporta e rendi ufficiale</Btn>
        </>}>
        <div className="p-5 text-sm text-neutral-800 space-y-2">
          <p>
            {bozze
              ? <>Le <b>{bozze}</b> {bozze === 1 ? "correzione in bozza va" : "correzioni in bozza vanno"} sui turni veri: foglio settimana e costi del personale vedranno le ore corrette.</>
              : <>Non ci sono correzioni in bozza: i turni restano come sono.</>}
          </p>
          <p>Da qui in poi ogni correzione fatta in questa schermata cambia subito il turno vero. «Torna al programmato» resta disponibile cella per cella.</p>
        </div>
      </Modal>

      {toast && (
        <div className={`fixed bottom-5 left-1/2 -translate-x-1/2 z-50 px-4 py-3 rounded-xl shadow-lg text-sm ${
          toast.ok ? "bg-brand-ink text-white" : "bg-red-600 text-white"}`}>
          {toast.testo}
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Scheda di una cella (dipendente × giorno)
// ---------------------------------------------------------------------------
function SchedaCella({ dip, giorno, ufficiale, onClose, onFatto }) {
  const cella = dip.celle[giorno.data] || null;
  const [righe, setRighe] = useState(() =>
    (cella?.righe || []).map((r) => ({
      turno_id: r.turno_id ?? null, servizio: r.servizio,
      ora_inizio: r.ora_inizio || "", ora_fine: r.ora_fine || "",
      lavorato: !!r.lavorato,
    })),
  );
  const [assenza, setAssenza] = useState(cella?.assenza || "");
  const [note, setNote] = useState(cella?.note || "");
  const [salvando, setSalvando] = useState(false);
  const [errore, setErrore] = useState(null);

  const cambia = (i, campo, valore) =>
    setRighe((rs) => rs.map((r, k) => (k === i ? { ...r, [campo]: valore } : r)));
  const aggiungi = (servizio) =>
    setRighe((rs) => [...rs, { turno_id: null, servizio, ora_inizio: "", ora_fine: "", lavorato: true }]);
  const togli = (i) => setRighe((rs) => rs.filter((_, k) => k !== i));

  async function salva() {
    setErrore(null);
    for (const r of righe) {
      if (r.lavorato && (!/^\d{1,2}:\d{2}$/.test(r.ora_inizio.trim()) || !/^\d{1,2}:\d{2}$/.test(r.ora_fine.trim()))) {
        setErrore("Scrivi entrata e uscita come 18:00");
        return;
      }
    }
    setSalvando(true);
    try {
      const res = await apiFetch(`${API_BASE}/turni/ore-mese/cella`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          dipendente_id: dip.id, data: giorno.data, assenza_tipo: assenza || null, note: note || null,
          righe: righe.map((r) => ({
            ...r,
            // un turno non fatto può avere gli orari vuoti: tengo quelli che aveva
            ora_inizio: r.ora_inizio.trim() || "00:00",
            ora_fine: r.ora_fine.trim() || "00:00",
          })),
        }),
      });
      if (!res.ok) throw new Error(await leggiErrore(res));
      const j = await res.json();
      await onFatto(j.applicata ? "Salvato: turno vero aggiornato" : "Correzione salvata in bozza");
    } catch (e) {
      setErrore(e.message || "Salvataggio non riuscito");
    } finally {
      setSalvando(false);
    }
  }

  async function tornaAlProgrammato() {
    setSalvando(true); setErrore(null);
    try {
      const res = await apiFetch(
        `${API_BASE}/turni/ore-mese/cella?dipendente_id=${dip.id}&data=${giorno.data}`,
        { method: "DELETE" },
      );
      if (!res.ok) throw new Error(await leggiErrore(res));
      await onFatto("Tornata al programmato");
    } catch (e) {
      setErrore(e.message || "Operazione non riuscita");
    } finally {
      setSalvando(false);
    }
  }

  const programmato = cella?.corretta ? cella.programmato : null;

  return (
    <Modal open onClose={onClose} size="md"
      title={`${dip.cognome} ${dip.nome}`}
      subtitle={`${giorno.nome} ${dataIt(giorno.data)}${giorno.nome_festivo ? ` · ${giorno.nome_festivo}` : ""}${giorno.chiuso ? " · chiuso" : ""}`}
      footerAlign="between"
      footer={<>
        <div>
          {cella?.corretta && (
            <Btn variant="ghost" onClick={tornaAlProgrammato} disabled={salvando}>↩ Torna al programmato</Btn>
          )}
        </div>
        <div className="flex gap-2">
          <Btn variant="secondary" onClick={onClose} disabled={salvando}>Annulla</Btn>
          <Btn onClick={salva} loading={salvando}>Salva</Btn>
        </div>
      </>}>
      <div className="p-5 space-y-4 text-sm">
        {programmato && (
          <div className="text-neutral-600">
            In programma: {descriviRighe(programmato)}
            {cella.programmato_assenza ? ` · ${cella.programmato_assenza.toLowerCase()}` : ""}
          </div>
        )}
        {cella && (
          <div className="text-neutral-600">
            Adesso: <b className="text-neutral-900">{fmtOre(cella.ore) || "0"} ore nette</b>
            {cella.pausa_min ? ` (pausa di ${cella.pausa_min} min già tolta)` : ""}
          </div>
        )}

        <div className="space-y-2">
          {righe.map((r, i) => (
            <div key={i} className="flex items-center gap-2 flex-wrap">
              <span className="w-14 font-medium text-neutral-800">{NOME_SERVIZIO[r.servizio] || r.servizio}</span>
              <input type="text" inputMode="numeric" placeholder="18:00" value={r.ora_inizio}
                disabled={!r.lavorato}
                onChange={(e) => cambia(i, "ora_inizio", e.target.value)}
                className="w-20 min-h-[44px] px-2 border border-neutral-300 rounded-lg text-center disabled:bg-neutral-100 disabled:text-neutral-400"
                aria-label="Entrata" />
              <span className="text-neutral-400">–</span>
              <input type="text" inputMode="numeric" placeholder="23:30" value={r.ora_fine}
                disabled={!r.lavorato}
                onChange={(e) => cambia(i, "ora_fine", e.target.value)}
                className="w-20 min-h-[44px] px-2 border border-neutral-300 rounded-lg text-center disabled:bg-neutral-100 disabled:text-neutral-400"
                aria-label="Uscita" />
              {r.turno_id ? (
                <label className="flex items-center gap-2 min-h-[44px] px-1 text-neutral-700">
                  <input type="checkbox" checked={r.lavorato} className="w-5 h-5"
                    onChange={(e) => cambia(i, "lavorato", e.target.checked)} />
                  fatto
                </label>
              ) : (
                <button onClick={() => togli(i)} className="min-h-[44px] px-2 text-red-600" title="Togli questo turno">✕</button>
              )}
            </div>
          ))}
          {!righe.length && <div className="text-neutral-500">Nessun turno in questo giorno.</div>}
          <div className="flex gap-2 pt-1">
            <Btn variant="secondary" size="sm" onClick={() => aggiungi("PRANZO")}>+ Pranzo</Btn>
            <Btn variant="secondary" size="sm" onClick={() => aggiungi("CENA")}>+ Cena</Btn>
          </div>
        </div>

        <div>
          <div className="text-neutral-600 mb-1">Assenza</div>
          <div className="flex gap-2 flex-wrap">
            {ASSENZE.map((a) => (
              <button key={a.tipo || "nessuna"} onClick={() => setAssenza(a.tipo)}
                className={`min-h-[44px] px-3 rounded-lg border text-sm ${
                  assenza === a.tipo ? "bg-brand-blue text-white border-brand-blue"
                                     : "bg-white text-neutral-700 border-neutral-300 hover:bg-neutral-50"}`}>
                {a.label}
              </button>
            ))}
          </div>
          {(assenza === "FERIE" || assenza === "MALATTIA") && (
            <div className="mt-1 text-xs text-neutral-500">Con ferie o malattia la giornata vale 0 ore, anche se c'è un turno segnato.</div>
          )}
        </div>

        <div>
          <div className="text-neutral-600 mb-1">Nota (esce nel PDF e nell'Excel)</div>
          <input type="text" value={note} onChange={(e) => setNote(e.target.value)}
            className="w-full min-h-[44px] px-3 border border-neutral-300 rounded-lg" />
        </div>

        {ufficiale && (
          <div className="text-xs text-emerald-800 bg-emerald-50 border border-emerald-200 rounded-lg px-3 py-2">
            Il mese è ufficiale: salvando cambi subito il turno vero.
          </div>
        )}
        {errore && <div className="text-sm text-red-700 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{errore}</div>}
      </div>
    </Modal>
  );
}
