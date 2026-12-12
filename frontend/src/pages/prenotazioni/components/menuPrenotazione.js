// Modulo: prenotazioni
// Il menù messo a mano su una prenotazione, scritto come il «Menù dell'evento» dei preventivi (Marco 2026-12-12:
// «fallo uscire con la stessa grafica dell'altro menu»): una riga «Menù Nome — prezzo a persona», poi i piatti col pallino.
// Le righe TUTTE MAIUSCOLE del testo sono le portate: qui non si scrivono, come nel menù dell'evento (se sotto non hanno piatti, sono loro il piatto).
const maiuscola = (r) => r === r.toUpperCase() && /\p{L}/u.test(r);

export function testoMenuPrenotazione(p) {
  if (!p?.menu_nome || !(p.menu_testo || p.menu_prezzo)) return "";
  const nome = /^men[uù](\s|$)/i.test(p.menu_nome.trim()) ? p.menu_nome.trim() : `Menù ${p.menu_nome.trim()}`;
  const righe = String(p.menu_testo || "").split("\n").map((r) => r.trim()).filter(Boolean);
  const piatti = [];
  righe.forEach((r, i) => {
    if (maiuscola(r)) {
      // Una portata senza piatti sotto (es. «STUZZICHINI») è lei il piatto
      const dopo = righe[i + 1];
      if (!dopo || maiuscola(dopo)) piatti.push(`• ${r.charAt(0)}${r.slice(1).toLowerCase()}`);
      return;
    }
    piatti.push(`• ${r.replace(/^[•\-–]\s*/, "")}`);
  });
  return [`${nome}${p.menu_prezzo ? ` — ${p.menu_prezzo} a persona` : ""}`, ...piatti].join("\n");
}

// Il menù di una prenotazione, da qualunque parte arrivi: preventivo confermato (menu_evento) o messo a mano.
export function menuDellaPrenotazione(p) {
  return String(p?.menu_evento || "").trim() || testoMenuPrenotazione(p);
}

// Messaggio WhatsApp per lo staff (Marco 2026-12-12): il menù e i dettagli importanti di quel tavolo.
// Solo righe che hanno qualcosa da dire. Il grassetto è quello di WhatsApp (*…*).
export function messaggioStaff(p) {
  const d = new Date(`${p.data_pasto}T12:00:00`);
  const giorno = Number.isNaN(d.getTime()) ? p.data_pasto : d.toLocaleDateString("it-IT", { weekday: "short", day: "numeric", month: "short" });
  const nome = p.persona_nome || [p.nome, p.cognome].filter(Boolean).join(" ") || "Senza nome";
  const allergie = [p.allergie_segnalate, p.allergie, p.restrizioni_dietetiche].map((x) => String(x || "").trim()).filter(Boolean);
  const menu = menuDellaPrenotazione(p);
  const righe = [
    `*${giorno} · ore ${String(p.ora_pasto || "").slice(0, 5)}${p.tavolo ? ` · tavolo ${String(p.tavolo).replace(/,/g, "+")}` : ""}*`,
    `${nome} · ${p.pax} persone`,
    p.occasione ? `🎉 ${p.occasione}` : "",
    allergie.length ? `⚠️ *Allergie / restrizioni:* ${[...new Set(allergie)].join(" · ")}` : "",
    p.seggioloni ? `Seggioloni: ${p.seggioloni}` : "",
    p.tavolo_esterno === 1 ? "Tavolo esterno" : "",
    menu ? `\n🍽️ ${menu}` : "",
    p.nota_ristorante ? `\n📝 ${String(p.nota_ristorante).trim()}` : "",
    p.nota_cliente ? `💬 Richiesta del cliente: ${String(p.nota_cliente).trim()}` : "",
  ];
  return righe.filter(Boolean).join("\n");
}
