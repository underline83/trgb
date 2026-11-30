// @version: v1.0-statistiche-canali (2026-11-30, mig 261)
// Modulo: statistiche (aggregatore read-only) — prenotazioni (modulo prenotazioni) + visite (modulo sito)
// Da dove arrivano le prenotazioni: noi (telefono, WhatsApp, email, TheFork Manager), walk-in,
// TheFork e portali, sito (widget TheFork fino al 31/12/2026, widget TRGB per provenienza).
// Coperti, annullate e no-show per canale, contro lo stesso periodo dell'anno prima; sotto il sito
// per provenienza: visitatori → aprono «Prenota» → prenotano col widget TRGB.
// Fonte: GET /statistiche/canali/?dal=&al= (solo admin). Marco 2026-11-29: «registriamo cosa arriva da instagram».
import React, { useEffect, useMemo, useState } from "react";
import { API_BASE, apiFetch } from "../../config/api";
import StatisticheNav from "./StatisticheNav";
import TrgbLoader from "../../components/TrgbLoader";
import { EmptyState } from "../../components/ui";

const COLORI = { noi: "#2E7BE8", walkin: "#2EB872", thefork: "#E8402B", sito: "#F2B33D", altro: "#9ca3af" };
const fmt = (n) => (n != null ? Number(n).toLocaleString("it-IT") : "—");
const pct = (n) => (n != null ? `${Number(n).toLocaleString("it-IT", { maximumFractionDigits: 1 })}%` : "—");
const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const dataIt = (s) => (s ? new Date(`${s}T12:00:00`).toLocaleDateString("it-IT") : "");

function periodi() {
  const oggi = new Date();
  const y = oggi.getFullYear(), m = oggi.getMonth();
  return [
    { key: "mese", label: "Questo mese", dal: iso(new Date(y, m, 1)), al: iso(oggi) },
    { key: "scorso", label: "Mese scorso", dal: iso(new Date(y, m - 1, 1)), al: iso(new Date(y, m, 0)) },
    { key: "anno", label: "Anno in corso", dal: iso(new Date(y, 0, 1)), al: iso(oggi) },
    { key: "12mesi", label: "Ultimi 12 mesi", dal: iso(new Date(y - 1, m, oggi.getDate() + 1)), al: iso(oggi) },
  ];
}

