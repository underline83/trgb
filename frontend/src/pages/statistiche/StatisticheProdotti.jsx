// @version: v2.0 (2026-11-30): pagina rifatta — prodotti dai conti di cassa, una colonna per periodo
//   (mese, settimana del locale, settimana di calendario, menù), «ogni 100 coperti», turno, categoria,
//   ordinamento per colonna, i «del giorno» in una riga sola col dettaglio per prezzo.
//   v1.1-mattoni — elenco per anno/mese dai mesi importati (.xls) con trend nel modal.
// Modulo: statistiche (aggregatore read-only) — dati dai conti di cassa iPratico Cloud (modulo cassa)
// Fonte: GET /statistiche/prodotti/periodi/?divisione=&colonne=&turno= (solo admin).
// Servizio: vendite_conti_service.prodotti_per_periodi
import React, { useEffect, useMemo, useState } from "react";
import { API_BASE, apiFetch } from "../../config/api";
import StatisticheNav from "./StatisticheNav";
import TrgbLoader from "../../components/TrgbLoader";
import { Btn, EmptyState, Modal, Pill, Select, TextInput } from "../../components/ui";

const DIVISIONI = [
  { value: "mese", label: "Mese" },
  { value: "settimana", label: "Settimana" },
  { value: "settimana_calendario", label: "Settimana lun–dom" },
  { value: "menu", label: "Menù" },
];
const MODI = [
  { value: "cento", label: "Ogni 100 coperti" },
  { value: "q", label: "Porzioni" },
  { value: "euro", label: "Incasso €" },
];
const TURNI = [
  { value: "", label: "Tutti" },
  { value: "pranzo", label: "Pranzo" },
  { value: "cena", label: "Cena" },
];
const COLONNE = [6, 12];
const RIGHE_INIZIALI = 40;
const MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
const GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]; // 0 = lunedì, come nel calendario chiusure
const GIORNI_BREVI = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"];

const num = (n, dec = 0) => Number(n).toLocaleString("it-IT", { minimumFractionDigits: dec, maximumFractionDigits: dec });
const giornoMese = (iso) => { const [, m, d] = iso.split("-"); return { g: Number(d), m: Number(m) - 1 }; };

// Etichetta della colonna: «Nov 2026», «5–10 nov», «29 ott–3 nov», nome della carta
function etichetta(p, divisione) {
  if (p.etichetta) return p.etichetta;
  const a = giornoMese(p.dal);
  if (divisione === "mese") return `${MESI[a.m][0].toUpperCase()}${MESI[a.m].slice(1)} ${p.dal.slice(0, 4)}`;
  const b = giornoMese(p.al_etichetta || p.al);
  if (p.dal === (p.al_etichetta || p.al)) return `${a.g} ${MESI[a.m]}`;
  return a.m === b.m ? `${a.g}–${b.g} ${MESI[b.m]}` : `${a.g} ${MESI[a.m]}–${b.g} ${MESI[b.m]}`;
}

// La settimana del locale prende il nome dai suoi giorni: chiusi il mercoledì → «Settimana gio–mar»
function nomeSettimana(chiusura) {
  if (chiusura == null) return "Settimana";
  return `Settimana ${GIORNI_BREVI[(chiusura + 1) % 7]}–${GIORNI_BREVI[(chiusura + 6) % 7]}`;
}

function Filtro({ titolo, children }) {
  return (
    <div>
      <div className="text-xs text-neutral-500 mb-1.5">{titolo}</div>
      <div className="flex flex-wrap items-center gap-1.5">{children}</div>
    </div>
  );
}

function Scelte({ opzioni, valore, onChange }) {
  return opzioni.map((o) => (
    <Pill key={String(o.value)} tone="neutral" size="lg" className="min-h-[44px]" active={valore === o.value} onClick={() => onChange(o.value)}>
      {o.label}
    </Pill>
  ));
}

