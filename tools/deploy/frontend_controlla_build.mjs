// frontend_controlla_build.mjs — controllo della build PRIMA di pubblicarla (2026-12-03).
// Uso:  node tools/deploy/frontend_controlla_build.mjs frontend/dist
// Esce con 1 se fra i chunk c'è un import circolare che passa da un chunk «vendor*».
//
// Perché: il 2/12/2026 la prima build statica dava pagina bianca. «vendor» importava
// React da «vendor-react» e «vendor-react» importava da «vendor»: il primo dei due a
// partire trovava l'altro ancora vuoto («Cannot read properties of undefined (reading
// 'useState')»). La build «riusciva» lo stesso: serve un controllo a parte.
// I giri fra chunk dell'app (module-cucina ↔ module-ricette…) non fanno danno, perché
// lì le cose importate si usano dentro i componenti e non al caricamento: non li blocco.
// Nessuna dipendenza: solo node.
import fs from "fs";
import path from "path";

const dist = process.argv[2];
const assets = path.join(dist || "", "assets");
if (!dist || !fs.existsSync(assets)) {
  console.error(`❌ Cartella della build non trovata: ${assets}`);
  process.exit(1);
}
const grafo = {};
for (const f of fs.readdirSync(assets).filter((f) => f.endsWith(".js"))) {
  const s = fs.readFileSync(path.join(assets, f), "utf-8");
  const dip = new Set();
  for (const m of s.matchAll(/(?:from|import)\s*"\.\/([^"]+\.js)"/g)) dip.add(m[1]);
  grafo[f] = [...dip].filter((d) => d !== f);
}
const cicli = new Set();
const visita = (n, strada) => {
  for (const m of grafo[n] || []) {
    const i = strada.indexOf(m);
    if (i >= 0) {
      const giro = strada.slice(i);
      if (giro.some((x) => x.startsWith("vendor"))) cicli.add([...giro].sort().join(" ↔ "));
    } else if (strada.length < 20) visita(m, [...strada, m]);
  }
};
for (const n of Object.keys(grafo)) visita(n, [n]);

if (cicli.size) {
  console.error("❌ Import circolare fra chunk di librerie: questa build darebbe pagina bianca.");
  for (const c of cicli) console.error("   " + c);
  console.error("   Guarda manualChunks in frontend/vite.config.js (React deve stare nel chunk «vendor»).");
  process.exit(1);
}
console.log(`✅ Controllo build: ${Object.keys(grafo).length} chunk, nessun import circolare fra le librerie.`);
