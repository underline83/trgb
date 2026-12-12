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
