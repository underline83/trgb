// @version: v1.1 — «pronta» sull'uscita intera, «Nascondi» e archivio dei foglietti nascosti (2026-11-30); v1.0 — schermo di cucina: un foglietto per tavolo, scritto come il foglio stampato (2026-11-24)
// Modulo: comande
// Marco, 24/11/2026: «mentalmente deve ricordare molto il foglietto per avere una visione di tutto».
// Pagina a tutto schermo (copre la testata di TRGB) da lasciare aperta su un iPad in cucina.
// Marco, 30/11/2026: la cucina segna PRONTA l'uscita intera (la sala lo vede su conto e tavoli);
// un foglietto si può NASCONDERE e ripescare dall'ARCHIVIO; se dopo arriva qualcosa per la
// cucina (comanda, vai, sollecito, annulla) il foglietto nascosto torna da solo.
// Un foglietto nuovo o cambiato resta bordato di giallo finché non lo si tocca («visto», solo
// su questo schermo). Rilegge da solo; se può tiene acceso lo schermo.
import React, { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { api, durata } from "./comandeApi";

// Ogni quanto rilegge. Fisso nel codice come in Tavoli (AGGIORNA_OGNI_MS): se serve va in Impostazioni.
const RILEGGI_OGNI_MS = 10000;
const CARTA = { fontFamily: "'Courier Prime', 'Courier New', Courier, monospace" };

const nomeUscita = (n) => (n === 0 ? "SUBITO" : `USCITA ${n}`);
// Cosa c'è scritto su un foglietto: se cambia, il foglietto è «da guardare»
const firma = (f) =>
  JSON.stringify([f.coperti, f.allergie, f.uscite.map((u) => [u.numero, u.fase, u.solleciti, u.righe.map((r) => [r.id, r.quantita, r.annullata, r.nota, r.varianti])])]);

function Piatto({ r, spento }) {
  const aggiunte = [...(r.varianti || []), r.nota].filter((x) => x && String(x).trim());
  return (
    <div className={`px-3 pt-1.5 ${spento ? "text-neutral-500" : ""}`}>
      <div className={`flex gap-2 font-bold leading-tight ${spento ? "text-[15px]" : "text-[19px]"} ${r.annullata ? "line-through text-neutral-500" : ""}`}>
        <span className="min-w-[1.5rem]">{r.quantita}</span>
        <span className="break-words min-w-0">{r.nome}</span>
      </div>
      {!r.annullata && aggiunte.map((a, i) => (
        <div key={i} className="pl-8 text-[14px] font-bold">** {a}</div>
      ))}
      {r.annullata && (
        <div className="pl-8 text-[13px] font-bold">ANNULLA{r.motivo ? ` · ${r.motivo}` : " · da non fare più"}</div>
      )}
    </div>
  );
}

function Uscita({ u, onPronta, fermo }) {
  const va = u.fase === "va";
  const pronta = u.fase === "pronta";
  const tocca = (e, valore) => { e.stopPropagation(); onPronta(u.numero, valore); };
  return (
    <div>
      <div className="mx-3 mt-2 border-t-2 border-dashed border-neutral-900" />
      {va ? (
        <div className="bg-neutral-900 text-white text-center font-bold text-[16px] py-1 mt-1.5">{nomeUscita(u.numero)} - VA ADESSO</div>
      ) : u.fase === "attende" ? (
        <div className="text-center font-bold text-[14px] pt-1.5">--- {nomeUscita(u.numero)} attende ---</div>
      ) : u.fase === "annullata" ? (
        <div className="text-center font-bold text-[14px] pt-1.5 text-neutral-500">{nomeUscita(u.numero)} · annullata</div>
      ) : (
        <div className="flex items-center justify-between gap-2 px-3 pt-1.5 font-bold text-[14px] text-emerald-800">
          <span>{nomeUscita(u.numero)} · PRONTA{u.pronta_ora ? ` ${u.pronta_ora}` : ""}</span>
          {onPronta && (
            <button type="button" disabled={fermo} onClick={(e) => tocca(e, false)}
              className="min-h-[36px] rounded border border-neutral-400 px-2 font-sans text-[12px] font-semibold text-neutral-700 disabled:opacity-50">
              non è pronta
            </button>
          )}
        </div>
      )}
      {va && u.solleciti > 0 && (
        <div className="bg-amber-400 text-neutral-900 text-center font-bold text-[14px] py-1">
          SOLLECITO{u.solleciti > 1 ? ` n. ${u.solleciti}` : ""}{u.sollecitata_ora ? ` · ${u.sollecitata_ora}` : ""}
        </div>
      )}
      {u.righe.map((r) => <Piatto key={r.id} r={r} spento={pronta || u.fase === "annullata"} />)}
      {va && onPronta && (
        <div className="px-3 pt-2">
          <button type="button" disabled={fermo} onClick={(e) => tocca(e, true)}
            className="w-full min-h-[52px] rounded-lg bg-emerald-700 font-sans text-[17px] font-bold text-white active:bg-emerald-800 disabled:opacity-50">
            {nomeUscita(u.numero)} PRONTA
          </button>
        </div>
      )}
    </div>
  );
}

function Foglietto({ f, nuovo, archivio, fermo, onVisto, onPronta, onNascondi }) {
  return (
    <div onClick={onVisto} style={CARTA}
      className={`relative w-[270px] shrink-0 bg-white text-left text-neutral-900 shadow-lg pb-3 ${archivio ? "opacity-90" : ""} ${
        f.sollecito ? "outline outline-4 outline-amber-400" : nuovo ? "outline outline-4 outline-yellow-300" : ""}`}>
      {f.prova && <div className="bg-neutral-900 text-white text-center font-bold text-[13px] py-0.5">PROVA - NON PREPARARE</div>}
      <div className="relative">
        {f.minuti !== null && f.minuti !== undefined && (
          <span className="absolute top-1.5 right-1.5 rounded-full bg-neutral-200 px-2 py-0.5 font-sans text-[12px] font-bold text-neutral-700">{durata(f.minuti)}</span>
        )}
        {nuovo && (
          <span className="absolute top-1.5 left-1.5 rounded-full bg-yellow-300 px-2 py-0.5 font-sans text-[11px] font-bold text-neutral-900">{nuovo}</span>
        )}
        <div className="text-center font-bold text-[44px] leading-none pt-3 break-words px-12">{f.tavolo}</div>
      </div>
      <div className="text-center text-[14px] pt-1">{[f.zona, `${f.coperti} ${f.coperti === 1 ? "coperto" : "coperti"}`].filter(Boolean).join(" · ")}</div>
      <div className="flex justify-between text-[13px] px-3 pt-0.5"><span>{f.chi || ""}</span><span>{f.ora}</span></div>
      {f.allergie && (
        <>
          <div className="bg-neutral-900 text-white text-center font-bold text-[15px] py-1 mt-1.5">ALLERGIE AL TAVOLO</div>
          <div className="text-center font-bold text-[15px] px-3 pt-1 break-words">{f.allergie}</div>
        </>
      )}
      {f.uscite.map((u) => <Uscita key={u.numero} u={u} fermo={fermo} onPronta={archivio ? null : onPronta} />)}
      <div className="mx-3 mt-3 border-t-2 border-dashed border-neutral-900" />
      <div className="px-3 pt-2">
        <button type="button" disabled={fermo} onClick={(e) => { e.stopPropagation(); onNascondi(!archivio); }}
          className="w-full min-h-[44px] rounded-lg border-2 border-neutral-900 bg-white font-sans text-[14px] font-bold text-neutral-900 disabled:opacity-50">
          {archivio ? "Rimetti sullo schermo" : "Nascondi"}
        </button>
        {archivio && f.nascosto_ora && <div className="pt-1 text-center font-sans text-[12px] text-neutral-500">nascosto alle {f.nascosto_ora}</div>}
      </div>
    </div>
  );
}

export default function ComandeSchermo() {
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const reparto = params.get("reparto") || "";
  const [archivio, setArchivio] = useState(false);
  const [dati, setDati] = useState(null);
  const [errore, setErrore] = useState("");
  const [fermo, setFermo] = useState(false);    // un tasto alla volta
  const [visti, setVisti] = useState(null);     // conto_id → firma vista; null = prima lettura
  const riquadro = useRef(null);

  const carica = useCallback(async () => {
    try {
      const q = new URLSearchParams();
      if (reparto) q.set("reparto", reparto);
      if (archivio) q.set("archivio", "1");
      const d = await api(`/comande/schermo/${q.toString() ? `?${q}` : ""}`);
      setDati(d);
      setErrore("");
      // alla prima lettura tutto è già «visto»: si segnala solo ciò che arriva dopo
      if (!d.archivio) setVisti((v) => v || Object.fromEntries(d.foglietti.map((f) => [f.conto_id, firma(f)])));
      return d;
    } catch (e) {
      setErrore(e.message || "Errore di connessione");
      return null;
    }
  }, [reparto, archivio]);

  useEffect(() => { setVisti(null); setDati(null); setArchivio(false); }, [reparto]);
  useEffect(() => {
    carica();
    const t = setInterval(() => { if (document.visibilityState === "visible") carica(); }, RILEGGI_OGNI_MS);
    const torna = () => { if (document.visibilityState === "visible") carica(); };
    document.addEventListener("visibilitychange", torna);
    return () => { clearInterval(t); document.removeEventListener("visibilitychange", torna); };
  }, [carica]);

  // Schermo sempre acceso, dove il browser lo permette (Safari 16.4+): si richiede a ogni ritorno in primo piano
  useEffect(() => {
    let blocco = null;
    const tieni = async () => {
      try { if (navigator.wakeLock && document.visibilityState === "visible") blocco = await navigator.wakeLock.request("screen"); } catch { /* niente: lo schermo segue le impostazioni dell'iPad */ }
    };
    tieni();
    document.addEventListener("visibilitychange", tieni);
    return () => { document.removeEventListener("visibilitychange", tieni); try { blocco && blocco.release(); } catch { /* già rilasciato */ } };
  }, []);

  const tuttoSchermo = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else if (riquadro.current?.requestFullscreen) await riquadro.current.requestFullscreen();
    } catch { /* iPad: si usa «Aggiungi a Home» */ }
  };

  // Un tasto del foglietto: scrive, rilegge, e ciò che ho appena cambiato io è già «visto»
  const fai = async (contoId, chiamata) => {
    if (fermo) return;
    setFermo(true);
    try {
      await chiamata();
      const d = await carica();
      const f = d && d.foglietti.find((x) => x.conto_id === contoId);
      if (f && !d.archivio) setVisti((v) => ({ ...(v || {}), [contoId]: firma(f) }));
    } catch (e) {
      setErrore(e.message || "Errore");
    }
    setFermo(false);
  };
  const pronta = (f, numero, valore) =>
    fai(f.conto_id, () => api(`/comande/conti/${f.conto_id}/uscite/${numero}/pronta`, { method: "POST", body: { pronta: valore } }));
  const nascondi = (f, valore) =>
    fai(f.conto_id, () => api("/comande/schermo/nascondi", { method: "POST", body: { conto_id: f.conto_id, reparto: dati?.reparto || null, nascosto: valore } }));

  const fogli = dati?.foglietti || [];
  // "" = già visto · «NUOVO» = tavolo mai visto su questo schermo · «CAMBIATO» = qualcosa è cambiato
  const eNuovo = (f) => (archivio || !visti || visti[f.conto_id] === firma(f) ? "" : visti[f.conto_id] === undefined ? "NUOVO" : "CAMBIATO");
  const visto = (f) => { if (!archivio) setVisti((v) => ({ ...(v || {}), [f.conto_id]: firma(f) })); };
  const vanno = fogli.filter((f) => f.uscita_va !== null && f.uscita_va !== undefined).length;
  const solleciti = fogli.filter((f) => f.sollecito).length;
  const nNascosti = dati?.nascosti || 0;
  const TASTO = "min-h-[40px] rounded-lg px-3 text-sm font-semibold";

  return (
    <div ref={riquadro} className="fixed inset-0 z-[90] flex flex-col bg-[#3A3732]" style={{ paddingTop: "env(safe-area-inset-top)" }}>
      <div className="flex items-center justify-between gap-3 bg-neutral-900 px-4 py-2 text-white">
        <div className="flex items-center gap-3 min-w-0">
          <span className="text-xl font-bold whitespace-nowrap">{dati?.reparto_nome || "Schermo cucina"}</span>
          {(dati?.reparti || []).length > 1 && (
            <div className="flex gap-1">
              {dati.reparti.map((r) => (
                <button key={r.key} type="button" onClick={() => setParams(r.key === dati.reparti[0].key ? {} : { reparto: r.key }, { replace: true })}
                  className={`${TASTO} ${r.key === dati.reparto ? "bg-white text-neutral-900" : "bg-neutral-700 text-neutral-200"}`}>
                  {r.nome}
                </button>
              ))}
            </div>
          )}
          <span className="hidden lg:inline truncate text-sm text-neutral-300">
            {archivio
              ? `Archivio: ${fogli.length} ${fogli.length === 1 ? "foglietto nascosto" : "foglietti nascosti"}`
              : `${fogli.length} ${fogli.length === 1 ? "tavolo" : "tavoli"} · ${vanno} in corso${solleciti > 0 ? ` · ${solleciti} ${solleciti === 1 ? "sollecito" : "solleciti"}` : ""}`}
          </span>
        </div>
        <div className="flex items-center gap-2">
          {errore && <span className="max-w-[220px] truncate rounded bg-red-600 px-2 py-1 text-xs font-semibold">{errore}</span>}
          <span className="text-xl font-bold tabular-nums">{dati?.ora || ""}</span>
          <button type="button" onClick={() => { setDati(null); setArchivio(!archivio); }}
            className={`${TASTO} ${archivio ? "bg-white text-neutral-900" : "bg-neutral-700"}`}>
            {archivio ? "← Schermo" : `Archivio${nNascosti ? ` (${nNascosti})` : ""}`}
          </button>
          <button type="button" onClick={tuttoSchermo} className={`hidden md:block ${TASTO} bg-neutral-700`}>Tutto schermo</button>
          <button type="button" onClick={() => navigate("/comande")} className={`${TASTO} bg-neutral-700`}>Esci</button>
        </div>
      </div>

      {!dati && !errore ? (
        <div className="flex flex-1 items-center justify-center text-neutral-300">Caricamento…</div>
      ) : fogli.length === 0 ? (
        <div className="flex flex-1 items-center justify-center px-6 text-center text-lg text-neutral-300">
          {archivio ? "Nessun foglietto nascosto." : `Nessuna comanda aperta${dati?.reparto_nome ? ` per ${dati.reparto_nome.toLowerCase()}` : ""}.`}
        </div>
      ) : (
        <div className="flex flex-1 items-start gap-4 overflow-auto p-4" style={{ paddingBottom: "max(1rem, env(safe-area-inset-bottom))" }}>
          {fogli.map((f) => (
            <Foglietto key={f.conto_id} f={f} nuovo={eNuovo(f)} archivio={archivio} fermo={fermo}
              onVisto={() => visto(f)} onPronta={(n, v) => pronta(f, n, v)} onNascondi={(v) => nascondi(f, v)} />
          ))}
        </div>
      )}
    </div>
  );
}