function Delta({ ora, prima }) {
  if (!prima) return <span className="text-[11px] text-neutral-400">anno prima: —</span>;
  const p = ((ora - prima) / prima) * 100;
  return (
    <span className={`text-[11px] font-medium ${p >= 0 ? "text-brand-green" : "text-brand-red"}`}>
      {p >= 0 ? "+" : ""}{p.toFixed(0)}% <span className="text-neutral-400 font-normal">({fmt(prima)} l'anno prima)</span>
    </span>
  );
}

function Kpi({ label, valore, prima, nota }) {
  return (
    <div className="bg-white rounded-2xl shadow p-4 border border-rose-100">
      <div className="text-xs text-neutral-500">{label}</div>
      <div className="text-2xl font-bold text-neutral-800 mt-1">{fmt(valore)}</div>
      {prima !== undefined && <Delta ora={valore} prima={prima} />}
      {nota && <div className="text-[11px] text-neutral-400 mt-1">{nota}</div>}
    </div>
  );
}

function RigaCanale({ r, colore, sotto = false }) {
  return (
    <tr className={sotto ? "text-neutral-600" : "font-medium text-neutral-800 border-t border-neutral-100"}>
      <td className={`py-2 pr-3 ${sotto ? "pl-7 text-[13px]" : ""}`}>
        {!sotto && <span className="inline-block w-2.5 h-2.5 rounded-full mr-2 align-middle" style={{ background: colore }} />}
        {r.nome}
      </td>
      <td className="py-2 px-2 text-right tabular-nums">{fmt(r.prenotazioni)}</td>
      <td className="py-2 px-2 text-right tabular-nums">{fmt(r.coperti)}</td>
      <td className="py-2 px-2 text-right tabular-nums">{sotto ? "" : pct(r.quota_coperti_pct)}</td>
      <td className="py-2 px-2 text-right tabular-nums">{pct(r.annullate_pct)}</td>
      <td className="py-2 px-2 text-right tabular-nums">{pct(r.no_show_pct)}</td>
      <td className="py-2 pl-2 text-right"><Delta ora={r.coperti} prima={r.coperti_prima} /></td>
    </tr>
  );
}

export default function StatisticheCanali() {
  const PERIODI = useMemo(periodi, []);
  const [periodo, setPeriodo] = useState({ ...PERIODI[0] });
  const [dati, setDati] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errore, setErrore] = useState(null);
  const [aperti, setAperti] = useState({});

  useEffect(() => {
    let vivo = true;
    (async () => {
      setLoading(true);
      setErrore(null);
      try {
        const res = await apiFetch(`${API_BASE}/statistiche/canali/?dal=${periodo.dal}&al=${periodo.al}`);
        if (!res.ok) {
          const j = await res.json().catch(() => ({}));
          throw new Error(res.status === 403 ? "Riservato agli admin" : j.detail || `Errore ${res.status}`);
        }
        const j = await res.json();
        if (vivo) setDati(j);
      } catch (e) {
        if (vivo) setErrore(e.message);
      } finally {
        if (vivo) setLoading(false);
      }
    })();
    return () => { vivo = false; };
  }, [periodo.dal, periodo.al]);

  const t = dati?.totali;
  const gruppi = dati?.gruppi || [];
  const prov = dati?.provenienze || [];

  return (
    <div className="min-h-screen bg-brand-cream p-6 font-sans">
      <StatisticheNav current="canali" />
      <div className="max-w-6xl mx-auto mt-4 space-y-6">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h1 className="text-3xl font-bold text-rose-900 tracking-wide font-playfair">Canali</h1>
            <p className="text-neutral-600 text-sm mt-1">
              Da dove arrivano le prenotazioni.
              {dati?.periodo && (
                <span className="text-neutral-400"> Dal {dataIt(dati.periodo.dal)} al {dataIt(dati.periodo.al)}, contro lo stesso periodo dell'anno prima.</span>
              )}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-1 bg-white rounded-xl shadow p-1">
            {PERIODI.map((p) => (
              <button key={p.key} onClick={() => setPeriodo({ ...p })}
                className={`min-h-[44px] px-3 rounded-lg text-sm font-medium ${periodo.key === p.key ? "bg-rose-100 text-rose-900" : "text-neutral-600 hover:bg-neutral-50"}`}>
                {p.label}
              </button>
            ))}
            <span className="flex items-center gap-1 px-2 text-sm text-neutral-600">
              <input type="date" value={periodo.dal} max={periodo.al} className="min-h-[44px] border border-neutral-200 rounded-lg px-2"
                onChange={(e) => e.target.value && setPeriodo((p) => ({ key: "su_misura", dal: e.target.value, al: p.al }))} />
              –
              <input type="date" value={periodo.al} min={periodo.dal} className="min-h-[44px] border border-neutral-200 rounded-lg px-2"
                onChange={(e) => e.target.value && setPeriodo((p) => ({ key: "su_misura", dal: p.dal, al: e.target.value }))} />
            </span>
          </div>
        </div>

        {loading ? (
          <TrgbLoader size={48} label="Caricamento…" className="py-12" />
        ) : errore ? (
          <EmptyState icon="⚠️" title="Non riesco a leggere i canali" description={errore} />
        ) : !t || t.prenotazioni === 0 ? (
          <EmptyState icon="📭" title="Nessuna prenotazione nel periodo" />
        ) : (
          <>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              <Kpi label="Prenotazioni" valore={t.prenotazioni} prima={t.prenotazioni_prima} nota="Sul giorno del pasto, lista d'attesa esclusa" />
              <Kpi label="Coperti" valore={t.coperti} prima={t.coperti_prima} nota="Senza le annullate" />
              {gruppi.filter((g) => g.id === "sito" || g.id === "thefork").map((g) => (
                <Kpi key={g.id} label={`Coperti · ${g.nome}`} valore={g.coperti} prima={g.coperti_prima} nota={`${pct(g.quota_coperti_pct)} del totale`} />
              ))}
            </div>

            <div className="bg-white rounded-2xl shadow p-5">
              <h2 className="text-base font-bold text-neutral-800 mb-3">Coperti per canale</h2>
              <div className="flex h-8 rounded-lg overflow-hidden">
                {gruppi.filter((g) => g.coperti > 0).map((g) => (
                  <div key={g.id} title={`${g.nome}: ${fmt(g.coperti)} coperti (${pct(g.quota_coperti_pct)})`}
                    className="h-full flex items-center justify-center text-[11px] font-semibold text-white overflow-hidden whitespace-nowrap"
                    style={{ width: `${g.quota_coperti_pct}%`, background: COLORI[g.id] || COLORI.altro }}>
                    {g.quota_coperti_pct >= 8 ? pct(g.quota_coperti_pct) : ""}
                  </div>
                ))}
              </div>
              <div className="overflow-x-auto mt-4">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-xs text-neutral-500 text-right">
                      <th className="text-left font-medium pb-2">Canale</th>
                      <th className="font-medium pb-2 px-2">Prenotazioni</th>
                      <th className="font-medium pb-2 px-2">Coperti</th>
                      <th className="font-medium pb-2 px-2">Quota</th>
                      <th className="font-medium pb-2 px-2">Annullate</th>
                      <th className="font-medium pb-2 px-2">No-show</th>
                      <th className="font-medium pb-2 pl-2">Coperti contro l'anno prima</th>
                    </tr>
                  </thead>
                  <tbody>
                    {gruppi.map((g) => (
                      <React.Fragment key={g.id}>
                        <RigaCanale r={g} colore={COLORI[g.id] || COLORI.altro} />
                        {g.voci.length > 1 && !aperti[g.id] && (
                          <tr><td colSpan={7} className="pl-7 pb-1">
                            <button className="text-xs text-brand-blue min-h-[32px]" onClick={() => setAperti((a) => ({ ...a, [g.id]: true }))}>
                              ▸ {g.voci.length} voci
                            </button>
                          </td></tr>
                        )}
                        {(g.voci.length === 1 ? [] : aperti[g.id] ? g.voci : []).map((v) => (
                          <RigaCanale key={v.nome} r={v} sotto />
                        ))}
                      </React.Fragment>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="bg-white rounded-2xl shadow p-5">
              <h2 className="text-base font-bold text-neutral-800 mb-1">Sito per provenienza</h2>
              <p className="text-xs text-neutral-400 mb-3">
                Chi entra nel sito, da dove arriva, quanti aprono «Prenota» e quante prenotazioni fa il widget di TRGB (sul giorno in cui si prenota).
                {dati.ingressi_dal ? ` Gli ingressi si contano dal ${dataIt(dati.ingressi_dal)}.` : " Gli ingressi si cominciano a contare da oggi."}
              </p>
              {prov.length === 0 ? (
                <p className="text-sm text-neutral-400">Ancora niente nel periodo.</p>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="text-xs text-neutral-500 text-right">
                        <th className="text-left font-medium pb-2">Provenienza</th>
                        <th className="font-medium pb-2 px-2">Visitatori</th>
                        <th className="font-medium pb-2 px-2">Aprono «Prenota»</th>
                        <th className="font-medium pb-2 px-2">Prenotazioni</th>
                        <th className="font-medium pb-2 pl-2">Coperti</th>
                      </tr>
                    </thead>
                    <tbody>
                      {prov.map((p) => (
                        <tr key={p.id || "nd"} className="border-t border-neutral-100 text-neutral-800">
                          <td className="py-2 pr-3 font-medium">{p.nome}</td>
                          <td className="py-2 px-2 text-right tabular-nums">{fmt(p.visitatori)}</td>
                          <td className="py-2 px-2 text-right tabular-nums">
                            {fmt(p.clic_prenota)}
                            {p.visitatori > 0 && <span className="text-[11px] text-neutral-400"> ({pct((100 * p.clic_prenota) / p.visitatori)})</span>}
                          </td>
                          <td className="py-2 px-2 text-right tabular-nums">{fmt(p.prenotazioni)}</td>
                          <td className="py-2 pl-2 text-right tabular-nums">{fmt(p.coperti)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
              <p className="text-xs text-neutral-500 mt-3">
                Link da usare: <code className="bg-neutral-100 rounded px-1">prenota.tregobbi.it/?da=instagram</code> (bio e storie),{" "}
                <code className="bg-neutral-100 rounded px-1">?da=google</code> (scheda Google),{" "}
                <code className="bg-neutral-100 rounded px-1">?da=newsletter</code>,{" "}
                <code className="bg-neutral-100 rounded px-1">?da=qr</code>.
              </p>
            </div>

            <ul className="text-xs text-neutral-500 space-y-1 list-disc pl-5">
              {(dati.note || []).map((n) => <li key={n}>{n}</li>)}
            </ul>
          </>
        )}
      </div>
    </div>
  );
}
