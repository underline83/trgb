// Modulo: dipendenti (sotto-modulo buste-paga) — [core]
// @version: v1.0 — «Abbina o crea i mancanti» dell'ELAB, un'azione sola (2026-12-12)
//
// Le righe dell'ELAB (costi del personale) rimaste senza dipendente si sistemano in due
// passi, sempre nello stesso ordine: 1) si riprova l'abbinamento (ex dipendenti compresi),
// 2) per chi resta fuori si crea un segnaposto in anagrafica, dopo conferma con l'elenco.
// Fino al 12/12/2026 erano due pulsanti fissi nella testata di Buste Paga («Re-match
// dipendenti», «Crea mancanti»); ora l'azione compare solo dove serve: nel riepilogo
// dell'import ELAB quando ci sono dei non abbinati, e in Impostazioni › Stato import paghe
// per le righe orfane dei mesi vecchi.
import React, { useState } from "react";
import { API_BASE, apiFetch } from "../../config/api";
import { Btn } from "../../components/ui";

export async function abbinaOCreaMancanti() {
  // 1) re-match: non crea niente, collega soltanto
  const pre = await apiFetch(`${API_BASE}/dipendenti/buste-paga/rematch-consuntivo`, { method: "POST" });
  if (!pre.ok) throw new Error(`Abbinamento non riuscito (${pre.status})`);
  const esito = await pre.json();
  const fuori = [...new Set(esito.ancora_non_abbinati || [])];
  if (fuori.length === 0) {
    return { abbinati: esito.abbinati_ora || 0, creati: [], messaggio:
      esito.abbinati_ora > 0
        ? `Abbinate ${esito.abbinati_ora} righe. Non resta fuori nessuno.`
        : "Tutte le righe dell'ELAB sono già abbinate a un dipendente." };
  }
  // 2) segnaposto per chi resta fuori, solo dopo conferma
  const ok = window.confirm(
    (esito.abbinati_ora > 0 ? `Abbinate ${esito.abbinati_ora} righe.\n\n` : "") +
    `Restano fuori ${fuori.length} persone che non sono in anagrafica:\n\n` + fuori.join("\n") +
    "\n\nCreo un segnaposto per ciascuna (non attivo, da completare in Anagrafica)?"
  );
  if (!ok) return { abbinati: esito.abbinati_ora || 0, creati: [], fuori, messaggio: null };
  const res = await apiFetch(`${API_BASE}/dipendenti/buste-paga/auto-create-mancanti`, { method: "POST" });
  if (!res.ok) throw new Error(`Creazione non riuscita (${res.status})`);
  const json = await res.json();
  const creati = json.creati || [];
  let messaggio = `Creati ${creati.length} segnaposto, ${json.record_collegati} righe collegate.`;
  if (creati.length > 0) {
    messaggio += "\n\nDa rivedere in Anagrafica:\n" + creati.map(c => `  • ${c.codice}: ${c.cognome_nome}`).join("\n");
  }
  return { abbinati: esito.abbinati_ora || 0, creati, messaggio };
}

export default function AbbinaMancantiElab({ onFatto, size = "sm" }) {
  const [lavora, setLavora] = useState(false);
  const vai = async () => {
    setLavora(true);
    try {
      const r = await abbinaOCreaMancanti();
      if (r.messaggio) window.alert(r.messaggio);
      if (onFatto) onFatto(r);
    } catch (e) {
      window.alert(e.message || "Errore di rete");
    } finally {
      setLavora(false);
    }
  };
  return (
    <Btn variant="chip" tone="violet" size={size} loading={lavora} onClick={vai}>
      🔗 Abbina o crea i mancanti
    </Btn>
  );
}
