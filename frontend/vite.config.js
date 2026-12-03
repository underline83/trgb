import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { writeFileSync, readFileSync } from "fs";
import { resolve } from "path";

// Versione build — timestamp unico generato UNA volta per tutto il build
const BUILD_VERSION = String(Math.floor(Date.now() / 1000));

// APP_VERSION — letta dal file VERSION root del repo (single source of truth).
// Iniettata in index.html come __APP_VERSION__ per il footer dello splash.
function readAppVersion() {
  try {
    return readFileSync(resolve(__dirname, "..", "VERSION"), "utf-8").trim() || "0.0.0";
  } catch {
    return "0.0.0";
  }
}
const APP_VERSION = readAppVersion();

// Plugin: serve /version.json con il timestamp corrente
// - Dev mode (VPS): middleware serve la risposta dinamicamente
// - Build mode: scrive version.json nella cartella dist
function versionJsonPlugin() {
  // «revisione»: in produzione su dev server (--mode vps) cambia ogni volta che
  // un push tocca i sorgenti del frontend (2026-12-01). BUILD_VERSION da sola
  // cambia solo quando Vite riparte, quindi dopo un push normale il banner
  // «aggiornamento disponibile» non usciva mai. Con `live: true` il client
  // confronta con la revisione vista all'apertura (useUpdateChecker).
  let revisione = BUILD_VERSION;
  let live = false;
  const payload = () =>
    JSON.stringify({ version: revisione, built: new Date().toISOString(), ...(live ? { live: true } : {}) });
  return {
    name: "version-json",
    // Dev server: middleware intercetta /version.json prima di public/
    configureServer(server) {
      live = server.config.mode === "vps";
      if (live) {
        const sorgente = (f) =>
          /[\\/]frontend[\\/](src|public)[\\/]/.test(f) || /[\\/]frontend[\\/]index\.html$/.test(f);
        server.watcher.on("all", (_evento, file) => {
          if (file && sorgente(file)) revisione = `${BUILD_VERSION}.${Date.now()}`;
        });
      }
      server.middlewares.use("/version.json", (_req, res) => {
        res.setHeader("Content-Type", "application/json");
        res.setHeader("Cache-Control", "no-cache, no-store");
        res.end(payload());
      });
    },
    // Production build: scrive il file nella cartella output
    writeBundle(options) {
      const outDir = options.dir || "dist";
      writeFileSync(resolve(outDir, "version.json"), payload());
    },
  };
}

// TRGB_LOCALE — identificativo del locale (R1, sessione 60, 2026-04-28).
// Default "tregobbi" per l'osteria di Marco. Override via env VITE_TRGB_LOCALE
// quando si fa build per altri locali (es. VITE_TRGB_LOCALE=trgb npm run build).
// Vedi docs/refactor_monorepo.md §3 R1.
const TRGB_LOCALE = (process.env.VITE_TRGB_LOCALE || "tregobbi").trim() || "tregobbi";

// Plugin: sostituisce __APP_VERSION__ in index.html con il contenuto di VERSION.
// Necessario perché lo splash custom (boot-splash) è inline in index.html prima
// del JS modulo, quindi non può importare BUILD_VERSION via ES module.
function htmlVersionInjectorPlugin() {
  return {
    name: "html-version-injector",
    transformIndexHtml(html) {
      return html.replace(/__APP_VERSION__/g, APP_VERSION);
    },
  };
}

export default defineConfig(({ mode }) => ({
  plugins: [react(), versionJsonPlugin(), htmlVersionInjectorPlugin()],

  // Inietta costanti globali in tutto il codice JS
  define: {
    __BUILD_VERSION__: JSON.stringify(BUILD_VERSION),
    __TRGB_LOCALE__: JSON.stringify(TRGB_LOCALE),
  },

  // Code-splitting: un chunk vendor per libreria pesante + un chunk per modulo
  // applicativo. Cosi' il primo load scarica solo React + router + Home,
  // e ogni modulo (vini, dipendenti, ecc.) arriva on-demand via React.lazy.
  build: {
    // Aumenta warning: con recharts e xlsx la soglia 500KB e' sempre rossa
    chunkSizeWarningLimit: 900,
    rollupOptions: {
      output: {
        // Nome stabile dei chunk (cacheable con hash sul contenuto)
        chunkFileNames: "assets/[name]-[hash].js",
        manualChunks(id) {
          // --- Vendor: raggruppa librerie node_modules per peso/uso ---
          if (id.includes("node_modules")) {
            if (id.includes("recharts") || id.includes("d3-")) return "vendor-charts";
            if (id.includes("xlsx") || id.includes("exceljs")) return "vendor-xlsx";
            // 2026-12-03 — React, react-dom e react-router stanno nel chunk «vendor»
            // insieme alle altre librerie. Prima erano in «vendor-react» e
            // «vendor-router»: «vendor» importava React da «vendor-react» e
            // «vendor-react» importava da «vendor» (import circolare fra chunk) →
            // nella build «Cannot read properties of undefined (reading 'useState')»
            // e pagina bianca. Col dev server non si vedeva perché lì i chunk non
            // esistono. NON separare di nuovo React dal resto delle librerie.
            return "vendor";
          }

          // --- App: un chunk per modulo (cartella sotto src/pages/<modulo>/) ---
          const m = id.match(/\/src\/pages\/([^/]+)\//);
          if (m) return `module-${m[1]}`;

          // --- Servizi/utils condivisi: lasciamo che Rollup li metta nel chunk
          //     del modulo che li importa (nessun return = default) ---
        },
      },
    },
  },

  server: {
    host: "127.0.0.1",
    port: 5173,
    allowedHosts: ["app.tregobbi.it", "prenota.tregobbi.it"], // prenota.* = solo la pagina di prenotazione

    // 2026-12-01 — in produzione (--mode vps) niente collegamento HMR: quando
    // cadeva (iPhone in secondo piano, push) il client di Vite ricaricava la
    // pagina da solo e si perdeva il lavoro a metà. Cerotto fino a T.2b
    // (frontend statico). Dopo un push esce il banner «aggiornamento disponibile»
    // (version.json «live», vedi versionJsonPlugin) e ricarica chi sta usando.
    hmr: mode === "vps" ? false : true,
    // hmr:false da solo NON basta (verificato 2026-12-01 sul client servito):
    // il client apre comunque il WebSocket e alla caduta fa location.reload().
    // ws:false spegne il server WebSocket: il client non si collega mai, quindi
    // non ha niente da «perdere» e non ricarica. (In console resta un errore
    // «[vite] failed to connect to websocket»: è atteso.)
    ...(mode === "vps" ? { ws: false } : {}),

    watch: {
      ignored: [
        "**/.DS_Store",
        "**/.Trash/**",
        "**/.Spotlight-V100/**",
        "**/.fseventsd/**",
        "**/._*.*"
      ]
    }
  }
}));
