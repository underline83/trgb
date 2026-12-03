#!/bin/bash
# frontend_pubblica.sh — builda il frontend e lo pubblica dove nginx lo serve (T.2b, 2026-12-02).
# Lo chiamano il post-receive (a ogni push) e frontend_statico_attiva.sh (la prima volta).
# Gira sul VPS come utente marco, senza sudo.
#
# Regola: se la build fallisce NON si tocca niente → resta online la versione di prima.
# I file vecchi di assets/ restano per un po': chi ha la pagina aperta da ore trova
# ancora i suoi pezzi finché non ricarica.
#
# Valori regolabili da ambiente (o da /home/marco/trgb/.deploy_env), niente numeri fissi:
#   TRGB_FRONTEND_WWW           dove nginx legge i file        (default /var/www/trgb-app)
#   TRGB_FRONTEND_MODE          mode di Vite = quale .env usa  (default vps → frontend/.env.vps, come il dev server di prima)
#   TRGB_FRONTEND_ASSET_GIORNI  dopo quanti giorni si tolgono i pezzi vecchi (default 14)
set -euo pipefail

WORKING_DIR="${TRGB_WORKING_DIR:-/home/marco/trgb/trgb}"
WWW="${TRGB_FRONTEND_WWW:-/var/www/trgb-app}"
MODE="${TRGB_FRONTEND_MODE:-vps}"
GIORNI="${TRGB_FRONTEND_ASSET_GIORNI:-14}"
LOG="${TRGB_FRONTEND_BUILD_LOG:-/home/marco/trgb/frontend_build.log}"

if [[ ! -d "$WWW" || ! -w "$WWW" ]]; then
  echo "❌ $WWW non esiste o non è scrivibile da $(whoami)."
  exit 1
fi

cd "$WORKING_DIR/frontend"
echo "▶ Build frontend (mode $MODE)..."
if ! ./node_modules/.bin/vite build --mode "$MODE" > "$LOG" 2>&1; then
  echo "❌ Build frontend FALLITA: resta online la versione di prima. Ultime righe di $LOG:"
  tail -n 20 "$LOG"
  exit 1
fi

if [[ ! -s dist/index.html || -z "$(ls -A dist/assets 2>/dev/null)" ]]; then
  echo "❌ Build senza index.html o senza assets: non pubblico niente."
  exit 1
fi

# Controllo della build: una build che «riesce» può dare comunque pagina bianca
# (2/12/2026, import circolare fra i chunk delle librerie). Se non passa, non pubblico.
if ! node "$WORKING_DIR/tools/deploy/frontend_controlla_build.mjs" dist; then
  echo "❌ Build NON pubblicata: resta online la versione di prima."
  exit 1
fi

# 1) prima i pezzi nuovi (nomi nuovi: non toccano quelli in uso)
mkdir -p "$WWW/assets"
cp -a dist/assets/. "$WWW/assets/"
# 2) poi il resto (icone, sw.js, version.json, manifest…), tranne index.html
shopt -s dotglob nullglob
for f in dist/*; do
  nome="$(basename "$f")"
  [[ "$nome" == "assets" || "$nome" == "index.html" ]] && continue
  cp -a "$f" "$WWW/"
done
shopt -u dotglob nullglob
# 3) per ultimo index.html, con uno scambio secco: è lui che «accende» la versione nuova
cp dist/index.html "$WWW/index.html.new"
mv -f "$WWW/index.html.new" "$WWW/index.html"
# 4) via i pezzi più vecchi di $GIORNI giorni
find "$WWW/assets" -type f -mtime "+$GIORNI" -delete 2>/dev/null || true

echo "✅ Frontend pubblicato in $WWW — $(cat "$WWW/version.json" 2>/dev/null || echo 'version.json mancante')"
