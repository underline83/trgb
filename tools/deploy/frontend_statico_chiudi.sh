#!/usr/bin/env bash
# T.2b Fase 4 (2026-12-08) — spegne per sempre il dev server di Vite sul VPS.
# Da lanciare UNA volta sul VPS, DOPO il push che porta l'hook v2.2:
#   ssh -t trgb 'bash /home/marco/trgb/trgb/tools/deploy/frontend_statico_chiudi.sh'
# Chiede la password di sudo (solo per «systemctl disable --now trgb-frontend»).
# Prima controlla, poi tocca: se un controllo iniziale fallisce non cambia niente.
# Per riaccendere Vite: sudo systemctl enable --now trgb-frontend
set -euo pipefail

TRGB_BASE="${TRGB_BASE:-/home/marco/trgb}"
WORKING_DIR="$TRGB_BASE/trgb"
HOOK="$TRGB_BASE/trgb.git/hooks/post-receive"
HOOK_NUOVO="$WORKING_DIR/tools/deploy/post-receive.new.sh"
WWW="${TRGB_FRONTEND_WWW:-/var/www/trgb-app}"
TS="$(date +%Y%m%d_%H%M%S)"
BAK="$TRGB_BASE/frontend_statico_bak_chiusura_$TS"

codice() { curl -s -o /dev/null -m 15 -w '%{http_code}' "$1" || true; }
fermati() { echo "⛔ $1"; echo "   Non ho cambiato niente."; exit 1; }

echo "▶ Controlli prima di toccare"
[[ -f "$WWW/index.html" ]] || fermati "manca $WWW/index.html: il frontend statico non è pubblicato"
[[ "$(codice https://app.tregobbi.it/)" == "200" ]] || fermati "app.tregobbi.it non risponde 200"
[[ "$(codice https://prenota.tregobbi.it/)" == "200" ]] || fermati "prenota.tregobbi.it non risponde 200"
if grep -rlE '127\.0\.0\.1:5173|localhost:5173' /etc/nginx/sites-enabled/ 2>/dev/null; then
  fermati "un sito di nginx (qui sopra) manda ancora a Vite sulla 5173"
fi
[[ -f "$HOOK_NUOVO" ]] || fermati "manca $HOOK_NUOVO"
if grep -qE '^[^#]*restart trgb-frontend' "$HOOK_NUOVO"; then
  fermati "l'hook nel repo riavvia ancora trgb-frontend: manca il push con l'hook v2.2"
fi
echo "  ✅ tutto a posto"

echo "▶ Copia di sicurezza dell'hook in $BAK"
mkdir -p "$BAK"
cp "$HOOK" "$BAK/post-receive"

echo "▶ Installo l'hook v2.2 (riavvia solo il backend)"
cp "$HOOK_NUOVO" "$HOOK"
chmod +x "$HOOK"

echo "▶ Spengo e disattivo trgb-frontend (Vite) — serve la password di sudo"
sudo systemctl disable --now trgb-frontend

sleep 2
ESITO=0
controlla() {
  if eval "$2"; then echo "  ✅ $1"; else echo "  ❌ $1"; ESITO=1; fi
}
echo "▶ Controlli dopo"
controlla "Vite spento"                                '! systemctl is-active --quiet trgb-frontend'
controlla "Vite non riparte al riavvio del server"     '! systemctl is-enabled --quiet trgb-frontend 2>/dev/null'
controlla "porta 5173 libera"                          '! ss -ltn 2>/dev/null | grep -q ":5173 "'
controlla "app.tregobbi.it risponde"                   '[[ "$(codice https://app.tregobbi.it/)" == "200" ]]'
controlla "app.tregobbi.it/version.json risponde"      '[[ "$(codice https://app.tregobbi.it/version.json)" == "200" ]]'
controlla "prenota.tregobbi.it risponde"               '[[ "$(codice https://prenota.tregobbi.it/)" == "200" ]]'
controlla "backend risponde (trgb.tregobbi.it)"        '[[ "$(codice https://trgb.tregobbi.it/auth/tiles)" == "200" ]]'
controlla "backend acceso"                             'systemctl is-active --quiet trgb-backend'

echo ""
if [[ "$ESITO" == "0" ]]; then
  echo "✅ Fatto: Vite è spento. Il gestionale gira solo sui file statici."
else
  echo "⚠️  Qualche controllo è rosso. Per riaccendere Vite:"
  echo "    sudo systemctl enable --now trgb-frontend"
  echo "    cp $BAK/post-receive $HOOK"
fi
exit "$ESITO"