export default function StatisticheProdotti() {
  const [divisione, setDivisione] = useState("settimana");
  const [colonne, setColonne] = useState(COLONNE[0]);
  const [turno, setTurno] = useState("");
  const [modo, setModo] = useState("cento");
  const [categoria, setCategoria] = useState("");
  const [cerca, setCerca] = useState("");
  const [ordine, setOrdine] = useState({ col: "totale", dir: -1 }); // col: indice del periodo | "totale" | "nome"
  const [tutte, setTutte] = useState(false);
  const [d, setD] = useState(null);
  const [errore, setErrore] = useState(null);
  const [aperto, setAperto] = useState(null); // prodotto con più nomi di cassa (i «del giorno»)
  const [chiusura, setChiusura] = useState(null); // giorno di chiusura fisso (0 = lunedì), per il nome della settimana

  useEffect(() => {
    setD(null); setErrore(null);
    const q = new URLSearchParams({ divisione, colonne });
    if (turno) q.set("turno", turno);
    apiFetch(`${API_BASE}/statistiche/prodotti/periodi/?${q}`)
      .then(async (r) => { if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail || "Errore"); return r.json(); })
      .then((r) => { setD(r); setOrdine({ col: "totale", dir: -1 }); if (r.giorno_chiusura != null) setChiusura(r.giorno_chiusura); })
      .catch((e) => setErrore(e.message));
  }, [divisione, colonne, turno]);

  const periodi = d?.periodi || [];
  const n = periodi.length;

  // Valore di una casella secondo il «Mostra» scelto
  const valori = (p) => {
    if (modo === "q") return p.q;
    if (modo === "euro") return p.euro;
    return p.q.map((q, i) => (periodi[i].coperti ? (q / periodi[i].coperti) * 100 : 0));
  };
  const decimali = modo === "cento" ? 1 : 0;

  const categorie = useMemo(() => {
    const tot = {};
    (d?.prodotti || []).forEach((p) => { tot[p.categoria] = (tot[p.categoria] || 0) + p.totale_euro; });
    return Object.keys(tot).sort((a, b) => tot[b] - tot[a]);
  }, [d]);

  const righe = useMemo(() => {
    const testo = cerca.trim().toLowerCase();
    const out = (d?.prodotti || [])
      .filter((p) => !categoria || p.categoria === categoria)
      .filter((p) => !testo || p.prodotto.toLowerCase().includes(testo))
      .map((p) => {
        const v = valori(p);
        const cento = p.q.map((q, i) => (periodi[i].coperti ? (q / periodi[i].coperti) * 100 : 0));
        return { ...p, v, cento, totale: modo === "euro" ? p.totale_euro : p.totale_q };
      });
    const chiave = (r) => (ordine.col === "nome" ? r.prodotto.toLowerCase() : ordine.col === "totale" ? r.totale : r.v[ordine.col]);
    out.sort((a, b) => {
      const x = chiave(a), y = chiave(b);
      if (x === y) return a.prodotto.localeCompare(b.prodotto);
      return (x < y ? -1 : 1) * ordine.dir;
    });
    return out;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [d, categoria, cerca, modo, ordine]);

  const visibili = tutte ? righe : righe.slice(0, RIGHE_INIZIALI);
  const ordina = (col) => setOrdine((o) => ({ col, dir: o.col === col ? -o.dir : col === "nome" ? 1 : -1 }));
  const freccia = (col) => (ordine.col === col ? (ordine.dir < 0 ? " ↓" : " ↑") : "");
  const copertiTot = periodi.reduce((s, p) => s + p.coperti, 0);
  const divisioni = DIVISIONI.map((o) => (o.value === "settimana" ? { ...o, label: nomeSettimana(chiusura) } : o));

  // Ultimo periodo contro il precedente, sempre a parità di coperti
  const confronto = (r) => {
    if (n < 2) return null;
    const prima = r.cento[n - 2], ora = r.cento[n - 1];
    if (!r.q[n - 2] && !r.q[n - 1]) return <span className="text-neutral-400">—</span>;
    if (!r.q[n - 2]) return <span className="font-semibold text-brand-blue">Nuovo</span>;
    if (!r.q[n - 1]) return <span className="text-neutral-500">Uscito</span>;
    const diff = ora - prima;
    if (Math.abs(diff) < 0.05) return <span className="text-neutral-500">=</span>;
    return (
      <span className={`font-semibold ${diff > 0 ? "text-emerald-700" : "text-red-700"}`}>
        {diff > 0 ? "▲ +" : "▼ −"}{num(Math.abs(diff), 1)}
      </span>
    );
  };

  return (
    <div className="min-h-screen bg-brand-cream font-sans">
      <StatisticheNav current="prodotti" />
      <div className="max-w-7xl mx-auto px-4 py-5 space-y-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-neutral-900 font-playfair">Prodotti</h1>
          <p className="text-sm text-neutral-500 mt-1">
            Cosa va e cosa no, dai conti di cassa.
            {d && <> {num(righe.length)} prodotti · {num(copertiTot)} coperti nei periodi mostrati{d.dati_fino_al ? ` · dati fino al ${giornoMese(d.dati_fino_al).g} ${MESI[giornoMese(d.dati_fino_al).m]}` : ""}</>}
          </p>
        </div>

        <section className="rounded-2xl bg-white border border-neutral-200 p-4 space-y-4">
          <div className="flex flex-wrap gap-x-6 gap-y-3 items-end">
            <Filtro titolo="Dividi per"><Scelte opzioni={divisioni} valore={divisione} onChange={setDivisione} /></Filtro>
            <Filtro titolo="Colonne"><Scelte opzioni={COLONNE.map((c) => ({ value: c, label: String(c) }))} valore={colonne} onChange={setColonne} /></Filtro>
            <Filtro titolo="Mostra"><Scelte opzioni={MODI} valore={modo} onChange={setModo} /></Filtro>
          </div>
          <div className="flex flex-wrap gap-x-6 gap-y-3 items-end">
            <Filtro titolo="Turno"><Scelte opzioni={TURNI} valore={turno} onChange={setTurno} /></Filtro>
            <div className="w-56">
              <div className="text-xs text-neutral-500 mb-1.5">Categoria</div>
              <Select value={categoria} onChange={setCategoria} options={categorie} placeholder="Tutte" className="min-h-[44px]" aria-label="Categoria" />
            </div>
            <div className="flex-1 min-w-[180px] max-w-xs">
              <div className="text-xs text-neutral-500 mb-1.5">Cerca prodotto</div>
              <TextInput value={cerca} onChange={setCerca} placeholder="es. casoncelli, calice…" className="min-h-[44px]" aria-label="Cerca prodotto" />
            </div>
          </div>
        </section>

        {errore ? (
          <section className="rounded-2xl bg-white border border-neutral-200 p-4">
            <EmptyState icon="⚠️" title="Dati non disponibili" description={errore} compact />
          </section>
        ) : !d ? (
          <div className="py-16 flex justify-center"><TrgbLoader /></div>
        ) : righe.length === 0 ? (
          <section className="rounded-2xl bg-white border border-neutral-200 p-4">
            <EmptyState icon="🔎" title="Nessun prodotto" description="Nei periodi mostrati non c'è niente con questi filtri." compact />
          </section>
        ) : (
          <section className="rounded-2xl bg-white border border-neutral-200 p-4">
            <div className="overflow-x-auto">
              <table className="w-full text-sm" style={{ minWidth: 420 + n * 84 }}>
                <thead>
                  <tr className="border-b border-neutral-200 text-xs text-neutral-500 align-bottom">
                    <th className="text-left px-2 font-semibold">
                      <button type="button" className="min-h-[44px] font-semibold" onClick={() => ordina("nome")}>Prodotto{freccia("nome")}</button>
                    </th>
                    {periodi.map((p, i) => (
                      <th key={p.dal} className="text-right px-1.5 font-semibold">
                        <button type="button" className="min-h-[44px] text-right font-semibold" onClick={() => ordina(i)}>
                          <span className="block whitespace-nowrap">{etichetta(p, divisione)}{freccia(i)}</span>
                          <span className="block font-normal text-[11px] text-neutral-500 whitespace-nowrap">
                            {num(p.coperti)} coperti{p.in_corso ? " · in corso" : ""}
                          </span>
                        </button>
                      </th>
                    ))}
                    <th className="text-right px-2 font-semibold">
                      <button type="button" className="min-h-[44px] font-semibold whitespace-nowrap" onClick={() => ordina("totale")}>
                        {modo === "euro" ? "Totale €" : "Porzioni"}{freccia("totale")}
                      </button>
                    </th>
                    <th className="text-right px-2 pb-3 font-semibold" title="Ultimo periodo contro il precedente, ogni 100 coperti">Sul precedente</th>
                  </tr>
                </thead>
                <tbody>
                  {visibili.map((r) => {
                    const max = Math.max(...r.v, 0.0001);
                    return (
                      <tr key={`${r.categoria}|${r.prodotto}`} className="border-b border-neutral-100">
                        <td className="py-2 px-2">
                          <div className="font-semibold text-neutral-900">{r.prodotto}</div>
                          <div className="text-xs text-neutral-500">
                            {r.categoria}
                            {r.varianti && (
                              <button type="button" className="ml-2 underline text-brand-blue min-h-[28px]" onClick={() => setAperto(r)}>
                                {r.varianti.length} prezzi
                              </button>
                            )}
                          </div>
                        </td>
                        {r.v.map((x, i) => (
                          <td key={i} className="py-1.5 px-1 text-right">
                            <span
                              className={`inline-block min-w-[56px] rounded-lg px-2 py-1.5 tabular-nums ${r.q[i] ? "text-neutral-900" : "text-neutral-400"}`}
                              style={{ backgroundColor: r.q[i] ? `rgba(46,123,232,${(0.06 + (0.3 * Math.max(x, 0)) / max).toFixed(2)})` : "transparent" }}
                            >
                              {r.q[i] ? num(x, decimali) : "·"}
                            </span>
                          </td>
                        ))}
                        <td className="py-2 px-2 text-right font-semibold tabular-nums">{num(r.totale)}</td>
                        <td className="py-2 px-2 text-right whitespace-nowrap tabular-nums">{confronto(r)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            {righe.length > RIGHE_INIZIALI && (
              <div className="mt-3 flex justify-center">
                <Btn variant="ghost" size="md" onClick={() => setTutte((t) => !t)}>
                  {tutte ? `Mostra solo i primi ${RIGHE_INIZIALI}` : `Mostra tutti i ${num(righe.length)} prodotti`}
                </Btn>
              </div>
            )}
            <p className="mt-3 text-xs text-neutral-500">
              «Ogni 100 coperti» = porzioni diviso i coperti segnati sui tavoli in quel periodo (e nel turno scelto).
              Il colore della casella è più pieno dove il prodotto va di più, riga per riga; «·» = non venduto.
              {divisione === "settimana" && d.giorno_chiusura != null && ` La settimana parte il giorno dopo la chiusura del ${GIORNI[d.giorno_chiusura]}.`}
              {divisione === "menu" && " Le colonne sono le edizioni della carta, con le loro date."}
              {" "}Gli incassi sono al netto degli sconti. «Sul precedente» confronta le ultime due colonne a parità di coperti.
            </p>
          </section>
        )}
      </div>

      <Modal open={!!aperto} onClose={() => setAperto(null)} title={aperto?.prodotto || ""} subtitle="Come è stato battuto in cassa, prezzo per prezzo (porzioni)" size="xl">
        {aperto && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-neutral-200 text-xs text-neutral-500">
                  <th className="text-left py-2 px-2 font-semibold">Nome in cassa</th>
                  {periodi.map((p) => <th key={p.dal} className="text-right py-2 px-2 font-semibold whitespace-nowrap">{etichetta(p, divisione)}</th>)}
                  <th className="text-right py-2 px-2 font-semibold">Totale</th>
                </tr>
              </thead>
              <tbody>
                {aperto.varianti.map((v) => (
                  <tr key={v.nome} className="border-b border-neutral-100">
                    <td className="py-2 px-2 font-medium">{v.nome}</td>
                    {v.q.map((q, i) => <td key={i} className={`py-2 px-2 text-right tabular-nums ${q ? "" : "text-neutral-400"}`}>{q ? num(q) : "·"}</td>)}
                    <td className="py-2 px-2 text-right font-semibold tabular-nums">{num(v.q.reduce((s, q) => s + q, 0))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Modal>
    </div>
  );
}
