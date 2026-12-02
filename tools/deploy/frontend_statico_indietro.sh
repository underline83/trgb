#!/bin/bash
# frontend_statico_indietro.sh — torna al dev server di Vite (com'era prima di T.2b).
# Dal Mac:   ssh -t trgb 'bash /home/marco/trgb/trgb/tools/deploy/frontend_statico_indietro.sh'
# Rimette le config nginx e l'hook salvati da frontend_statico_attiva.sh. Nessun dato coinvolto.
set -euo pipefail

TRGB_BASE="/home/marco/trgb"
HOOK="$TRGB_BASE/trgb.git/hooks/post-receive"
BAK="$(cat "$TRGB_BASE/frontend_statico_bak_ultimo" 2>/dev/null || true)"

if [[ -z "$BAK" || ! -f "$BAK/app.tregobbi.it.conf" ]]; then
  echo "❌ Non trovo la copia di sicurezza (frontend_statico_bak_ultimo). Non tocco niente."
  exit 1
fi

echo "▶ Rimetto le config di $BAK"
sudo cp "$BAK/app.tregobbi.it.conf" /etc/nginx/sites-available/app.tregobbi.it.conf
sudo cp "$BAK/prenota.tregobbi.it" /etc/nginx/sites-available/prenota.tregobbi.it
sudo nginx -t
sudo systemctl reload nginx
cp "$BAK/post-receive" "$HOOK"
chmod +x "$HOOK"
sudo /bin/systemctl restart trgb-frontend

echo "✅ Tornato a Vite dev. Controllo:"
curl -s https://app.tregobbi.it/ | grep -q "@vite/client" && echo "  ✅ app.tregobbi.it è di nuovo su Vite" || echo "  ⚠️  app.tregobbi.it non sembra Vite: guarda  journalctl -u trgb-frontend -n 30"
