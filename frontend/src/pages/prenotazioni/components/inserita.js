// Modulo: prenotazioni
// @version: v1.0 — quando e da chi è stata inserita una prenotazione: un posto solo per Archivio e Servizio (2026-12-08)
// Legge `data_prenotazione` (per TheFork è il momento in cui il cliente ha prenotato) e `creato_da`.

const giornoLocale = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

// «05/12/2026 18:46» — per le tabelle
export const inseritaIl = (quando) => {
  if (!quando) return "—";
  const [g, o] = String(quando).split(/[ T]/);
  const [a, m, d] = g.split("-");
  return `${d}/${m}/${a}${o ? ` ${o.slice(0, 5)}` : ""}`;
};

// «oggi alle 10:32» · «ieri alle 18:46» · «sab 5 dic alle 18:46» (con l'anno se non è questo) — per la scheda in sala
export const inseritaQuando = (quando) => {
  if (!quando) return "";
  const [g, o] = String(quando).split(/[ T]/);
  const [a, m, d] = g.split("-").map(Number);
  if (!a || !m || !d) return "";
  const ora = o ? ` alle ${o.slice(0, 5)}` : "";
  const oggi = new Date();
  const ieri = new Date(oggi.getFullYear(), oggi.getMonth(), oggi.getDate() - 1);
  if (g === giornoLocale(oggi)) return `oggi${ora}`;
  if (g === giornoLocale(ieri)) return `ieri${ora}`;
  const quandoD = new Date(a, m - 1, d);
  const testo = quandoD.toLocaleDateString("it-IT", { weekday: "short", day: "numeric", month: "short", ...(a !== oggi.getFullYear() ? { year: "numeric" } : {}) });
  return `${testo}${ora}`;
};

export const inseritaDa = (p) => {
  if (p.creato_da === "thefork-api") return "da TheFork";
  if (p.creato_da === "sito") return "dal sito";
  if (p.creato_da) return `da ${p.creato_da}`;
  return p.fonte === "thefork" || p.fonte === "widget" ? "da TheFork" : "";
};
