#!/bin/bash
# frontend_statico_attiva.sh — il passaggio del frontend da Vite dev a file statici (T.2b).
# Si lancia UNA volta, dal Mac:   ssh -t trgb 'bash /home/marco/trgb/trgb/tools/deploy/frontend_statico_attiva.sh'
# Chiede la password di sudo (cartella /var/www e nginx). Vite NON viene toccato: resta
# acceso su 5173 come riserva. Per tornare com'era: frontend_statico_indietro.sh
set -euo pipefail

TRGB_BASE="/home/marco/trgb"
WORKING_DIR="$TRGB_BASE/trgb"
WWW="/var/www/trgb-app"
HOOK="$TRGB_BASE/trgb.git/hooks/post-receive"
TS="$(date +%Y%m%d_%H%M%S)"
BAK="$TRGB_BASE/frontend_statico_bak_$TS"
NGINX_APP="/etc/nginx/sites-available/app.tregobbi.it.conf"
NGINX_PRENOTA="/etc/nginx/sites-available/prenota.tregobbi.it"

echo "── 1/6 Cartella dei file ($WWW)"
sudo mkdir -p "$WWW"
sudo chown marco:marco "$WWW"

echo "── 2/6 Prima build e pubblicazione"
bash "$WORKING_DIR/tools/deploy/frontend_pubblica.sh"

echo "── 3/6 Copia di sicurezza in $BAK"
mkdir -p "$BAK"
sudo cp "$NGINX_APP" "$BAK/app.tregobbi.it.conf"
sudo cp "$NGINX_PRENOTA" "$BAK/prenota.tregobbi.it"
cp "$HOOK" "$BAK/post-receive"
sudo chown -R marco:marco "$BAK"
echo "$BAK" > "$TRGB_BASE/frontend_statico_bak_ultimo"

echo "── 4/6 Config nginx nuove"
sudo cp "$WORKING_DIR/deploy/sites/app.tregobbi.it/nginx.conf" "$NGINX_APP"
sudo cp "$WORKING_DIR/deploy/sites/prenota.tregobbi.it/nginx.conf" "$NGINX_PRENOTA"
if ! sudo nginx -t; then
  echo "❌ nginx non accetta le config nuove: rimetto quelle di prima, non cambia niente."
  sudo cp "$BAK/app.tregobbi.it.conf" "$NGINX_APP"
  sudo cp "$BAK/prenota.tregobbi.it" "$NGINX_PRENOTA"
  sudo nginx -t
  exit 1
fi
sudo systemctl reload nginx

echo "── 5/6 Hook di deploy (da ora ogni push fa anche la build)"
cp "$WORKING_DIR/tools/deploy/post-receive.new.sh" "$HOOK"
chmod +x "$HOOK"

echo "── 6/6 Controlli"
esito=0
controlla() { # descrizione, comando che deve riuscire
  if eval "$2" > /dev/null 2>&1; then echo "  ✅ $1"; else echo "  ❌ $1"; esito=1; fi
}
controlla "app.tregobbi.it risponde 200"            '[[ "$(curl -s -o /dev/null -w "%{http_code}" https://app.tregobbi.it/)" == "200" ]]'
controlla "app.tregobbi.it non è più Vite dev"      '! curl -s https://app.tregobbi.it/ | grep -q "@vite/client"'
controlla "una pagina interna dà l app (200)"       '[[ "$(curl -s -o /dev/null -w "%{http_code}" https://app.tregobbi.it/prenotazioni)" == "200" ]]'
controlla "version.json c è"                        'curl -sf https://app.tregobbi.it/version.json | grep -q version'
controlla "sw.js c è"                               'curl -sf -o /dev/null https://app.tregobbi.it/sw.js'
controlla "un file che non esiste dà 404"           '[[ "$(curl -s -o /dev/null -w "%{http_code}" https://app.tregobbi.it/assets/non-esiste.js)" == "404" ]]'
controlla "prenota.tregobbi.it risponde 200"        '[[ "$(curl -s -o /dev/null -w "%{http_code}" https://prenota.tregobbi.it/)" == "200" ]]'
controlla "prenota: /api chiuso (404)"              '[[ "$(curl -s -o /dev/null -w "%{http_code}" https://prenota.tregobbi.it/api/auth/login)" == "404" ]]'
controlla "Vite di riserva ancora acceso"           'systemctl is-active --quiet trgb-frontend'

echo ""
if [[ "$esito" == "0" ]]; then
  echo "✅ Passaggio fatto. Ora il giro delle pagine da Mac, iPad e iPhone."
else
  echo "⚠️  Qualche controllo non torna. Per tornare com'era:"
fi
echo "   Indietro:  ssh -t trgb 'bash $WORKING_DIR/tools/deploy/frontend_statico_indietro.sh'"
