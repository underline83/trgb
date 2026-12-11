// @version: v1.1 — autorizzazioni di Claude: «in uso» o «ferma da N giorni» e quando scade; Q: «nessuna chiamata dal…» al posto di «mai» (2026-12-11)
// v1.0 — pannello «Connettore»: chi è collegato, accessi esterni (nuovo, modifica, revoca), registro delle chiamate (2026-12-11)
// Modulo: platform (M.K). Impostazioni Sistema › Connettore, solo superadmin.
// Decisione di Marco dell'11/12/2026: il pannello del connettore MCP sta dentro TRGB.
// Backend: app/routers/connettore_router.py (/connettore/…). Doc: docs/connettore_accessi_esterni.md
import React, { useEffect, useState, useCallback } from "react";
import { API_BASE, apiFetch } from "../../config/api";
import { Btn, StatusBadge, Modal, FieldLabel } from "../../components/ui";

const CARD = "bg-white rounded-[14px] shadow-[0_2px_10px_rgba(0,0,0,.06)] border border-neutral-200 p-5";
const CAMPO = "w-full border border-neutral-300 rounded-lg px-3 py-2 text-sm";
const ETICHETTA = "text-[11px] uppercase tracking-wider text-neutral-400";

const PERIODI = [[1, "Ultime 24 ore"], [7, "7 giorni"], [30, "30 giorni"]];
const FILTRI = [
  ["tutti", "Tutti", {}],
  ["esterni", "Solo esterni", { solo_esterni: true }],
  ["scritture", "Scritture", { solo_scritture: true }],
  ["negate", "Negate", { esito: "negato" }],
  ["errori", "Errori", { esito: "errore" }],
];
const ESITO = { ok: ["success", "Ok"], errore: ["warning", "Errore"], negato: ["danger", "Negata"] };
// Aree che aprono più di quello che il nome fa pensare: lo si dice accanto alla spunta.
const AVVISI_AREA = {
  lettore: "Apre in lettura TUTTO il gestionale: buste paga, banca, fatture, clienti.",
  posta: "Comprende le caselle personali di chi autorizza (per esempio la tua).",
};

function quando(iso) {
  if (!iso) return "mai";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("it-IT", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
}

// Da quanti giorni di calendario non viene usata: 0 = oggi, null = mai usata.
function giorniFerma(iso) {
  if (!iso) return null;
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return null;
  const mezzanotte = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  return Math.max(0, Math.round((mezzanotte(new Date()) - mezzanotte(d)) / 86400000));
}

function giorno(aaaammgg) {
  if (!aaaammgg) return "";
  const [a, m, g] = aaaammgg.split("-");
  return `${g}/${m}/${a}`;
}

async function chiedi(percorso, opzioni = {}) {
  const r = await apiFetch(`${API_BASE}${percorso}`, {
    ...opzioni,
    headers: { "Content-Type": "application/json", ...(opzioni.headers || {}) },
  });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof d.detail === "string" ? d.detail : "Non riuscito");
  return d;
}

