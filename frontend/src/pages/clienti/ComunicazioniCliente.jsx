// Modulo: clienti
// @version: v1.0 — storico delle comunicazioni di un cliente: riassunto, filtri sui tag, righe che aprono la mail, la chat o la prenotazione, recapiti collegati (2026-12-11, mig 266)
// Marco (8-10/12/2026): «lo storico in ordine di data di tutto quello che c'è stato fra noi e lui… entra tutto, con dei tag
// chiari che permettano dei filtri utili». Lo stesso pezzo servirà dentro Posta e WhatsApp (per recapito): per questo
// prende `clienteId` OPPURE `recapito` ({ email } | { telefono }).
import React, { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { API_BASE, apiFetch } from "../../config/api";
import { Btn } from "../../components/ui";

const CANALI = [
  { v: "", label: "Tutto" },
  { v: "mail", label: "Mail", icona: "✉️" },
  { v: "whatsapp", label: "WhatsApp", icona: "💬" },
  { v: "pec", label: "PEC", icona: "📜" },
  { v: "thefork", label: "TheFork", icona: "🍴" },
  { v: "trgb", label: "TRGB", icona: "📒" },
];
const ICONA = Object.fromEntries(CANALI.filter((c) => c.v).map((c) => [c.v, c.icona]));
const ARGOMENTI = { prenotazione: "Prenotazione", preventivo: "Preventivo", recensione: "Recensione", newsletter: "Newsletter", altro: "Altro" };
const PILLOLA = "inline-flex items-center rounded-full px-2 py-0.5 text-xs font-semibold";
const CHIP = "min-h-[40px] px-3 rounded-full text-sm font-semibold border whitespace-nowrap";

const giornoMese = (q) => (q ? `${Number(q.slice(8, 10))}/${Number(q.slice(5, 7))}` : "");

// «Mail a info@: chiede info» — il canale e la casella davanti alla frase, come le legge Marco
function testoRiga(r) {
  const presso = r.presso ? r.presso.split("@")[0] + "@" : "";
  if (r.canale === "mail" || r.canale === "pec") {
    const nome = r.canale === "pec" ? "PEC" : "Mail";
    const dove = presso ? (r.verso === "da_noi" ? ` da ${presso}` : ` a ${presso}`) : "";
    return `${nome}${dove}: ${r.frase || "(senza oggetto)"}`;
  }
  if (r.canale === "whatsapp") return `WhatsApp: ${r.frase || ""}`;
  return r.frase || "";
}

export default function ComunicazioniCliente({ clienteId, recapito }) {
  const navigate = useNavigate();
  const [dati, setDati] = useState(null);
  const [righe, setRighe] = useState([]);
  const [errore, setErrore] = useState("");
  const [canale, setCanale] = useState("");
  const [soloAMano, setSoloAMano] = useState(false);
  const [verso, setVerso] = useState("");
  const [argomento, setArgomento] = useState("");
  const [caricando, setCaricando] = useState(false);
  const [nuovo, setNuovo] = useState({ tipo: "email", valore: "" });
  const [erroreRecapito, setErroreRecapito] = useState("");

  const indirizzo = useCallback((offset) => {
    const p = new URLSearchParams();
    if (canale) p.set("canale", canale);
    if (soloAMano) p.set("natura", "a_mano");
    if (verso) p.set("verso", verso);
    if (argomento) p.set("argomento", argomento);
    if (offset) p.set("offset", String(offset));
    if (clienteId) return `${API_BASE}/clienti/${clienteId}/comunicazioni?${p}`;
    if (recapito?.email) p.set("email", recapito.email);
    if (recapito?.telefono) p.set("telefono", recapito.telefono);
    return `${API_BASE}/clienti/comunicazioni/recapito?${p}`;
  }, [clienteId, recapito?.email, recapito?.telefono, canale, soloAMano, verso, argomento]);

  const carica = useCallback(async (offset = 0) => {
    setCaricando(true);
    setErrore("");
    try {
      const res = await apiFetch(indirizzo(offset));
      const d = await res.json().catch(() => ({}));
      if (!res.ok) { setErrore(d.detail || `Errore ${res.status}`); return; }
      setDati(d);
      setRighe((prima) => (offset ? [...prima, ...(d.righe || [])] : d.righe || []));
    } catch {
      setErrore("Errore di connessione");
    } finally {
      setCaricando(false);
    }
  }, [indirizzo]);

  useEffect(() => { carica(0); }, [carica]);

  const cambiaArgomento = async (r, valore) => {
    const res = await apiFetch(`${API_BASE}/clienti/comunicazioni/${r.id}`, {
      method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ argomento: valore }),
    });
    if (res.ok) setRighe((l) => l.map((x) => (x.id === r.id ? { ...x, argomento: valore } : x)));
  };

  const collega = async () => {
    if (!nuovo.valore.trim()) return;
    setErroreRecapito("");
    const res = await apiFetch(`${API_BASE}/clienti/${clienteId}/recapiti`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(nuovo),
    });
    const d = await res.json().catch(() => ({}));
    if (!res.ok) { setErroreRecapito(d.detail || `Errore ${res.status}`); return; }
    setNuovo({ tipo: nuovo.tipo, valore: "" });
    carica(0);
  };

  const scollega = async (rc) => {
    if (!window.confirm(`Scollegare ${rc.valore} da questa scheda? Le sue comunicazioni restano nel registro, «senza scheda».`)) return;
    const res = await apiFetch(`${API_BASE}/clienti/${clienteId}/recapiti/${rc.id}`, { method: "DELETE" });
    if (res.ok) carica(0);
  };

  if (dati === null && !errore) return <div className="text-sm text-neutral-400 py-4">Caricamento…</div>;
  if (dati === null) return <div className="text-sm text-red-700 py-4">{errore}</div>;

  const ria = dati.riassunto || {};
  let annoPrima = null;

  return (
    <div className="space-y-4">
      {/* In testa: cosa è aperto e l'ultimo contatto */}
      {(ria.aspetta_noi || ria.aspetta_lui || ria.ultimo_contatto || ria.prossima_prenotazione) && (
        <div className="rounded-xl border border-neutral-200 bg-neutral-50 px-3 py-3 text-[15px] space-y-1.5">
          {(ria.aspetta_noi || []).map((a, i) => (
            <button key={`n${i}`} type="button" onClick={() => a.apri && navigate(a.apri.pagina)}
              className="block w-full text-left min-h-[32px]">
              <span className={`${PILLOLA} bg-amber-100 text-amber-800 mr-2`}>Aspetta noi</span>
              <span className="text-neutral-900">{ICONA[a.canale]} {giornoMese(a.quando)} · {a.frase}</span>
            </button>
          ))}
          {(ria.aspetta_lui || []).map((a, i) => (
            <button key={`l${i}`} type="button" onClick={() => a.apri && navigate(a.apri.pagina)}
              className="block w-full text-left min-h-[32px]">
              <span className={`${PILLOLA} bg-neutral-200 text-neutral-700 mr-2`}>Aspetta lui</span>
              <span className="text-neutral-700">{ICONA[a.canale]} {giornoMese(a.quando)} · {a.frase}</span>
            </button>
          ))}
          {ria.ultimo_contatto && (
            <div className="text-neutral-600">
              <span className="font-semibold text-neutral-800">Ultimo contatto:</span>{" "}
              {giornoMese(ria.ultimo_contatto.quando)}/{ria.ultimo_contatto.quando.slice(0, 4)}, {ria.ultimo_contatto.verso === "da_noi" ? "da noi" : "da lui"}
            </div>
          )}
          {ria.prossima_prenotazione && (
            <div className="text-neutral-600">
              <span className="font-semibold text-neutral-800">Prossima prenotazione:</span>{" "}
              {giornoMese(ria.prossima_prenotazione.giorno)} alle {ria.prossima_prenotazione.ora}, {ria.prossima_prenotazione.persone} pers.
            </div>
          )}
        </div>
      )}

      {/* Filtri sui tag */}
      <div className="flex gap-2 overflow-x-auto pb-1">
        {CANALI.map((c) => (
          <button key={c.v || "tutto"} type="button" onClick={() => setCanale(c.v)}
            className={`${CHIP} ${canale === c.v ? "bg-teal-700 border-teal-700 text-white" : "bg-white border-neutral-300 text-neutral-700"}`}>
            {c.icona ? `${c.icona} ` : ""}{c.label}
          </button>
        ))}
      </div>
      <div className="flex flex-wrap gap-2 items-center">
        <button type="button" onClick={() => setSoloAMano((v) => !v)}
          className={`${CHIP} ${soloAMano ? "bg-teal-700 border-teal-700 text-white" : "bg-white border-neutral-300 text-neutral-700"}`}>
          Solo scritte a mano
        </button>
        {[["da_lui", "Da lui"], ["da_noi", "Da noi"]].map(([v, l]) => (
          <button key={v} type="button" onClick={() => setVerso((x) => (x === v ? "" : v))}
            className={`${CHIP} ${verso === v ? "bg-teal-700 border-teal-700 text-white" : "bg-white border-neutral-300 text-neutral-700"}`}>
            {l}
          </button>
        ))}
        <select value={argomento} onChange={(e) => setArgomento(e.target.value)} aria-label="Argomento"
          className="min-h-[40px] border border-neutral-300 rounded-full px-3 text-sm font-semibold bg-white text-neutral-700">
          <option value="">Ogni argomento</option>
          {Object.entries(ARGOMENTI).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
        <span className="text-sm text-neutral-500 ml-auto">{dati.totale} righe</span>
      </div>

      {errore && <div className="text-sm text-red-700">{errore}</div>}

      {/* Le righe, dalla più recente */}
      {righe.length === 0 ? (
        <div className="text-sm text-neutral-400 py-4">Nessuna comunicazione{canale || soloAMano || verso || argomento ? " con questi filtri" : " registrata"}.</div>
      ) : (
        <div>
          {righe.map((r) => {
            const anno = (r.quando || "").slice(0, 4);
            const testa = anno !== annoPrima;
            annoPrima = anno;
            const auto = r.natura === "automatica";
            const scritta = !auto && (r.canale === "mail" || r.canale === "pec" || r.canale === "whatsapp");
            return (
              <React.Fragment key={r.id}>
                {testa && <div className="text-xs font-bold text-neutral-500 mt-3 mb-1">{anno}</div>}
                <div className={`flex items-start gap-3 py-2.5 border-b border-neutral-100 ${auto ? "text-neutral-400" : "text-neutral-900"}`}>
                  <div className="w-12 shrink-0 text-[15px] text-neutral-500 tabular-nums">{giornoMese(r.quando)}</div>
                  <div className="w-6 shrink-0 text-base" title={r.canale}>{ICONA[r.canale]}</div>
                  <button type="button" disabled={!r.apri} onClick={() => r.apri && navigate(r.apri.pagina)}
                    className={`flex-1 min-w-0 text-left min-h-[44px] text-[15px] break-words ${r.apri ? "hover:underline" : "cursor-default"}`}>
                    {r.verso === "da_noi" && <span className="text-neutral-400 mr-1" title="da noi">↗</span>}
                    {testoRiga(r)}
                    <span className="inline-flex flex-wrap gap-1 ml-2 align-middle">
                      {r.aspetta === "noi" && <span className={`${PILLOLA} bg-amber-100 text-amber-800`}>Aspetta noi</span>}
                      {r.aspetta === "lui" && <span className={`${PILLOLA} bg-neutral-200 text-neutral-700`}>Aspetta lui</span>}
                      {auto && <span className={`${PILLOLA} bg-neutral-100 text-neutral-500`}>auto</span>}
                      {r.fonte_sparita && <span className={`${PILLOLA} bg-neutral-100 text-neutral-500`} title="La chat non è più in archivio: resta la riga">solo la riga</span>}
                    </span>
                    {r.recapito && (r.canale === "mail" || r.canale === "pec") && r.verso === "da_lui" && (
                      <span className="block text-xs text-neutral-400">da {r.recapito}</span>
                    )}
                  </button>
                  {scritta ? (
                    <select value={r.argomento} onChange={(e) => cambiaArgomento(r, e.target.value)} aria-label="Argomento della riga"
                      title={r.argomento_da ? `messo da ${r.argomento_da}` : "argomento"}
                      className="shrink-0 min-h-[36px] max-w-[120px] border border-neutral-200 rounded-lg px-1 text-xs bg-white text-neutral-600">
                      {Object.entries(ARGOMENTI).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
                    </select>
                  ) : (
                    <span className={`${PILLOLA} shrink-0 bg-neutral-100 text-neutral-500 mt-1`}>{ARGOMENTI[r.argomento] || r.argomento}</span>
                  )}
                </div>
              </React.Fragment>
            );
          })}
          {dati.altre > 0 && (
            <div className="pt-3">
              <Btn variant="secondary" size="md" loading={caricando} onClick={() => carica(righe.length)}>
                Mostra altre ({dati.altre})
              </Btn>
            </div>
          )}
        </div>
      )}
      {dati.nascoste > 0 && (
        <div className="text-xs text-neutral-400">{dati.nascoste} righe di posta o WhatsApp non visibili col tuo ruolo.</div>
      )}

      {/* Recapiti: quelli della scheda e quelli collegati a mano */}
      {clienteId && (
        <div className="rounded-xl border border-neutral-200 px-3 py-3">
          <div className="text-xs font-bold text-neutral-500 mb-2">Recapiti di questa scheda</div>
          <div className="space-y-1.5">
            {(dati.recapiti || []).map((rc) => (
              <div key={`${rc.tipo}${rc.valore}`} className="flex items-center gap-2 text-[15px]">
                <span className="w-6 text-center">{rc.tipo === "email" ? "✉️" : "📞"}</span>
                <span className="flex-1 min-w-0 break-all text-neutral-900">{rc.tipo === "telefono" ? `+${rc.valore}` : rc.valore}</span>
                <span className="text-xs text-neutral-400">
                  {rc.origine === "scheda" ? "scheda" : `collegato${rc.da ? ` da ${rc.da}` : ""}${rc.il ? `, ${giornoMese(rc.il)}` : ""}`}
                  {rc.condiviso_con ? " · condiviso" : ""}
                </span>
                {rc.origine === "collegato" && (
                  <button type="button" onClick={() => scollega(rc)} className="min-h-[36px] px-2 text-sm text-red-700 hover:underline">Scollega</button>
                )}
              </div>
            ))}
          </div>
          <div className="flex flex-wrap gap-2 mt-3">
            <select value={nuovo.tipo} onChange={(e) => setNuovo({ ...nuovo, tipo: e.target.value })} aria-label="Tipo di recapito"
              className="min-h-[44px] border border-neutral-300 rounded-xl px-2 text-[15px] bg-white">
              <option value="email">Email</option>
              <option value="telefono">Telefono</option>
            </select>
            <input value={nuovo.valore} onChange={(e) => setNuovo({ ...nuovo, valore: e.target.value })}
              onKeyDown={(e) => e.key === "Enter" && collega()}
              placeholder={nuovo.tipo === "email" ? "altra.mail@esempio.it" : "333 123 4567"}
              className="flex-1 min-w-[180px] min-h-[44px] border border-neutral-300 rounded-xl px-3 text-[15px] bg-white focus:outline-none focus:ring-2 focus:ring-teal-300" />
            <Btn variant="secondary" size="md" onClick={collega}>Collega</Btn>
          </div>
          {erroreRecapito && <div className="text-sm text-red-700 mt-2">{erroreRecapito}</div>}
          <div className="text-xs text-neutral-400 mt-2">Collegando un'altra mail o un altro numero, le sue comunicazioni (anche passate) entrano qui.</div>
        </div>
      )}
    </div>
  );
}
