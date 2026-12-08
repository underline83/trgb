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

// Plugin: serve /version.json con il timestamp della build
// - Dev (solo sul Mac, `npm run dev`): il middleware risponde al volo
// - Build (produzione, dal 2026-12-02 frontend statico): scrive version.json in dist
// 2026-12-08 — tolta la «revisione live» del 2026-12-01: serviva quando in
// produzione girava il dev server di Vite (--mode vps). Ora ogni push fa una
// build nuova, quindi `version` cambia da sola e il banner «aggiornamento
// disponibile» torna al confronto semplice su `version`.
function versionJsonPlugin() {
  const payload = () => JSON.stringify({ version: BUILD_VERSION, built: new Date().toISOString() });
  return {
    name: "version-json",
    configureServer(server) {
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

export default defineConfig(() => ({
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

  // Dev server: solo sul Mac. In produzione nginx serve la build statica
  // (/var/www/trgb-app); il cerotto HMR del 2026-12-01 per --mode vps è stato
  // tolto il 2026-12-08 con lo spegnimento di Vite sul VPS.
  server: {
    host: "127.0.0.1",
    port: 5173,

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