export default function ConnettoreImpostazioni() {
  const [quadro, setQuadro] = useState(null);
  const [errore, setErrore] = useState("");
  const [scheda, setScheda] = useState(null);          // null | {} (nuovo) | accesso (modifica)
  const [chiusi, setChiusi] = useState(false);
  const [filtroAccesso, setFiltroAccesso] = useState(null);

  const carica = useCallback(() => {
    chiedi("/connettore/")
      .then((d) => { setQuadro(d); setErrore(""); })
      .catch((e) => setErrore(e.message || "Non riesco a leggere il connettore"));
  }, []);
  useEffect(() => { carica(); }, [carica]);

  async function revocaAccesso(a) {
    if (!window.confirm(`Chiudere l'accesso «${a.nome}»?\nDalla prossima chiamata non apre più niente. Non si riapre: se serve se ne crea uno nuovo.`)) return;
    try {
      await chiedi(`/connettore/accessi/${a.id}/revoca`, { method: "POST", body: JSON.stringify({}) });
      carica();
    } catch (e) { setErrore(e.message); }
  }

  async function revocaAutorizzazione(x) {
    if (!window.confirm(`Chiudere questa autorizzazione di ${x.username}?\nChi la usa dovrà farsi autorizzare di nuovo con utente e PIN.`)) return;
    try {
      await chiedi(`/connettore/autorizzazioni/${encodeURIComponent(x.famiglia)}/revoca`, { method: "POST" });
      carica();
    } catch (e) { setErrore(e.message); }
  }

  if (!quadro) {
    return <div className={CARD}><p className="text-sm text-neutral-500">{errore || "Carico il connettore…"}</p></div>;
  }

  const attivi = quadro.accessi.filter((a) => a.attivo);
  const spenti = quadro.accessi.filter((a) => !a.attivo);

  return (
    <div className="space-y-5">
      <div className={CARD}>
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
          <div>
            <h3 className="text-base font-semibold text-brand-ink">🔌 Connettore</h3>
            <p className="text-sm text-neutral-500 mt-1">
              Chi entra nel gestionale da fuori: Claude, Q e i servizi esterni che ammetti tu.
              Un servizio esterno si collega a questo indirizzo:
            </p>
            <p className="font-mono text-xs text-neutral-700 mt-1 break-all">{API_BASE}/mcp</p>
          </div>
          <Btn size="md" onClick={() => setScheda({})} className="self-start shrink-0">+ Nuovo accesso</Btn>
        </div>
        {errore && <p className="text-sm text-brand-red mt-3">{errore}</p>}
      </div>

      <div className={CARD}>
        <div className={`${ETICHETTA} mb-2`}>Chi è collegato</div>
        <div className="space-y-2">
          {quadro.claude.map((x) => {
            const ferma = giorniFerma(x.ultimo_uso);
            return (
              <div key={x.famiglia} className="border border-neutral-200 rounded-xl p-3 flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-sm font-semibold text-neutral-800">Claude · {x.username}</span>
                    <StatusBadge tone="neutral">Pieno</StatusBadge>
                    {ferma === 0 && <StatusBadge tone="success">In uso oggi</StatusBadge>}
                    {ferma !== null && ferma > 0 && (
                      <StatusBadge tone="warning">Ferma da {ferma} {ferma === 1 ? "giorno" : "giorni"}</StatusBadge>
                    )}
                    {ferma === null && <StatusBadge tone="warning">Mai usata</StatusBadge>}
                  </div>
                  <p className="text-xs text-neutral-500 mt-0.5">
                    {x.client} · dal {quando(x.dal)} · ultimo uso {quando(x.ultimo_uso)}
                    {x.scade ? ` · se resta ferma si chiude da sola il ${quando(x.scade)}` : ""}
                  </p>
                </div>
                <Btn variant="secondary" size="sm" onClick={() => revocaAutorizzazione(x)}>Revoca</Btn>
              </div>
            );
          })}
          {quadro.q.configurato && (
            <div className="border border-neutral-200 rounded-xl p-3">
              <div className="flex items-center gap-2">
                <span className="text-sm font-semibold text-neutral-800">Q</span>
                <StatusBadge tone="neutral">Pieno</StatusBadge>
              </div>
              <p className="text-xs text-neutral-500 mt-0.5">
                Entra con la sua chiave ·{" "}
                {quadro.q.ultimo_uso
                  ? `ultimo uso ${quando(quadro.q.ultimo_uso)}`
                  : `nessuna chiamata${quadro.registro_dal ? ` dal ${quando(quadro.registro_dal)}, da quando c'è il registro` : ""}`}
                {" "}· si chiude togliendo la chiave sul server
              </p>
            </div>
          )}
          {attivi.map((a) => (
            <div key={a.id} className="border border-blue-200 rounded-xl p-3">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-sm font-semibold text-neutral-800">{a.nome}</span>
                <StatusBadge tone="brand">{a.livello_nome}</StatusBadge>
                {a.autorizzazioni_aperte === 0 && <StatusBadge tone="warning">Non ancora collegato</StatusBadge>}
              </div>
              <p className="text-xs text-neutral-500 mt-0.5">
                Creato da {a.creato_da} il {quando(a.creato_il)}
                {a.scade_il ? ` · scade il ${giorno(a.scade_il)}` : " · senza scadenza"}
                {a.autorizzazioni_aperte > 0 ? ` · ultimo uso ${quando(a.ultimo_uso)}` : ""}
              </p>
              <div className="flex flex-wrap gap-1.5 mt-2">
                {a.aree.map((k) => (
                  <span key={k} className="text-xs px-2 py-0.5 rounded-md border border-neutral-300 text-neutral-700">{k}</span>
                ))}
              </div>
              <p className="font-mono text-[11px] text-neutral-400 mt-2 break-all">{a.ritorni.join(" · ")}</p>
              {a.note && <p className="text-xs text-neutral-600 mt-1">{a.note}</p>}
              <div className="flex flex-wrap gap-2 mt-3">
                <Btn variant="secondary" size="sm" onClick={() => setFiltroAccesso(a)}>Cosa ha fatto</Btn>
                <Btn variant="secondary" size="sm" onClick={() => setScheda(a)}>Modifica</Btn>
                <Btn variant="danger" size="sm" onClick={() => revocaAccesso(a)}>Revoca</Btn>
              </div>
            </div>
          ))}
          {quadro.claude.length === 0 && !quadro.q.configurato && attivi.length === 0 && (
            <p className="text-sm text-neutral-400">Nessuno è collegato.</p>
          )}
        </div>
        {spenti.length > 0 && (
          <div className="mt-3">
            <button type="button" onClick={() => setChiusi(!chiusi)} className="text-xs text-neutral-500 underline">
              {chiusi ? "Nascondi" : "Mostra"} gli accessi chiusi ({spenti.length})
            </button>
            {chiusi && (
              <ul className="mt-2 space-y-1 text-xs text-neutral-500">
                {spenti.map((a) => (
                  <li key={a.id}>
                    <button type="button" className="underline" onClick={() => setFiltroAccesso(a)}>{a.nome}</button>
                    {a.revocato_il
                      ? ` · revocato da ${a.revocato_da || "?"} il ${quando(a.revocato_il)}${a.motivo ? ` (${a.motivo})` : ""}`
                      : ` · scaduto il ${giorno(a.scade_il)}`}
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>

      <Registro accesso={filtroAccesso} togliAccesso={() => setFiltroAccesso(null)} />

      {scheda && (
        <SchedaAccesso
          accesso={scheda.id ? scheda : null}
          aree={quadro.aree}
          chiudi={() => setScheda(null)}
          fatto={() => { setScheda(null); carica(); }}
        />
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// REGISTRO — ogni chiamata a uno strumento, di Claude, di Q e degli esterni
// ---------------------------------------------------------------------------
function Registro({ accesso, togliAccesso }) {
  const [giorni, setGiorni] = useState(1);
  const [filtro, setFiltro] = useState("tutti");
  const [dati, setDati] = useState(null);
  const [errore, setErrore] = useState("");
  const [aperta, setAperta] = useState(null);

  const carica = useCallback(() => {
    const extra = (FILTRI.find((f) => f[0] === filtro) || FILTRI[0])[2];
    const q = new URLSearchParams({ giorni: String(giorni), limite: "100" });
    Object.entries(extra).forEach(([k, v]) => q.set(k, String(v)));
    if (accesso) q.set("accesso_id", String(accesso.id));
    chiedi(`/connettore/registro/?${q.toString()}`)
      .then((d) => { setDati(d); setErrore(""); })
      .catch((e) => setErrore(e.message || "Non riesco a leggere il registro"));
  }, [giorni, filtro, accesso]);
  useEffect(() => { carica(); }, [carica]);

  const chip = (attivo) =>
    `px-3 py-1.5 rounded-lg text-xs font-medium border transition ${attivo
      ? "bg-neutral-800 text-white border-neutral-800"
      : "bg-white text-neutral-600 border-neutral-300 hover:bg-neutral-50"}`;

  return (
    <div className={CARD}>
      <div className="flex items-center justify-between gap-3 flex-wrap">
        <div className={ETICHETTA}>Registro</div>
        <div className="flex items-center gap-2">
          <select value={giorni} onChange={(e) => setGiorni(Number(e.target.value))}
            className="border border-neutral-300 rounded-lg px-2 py-1.5 text-xs">
            {PERIODI.map(([n, nome]) => <option key={n} value={n}>{nome}</option>)}
          </select>
          <Btn variant="ghost" size="sm" onClick={carica}>Aggiorna</Btn>
        </div>
      </div>

      <div className="flex flex-wrap gap-1.5 mt-3">
        {FILTRI.map(([k, nome]) => (
          <button key={k} type="button" className={chip(filtro === k)} onClick={() => setFiltro(k)}>{nome}</button>
        ))}
        {accesso && (
          <button type="button" className={chip(true)} onClick={togliAccesso}>{accesso.nome} ✕</button>
        )}
      </div>

      {errore && <p className="text-sm text-brand-red mt-3">{errore}</p>}
      {dati && (
        <>
          {dati.riepilogo.length > 0 && (
            <div className="mt-4 space-y-1">
              {dati.riepilogo.map((r, i) => (
                <div key={i} className="flex items-center justify-between gap-2 text-xs text-neutral-600">
                  <span className="font-medium text-neutral-800 truncate">
                    {r.accesso_nome ? `${r.accesso_nome} (${r.chi || "?"})` : (r.chi || "—")}
                  </span>
                  <span className="shrink-0">
                    {r.chiamate} chiamate · {r.scritture} scritture
                    {r.negate > 0 ? ` · ${r.negate} negate` : ""}{r.errori > 0 ? ` · ${r.errori} errori` : ""}
                  </span>
                </div>
              ))}
            </div>
          )}
          <p className="text-xs text-neutral-400 mt-3">
            {dati.quante === 0 ? "Nessuna chiamata con questi filtri."
              : dati.quante > dati.mostrate ? `Le ultime ${dati.mostrate} di ${dati.quante}.` : `${dati.quante} chiamate.`}
          </p>
          <ul className="mt-1 divide-y divide-neutral-100">
            {dati.chiamate.map((c) => {
              const [tono, nome] = ESITO[c.esito] || ["neutral", c.esito];
              return (
                <li key={c.id} className="py-2">
                  <button type="button" className="w-full text-left flex items-start justify-between gap-3"
                    onClick={() => setAperta(aperta === c.id ? null : c.id)}>
                    <span className="min-w-0">
                      <span className="block text-sm text-neutral-800 truncate">
                        {c.accesso_nome ? `${c.accesso_nome} · ` : ""}{c.chi || "—"} ·{" "}
                        <span className="font-mono text-xs">{c.strumento}</span>
                      </span>
                      <span className="block text-xs text-neutral-500 truncate">
                        {quando(c.quando)}{c.scrive ? " · scrive" : ""}{c.dettaglio ? ` · ${c.dettaglio}` : ""}
                      </span>
                    </span>
                    <StatusBadge tone={tono} className="shrink-0">{nome}</StatusBadge>
                  </button>
                  {aperta === c.id && (
                    <pre className="mt-2 text-[11px] text-neutral-600 bg-neutral-50 rounded-lg p-2 whitespace-pre-wrap break-all">
                      {c.argomenti ? JSON.stringify(c.argomenti, null, 2) : "Nessun argomento."}
                      {typeof c.ms === "number" ? `\n${c.ms} ms · area ${c.area || "—"}` : ""}
                    </pre>
                  )}
                </li>
              );
            })}
          </ul>
        </>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// SCHEDA — nuovo accesso esterno, o modifica di uno attivo
// ---------------------------------------------------------------------------
function SchedaAccesso({ accesso, aree, chiudi, fatto }) {
  const [nome, setNome] = useState(accesso?.nome || "");
  const [ritorni, setRitorni] = useState((accesso?.ritorni || []).join("\n"));
  const [scelte, setScelte] = useState(accesso?.aree || []);
  const [scade, setScade] = useState(accesso?.scade_il || "");
  const [note, setNote] = useState(accesso?.note || "");
  const [errore, setErrore] = useState("");
  const [salvo, setSalvo] = useState(false);

  const cambia = (k) => setScelte(scelte.includes(k) ? scelte.filter((x) => x !== k) : [...scelte, k]);

  async function salva() {
    setErrore("");
    const indirizzi = ritorni.split(/\s+/).map((x) => x.trim()).filter(Boolean);
    if (!accesso && !nome.trim()) { setErrore("Serve un nome."); return; }
    if (indirizzi.length === 0) { setErrore("Serve l'indirizzo di ritorno: lo dà il servizio che si collega."); return; }
    if (scelte.length === 0) { setErrore("Scegli almeno un'area."); return; }
    setSalvo(true);
    try {
      if (accesso) {
        await chiedi(`/connettore/accessi/${accesso.id}`, {
          method: "PUT",
          body: JSON.stringify({ aree: scelte, ritorni: indirizzi, note,
                                 ...(scade ? { scade_il: scade } : { togli_scadenza: true }) }),
        });
      } else {
        await chiedi("/connettore/accessi/", {
          method: "POST",
          body: JSON.stringify({ nome: nome.trim(), ritorni: indirizzi, aree: scelte,
                                 scade_il: scade || null, note: note || null }),
        });
      }
      fatto();
    } catch (e) {
      setErrore(e.message || "Non riuscito");
    } finally {
      setSalvo(false);
    }
  }

  return (
    <Modal open onClose={chiudi} size="md"
      title={accesso ? `Modifica «${accesso.nome}»` : "Nuovo accesso esterno"}
      subtitle="Sola lettura. Non apre niente finché il servizio non si collega e tu non lo autorizzi con utente e PIN."
      footer={
        <>
          <Btn variant="secondary" onClick={chiudi}>Annulla</Btn>
          <Btn onClick={salva} loading={salvo}>{accesso ? "Salva" : "Crea accesso"}</Btn>
        </>
      }>
      <div className="space-y-4">
        {!accesso && (
          <FieldLabel label="Nome" hint="Si legge sulla pagina di autorizzazione e nel registro.">
            <input className={CAMPO} value={nome} maxLength={60} onChange={(e) => setNome(e.target.value)} placeholder="Agente contabilità" />
          </FieldLabel>
        )}
        <FieldLabel label="Indirizzo di ritorno" hint="Https, esatto: lo dichiara il servizio quando si collega. Uno per riga.">
          <textarea className={`${CAMPO} font-mono text-xs`} rows={2} value={ritorni}
            onChange={(e) => setRitorni(e.target.value)} placeholder="https://servizio.esempio.com/oauth/callback" />
        </FieldLabel>
        <div>
          <div className={`${ETICHETTA} mb-1`}>Aree che può leggere</div>
          <div className="space-y-1.5">
            {Object.entries(aree).map(([k, descrizione]) => (
              <label key={k} className="flex items-start gap-2 text-sm text-neutral-700 min-h-[32px]">
                <input type="checkbox" className="mt-1" checked={scelte.includes(k)} onChange={() => cambia(k)} />
                <span>
                  <span className="font-medium">{k}</span>
                  <span className="text-neutral-500"> · {descrizione.split(":")[0]}</span>
                  {AVVISI_AREA[k] && scelte.includes(k) && (
                    <span className="block text-xs text-amber-700">{AVVISI_AREA[k]}</span>
                  )}
                </span>
              </label>
            ))}
          </div>
        </div>
        <FieldLabel label="Scadenza" hint="Ultimo giorno valido. Vuoto = senza scadenza.">
          <input type="date" className={CAMPO} value={scade} onChange={(e) => setScade(e.target.value)} />
        </FieldLabel>
        <FieldLabel label="Note" hint="A cosa serve, chi lo usa.">
          <input className={CAMPO} value={note} onChange={(e) => setNote(e.target.value)} />
        </FieldLabel>
        {errore && <p className="text-sm text-brand-red">{errore}</p>}
      </div>
    </Modal>
  );
}
