# 🚀 TRGB Gestionale — Guida Deploy (VPS & Locale)

> **Tipo:** 📄 pagina wiki · **Stato:** attuale · **Ultima verifica:** 2026-10-10 (§5 override systemd)
> **Vedi anche:** [GUIDA-RAPIDA.md](GUIDA-RAPIDA.md), [sicurezza_backup.md](sicurezza_backup.md), [installazione_nuovo_server.md](installazione_nuovo_server.md), [stack_tecnico.md](stack_tecnico.md), [connettore_mcp.md](connettore_mcp.md)

Questo documento descrive tutte le procedure di deploy del gestionale TRGB.

---

# 0. Infrastruttura — Riferimenti server

| Voce | Valore |
|------|--------|
| **IP VPS** | `80.211.131.156` |
| **Dominio VPS** | `trgb.tregobbi.it` |
| **Provider** | Aruba Cloud (account ARU-339384) |
| **OS** | Ubuntu 24.04.4 LTS Noble (upgrade da 22.04 LTS Jammy il 2026-04-28) |
| **Python sistema** | 3.12.3 (default `/usr/bin/python3`) |
| **Venv backend** | `/home/marco/trgb/venv-trgb/` (ricreato 2026-04-28 post-upgrade) |
| **Utente SSH** | `marco` (Mac: `underline83`, Windows: `mcarm`) |
| **Connessione** | `ssh trgb` (alias configurato in `~/.ssh/config`) |
| **Backend URL (prod)** | `https://trgb.tregobbi.it` |
| **Frontend URL (prod)** | `https://app.tregobbi.it` |
| **Backend porta interna** | `8000` |
| **Frontend** | file statici in `/var/www/trgb-app`, serviti da nginx (dal 2026-12-02). La porta `5173` di Vite NON è più usata: Vite è spento dall'8/12/2026 |
| **Repo git locale (Mac)** | `~/trgb` |
| **Repo git locale (Win)** | `C:\Users\mcarm\trgb` |
| **Repo git VPS (working dir)** | `/home/marco/trgb/trgb` |
| **Repo git VPS (bare server)** | `/home/marco/trgb/trgb.git` |

---

# 1. Deploy Locale (Mac)

### 1) Attiva venv
```
source ~/trgb/venv-trgb/bin/activate
```

### 2) Avvio backend + frontend
```
python3 run_server.py
```

### Endpoints
- Backend → http://127.0.0.1:8000
- Frontend → nessun processo: nginx serve `/var/www/trgb-app` (build fatta dall'hook a ogni push, `tools/deploy/frontend_pubblica.sh`)

---

# 2. Deploy su VPS Aruba (Produzione)

## 2.1 Connettersi alla VPS
```
ssh marco@80.211.131.156
```

## 2.2 Percorsi principali
```
/home/marco/trgb/trgb/             ← root progetto
/home/marco/trgb/trgb/scripts/deploy.sh
/home/marco/trgb/trgb/app/data     ← database SQLite
```

---

# 3. Script Unico di Deploy — `deploy.sh`

> ⚠️ Con il nuovo flusso automatico (sez. 4.1), `deploy.sh` non serve più per i deploy normali.
> Va usato solo come **fallback manuale** dalla VPS.

| Opzione | Uso |
|---------|-----|
| `-b` | Quick: checkout + restart servizi (no pip/npm) |
| `-a` | Full: + pip install + npm build (nuove dipendenze) |
| `-c` | Safe: + backup DB prima del deploy |
| `-d` | Rollback: ripristina dall'ultimo backup |

---

# 4. Workflow git completo (Mac → VPS → Windows)

## 4.1 Flusso automatico (aggiornato 2026-03-20)

Il VPS ospita un **bare repository** (`/home/marco/trgb/trgb.git`) con un **post-receive hook** che esegue il deploy automaticamente ad ogni push.

### Architettura Git (3 copie del codice)

```
Mac/Windows (sviluppo)
  │
  ├── git push origin  →  VPS bare repo (/home/marco/trgb/trgb.git)
  │                          └── post-receive hook → deploy automatico
  │
  └── git push github  →  GitHub (git@github.com:underline83/trgb.git)
                             └── backup off-site del codice
```

### Remote configurati su Mac e Windows
```
origin → marco@trgb.tregobbi.it:/home/marco/trgb/trgb.git   (deploy)
github → git@github.com:underline83/trgb.git                 (backup)
```

### Remote configurato sul server (working directory)
```
origin → /home/marco/trgb/trgb.git   (bare repo locale)
```

### Flusso di lavoro quotidiano
```
1. Cowork/VS Code modifica i file
2. Dal terminale:
     ./push.sh "descrizione modifica"
     # → commit + push VPS (deploy) + push GitHub (backup)
3. Sull'altro PC:
     git pull
```

### Prerequisiti VPS (una tantum)
Il hook ha bisogno di poter riavviare i servizi senza password. Aggiungere via `sudo visudo`:
```
marco ALL=(ALL) NOPASSWD: /bin/systemctl restart trgb-backend, /bin/systemctl restart trgb-frontend
```

### SSH config (su Mac e Windows, in ~/.ssh/config)
```
Host trgb
  HostName trgb.tregobbi.it
  User marco
  IdentityFile ~/.ssh/id_ed25519
```

---

## 4.3 Upload utente — directory persistente FUORI dal repo (Modulo K, S59 cont. d)

Le foto piatti e gli altri upload utente NON devono finire dentro `static/`
del repo: vengono cancellati ai redeploy (`git clean -fd`) e cachati in modo
problematico dal service worker (vedi bug D3, ora risolto).

**Path di default**:
- **Produzione (VPS)**: `/home/marco/trgb_uploads/`
- **Sviluppo (Mac/sandbox)**: `<repo>/static/uploads_dev/` (gitignored)
- **Override**: `export TRGB_UPLOADS_DIR=/path/desiderato` (env var letta al boot).

**Mount**: FastAPI monta SOLO `/uploads/menu_carta/` → `<TRGB_UPLOADS_DIR>/menu_carta/` (foto della carta pubblica).
Path nel DB: `/uploads/menu_carta/<edition_id>/<pub_id>.jpg`.
Tutte le altre sottocartelle (`documenti_dipendenti`, `candidati_cv`, `pratiche`, `ipratico_uploads`, `admin_finance`, `backups`) NON sono servite: si scaricano solo dagli endpoint autenticati dei moduli (dal 2026-10-16; prima tutta la cartella era pubblica senza login).

### Setup VPS (una tantum)
```bash
ssh trgb
mkdir -p /home/marco/trgb_uploads
chown marco:marco /home/marco/trgb_uploads
chmod 755 /home/marco/trgb_uploads
```
Il backend al boot stamp `📁 Upload utente: /home/marco/trgb_uploads`.

### Migrazione foto esistenti (opzionale, una tantum sul VPS)
Se esistono già foto Menu Carta sotto `static/menu_carta/` (path legacy):
```bash
ssh trgb
cd /home/marco/trgb/trgb
# Copia mantenendo struttura
mkdir -p /home/marco/trgb_uploads/menu_carta
cp -rn static/menu_carta/* /home/marco/trgb_uploads/menu_carta/ 2>/dev/null || true
ls -la /home/marco/trgb_uploads/menu_carta/
```
Poi aggiorna i path nel DB (script SQL):
```bash
sqlite3 app/data/foodcost.db "
UPDATE menu_dish_publications
   SET foto_path = REPLACE(foto_path, '/static/menu_carta/', '/uploads/menu_carta/'),
       updated_at = datetime('now')
 WHERE foto_path LIKE '/static/menu_carta/%';
"
```
**NOTA**: anche senza la migrazione i path `/static/menu_carta/...` continuano
a funzionare (mount `/static` sempre attivo). Migrare solo se si vogliono
unificare e avere la garanzia di persistenza tra deploy futuri.

### Backup
Dal 2026-11-24 la cartella `/home/marco/trgb_uploads/` è nel backup `--daily`
di `scripts/backup_db.sh` (v2.3): copia additiva in `app/data/backups/uploads/`
e su Drive in `TRGB-Backup/db-uploads/`. Dettagli in
[sicurezza_backup.md](sicurezza_backup.md) §2.1.

---

## 4.2 Deploy manuale sul VPS (fallback se hook non funziona)

> Usare solo se il deploy automatico fallisce.

```bash
ssh marco@80.211.131.156
cd /home/marco/trgb/trgb
./scripts/deploy.sh -b      # quick: checkout + restart servizi
./scripts/deploy.sh -a      # full: + pip install + npm build
./scripts/deploy.sh -c      # safe: + backup DB prima del deploy
```

---

# 5. Servizi systemd

## Backend (`trgb-backend.service`)

**Override attivo sul VPS (dal 2026-10-10)** — `/etc/systemd/system/trgb-backend.service.d/override.conf`:
```
[Service]
ExecStart=
ExecStart=/home/marco/trgb/venv-trgb/bin/uvicorn main:app --host 127.0.0.1 --port 8000 --timeout-graceful-shutdown 5
TimeoutStopSec=15
```
Il file `trgb-backend.service` originale resta intatto; per vedere la unit effettiva: `systemctl cat trgb-backend`.

**Perché:** il connettore MCP ([connettore_mcp.md](connettore_mcp.md)) tiene aperto con claude.ai un flusso `/mcp` che non si chiude mai. Senza limite, al `restart` uvicorn resta in «Waiting for connections to close» finché il flusso non cade: ~90 s a ogni push (fermo a «Push → VPS») e **gestionale giù per tutto quel tempo**, perché durante lo spegnimento uvicorn non accetta più richieste (nginx dà 502). Con `--timeout-graceful-shutdown 5` le richieste vere finiscono normalmente, dopo 5 s si chiude solo il flusso inattivo e claude.ai si riconnette da solo. `TimeoutStopSec=15` è la rete di sicurezza se uvicorn si pianta.

**Diagnosi se il push torna lento:** `journalctl -u trgb-backend --since "-1h" --no-pager | grep -iE "waiting for|stopping|timed out"` — un salto lungo tra «Waiting for connections to close» e «Waiting for application shutdown» è questo problema.

**Per tornare indietro:** `sudo rm /etc/systemd/system/trgb-backend.service.d/override.conf && sudo systemctl daemon-reload && sudo systemctl restart trgb-backend`.

```
sudo systemctl start trgb-backend
sudo systemctl stop trgb-backend
sudo systemctl status trgb-backend
journalctl -u trgb-backend -f
```

## Frontend (`trgb-frontend.service`) — SPENTO E DISATTIVATO dall'8/12/2026

> Il frontend di produzione sono file statici in `/var/www/trgb-app` (nginx). Il servizio esiste ancora ma non deve girare: l'hook v2.2 e `push.sh -f` non lo riavviano più. I comandi qui sotto servono solo per riaccendere Vite in emergenza (`sudo systemctl enable --now trgb-frontend`, poi rimettere le config nginx di prima).
```
sudo systemctl start trgb-frontend
sudo systemctl stop trgb-frontend
sudo systemctl status trgb-frontend
journalctl -u trgb-frontend -f
```

Abilitazione all'avvio:
```
sudo systemctl enable trgb-backend trgb-frontend
```

---

# 6. Nginx Reverse Proxy

```
proxy_pass http://127.0.0.1:8000;   ← backend
root /var/www/trgb-app;   ← frontend statico (prima: proxy_pass http://127.0.0.1:5173)
```

**IMPORTANTE — Limiti upload:**
```nginx
# In /etc/nginx/sites-available/trgb.tregobbi.it.conf (blocco server HTTPS)
client_max_body_size 100M;   # Upload max 100 MB (per import ZIP fatture XML)
proxy_read_timeout 600s;     # Timeout 10 min (per import grossi)
```

Test configurazione:
```
sudo nginx -t
sudo systemctl reload nginx
```

---

# 7. HTTPS (Certbot)

```
sudo certbot --nginx -d trgb.tregobbi.it
sudo certbot --nginx -d app.tregobbi.it
```

Rinnovo manuale:
```
sudo certbot renew
```

---

# 8. Firewall UFW

```
sudo ufw allow 'Nginx Full'
sudo ufw allow in on lo
sudo ufw allow out on lo
sudo ufw reload
```

---

# 9. Test post-deploy

```
curl -o /dev/null -s -w "%{http_code}" https://app.tregobbi.it
curl -o /dev/null -s -w "%{http_code}" https://trgb.tregobbi.it
```

Risposta attesa: `200`

---

---

# 6. Troubleshooting

## Backend non risponde
```bash
curl https://trgb.tregobbi.it
journalctl -u trgb-backend -f
```

## Frontend non carica
```bash
curl https://app.tregobbi.it
journalctl -u trgb-frontend -f
```

## Porta occupata (8000 o 5173)
```bash
sudo lsof -ti:8000 | xargs sudo kill -9
sudo lsof -ti:5173 | xargs sudo kill -9
```

## Nginx errore
```bash
sudo nginx -t
sudo systemctl reload nginx
```

## HTTPS scaduto
```bash
sudo certbot renew
```

## Hook post-receive non esegue restart
Verificare che il sudoers sia configurato correttamente:
```bash
sudo grep marco /etc/sudoers
which systemctl   # verificare il percorso corretto
```
Il percorso nel sudoers deve corrispondere esattamente all'output di `which systemctl`.

---

# 10. Backup e Sicurezza

## 10.1 Backup giornaliero database (automatico)

> Pagina canonica: [sicurezza_backup.md](sicurezza_backup.md). Qui solo i comandi.

Lo script `scripts/backup_db.sh` viene eseguito via cron in due modalità:

- senza argomenti, ogni ora al minuto 0 (ultime 10 copie per DB, in `hourly/`)
- `--daily` alle 03:00 e alle 18:00 (ultime 14 cartelle + sync su Google Drive + copia dei file caricati)

Usa `sqlite3 .backup` (copia atomica) su tutti i DB della cartella dati, scoperti da soli, con `integrity_check` su ogni copia.
Il daily produce una cartella `YYYYMMDDHHMMSS/` sotto `app/data/backups/daily/`; l'orario scrive file `<db>_<timestamp>` in `hourly/`.
Un secondo cron, `scripts/check_backup_health.sh` ai minuti 15 e 45, avvisa via notifica se qualcosa non gira.

```bash
# Backup manuale (giornaliero)
/home/marco/trgb/trgb/scripts/backup_db.sh --daily

# Vedere i backup esistenti sul server
ls -la /home/marco/trgb/trgb/app/data/backups/daily/
ls -la /home/marco/trgb/trgb/app/data/backups/hourly/

# Log backup (cron)
tail -f /home/marco/trgb/backup.log
tail -f /home/marco/trgb/backup_health.log
```

> ⚠️ **Attenzione**: lo script deve avere il bit `+x`. Se dopo un push.sh sparisce (capitato a fine marzo 2026), il cron fallisce silenziosamente con `Permission denied`. Il fix è `chmod +x scripts/backup_db.sh` sul VPS. La UI mostra un banner rosso se l'ultimo backup ha più di 48 ore.

## 10.2 Download backup dall'app web

Admin → Impostazioni → tab **Backup**:
- "Scarica backup completo" → crea backup fresco al volo e lo scarica sul PC
- Lista backup giornalieri → scarica un backup specifico dal server

Endpoint API: `GET /backup/download` (backup istantaneo), `GET /backup/list` (lista), `GET /backup/download/{filename}` (specifico), `GET /backup/info` (stato DB).

## 10.3 Google Drive (backup off-site)

A ogni daily rclone manda su Google Drive, sotto `TRGB-Backup/`: `db-daily/` (specchio dei daily), `db-lkg/` (ultima copia integra), `db-uploads/` (file caricati, mai cancellati) e `db-runbook/` (script, docs, push.sh, CLAUDE.md, `locali/` senza i dati).

```bash
# Verifica configurazione rclone
rclone ls gdrive:TRGB-Backup/ --max-depth 1

# Upload manuale di un file
rclone copy /path/to/file gdrive:TRGB-Backup/

# Config rclone
cat ~/.config/rclone/rclone.conf
```

## 10.4 Snapshot Aruba (settimanale)

Dal pannello Aruba Cloud → VPS → Gestisci → Snapshot.
Salva un'immagine completa del disco. Consigliato: 1 snapshot settimanale.

## 10.5 Fail2ban

SSH è protetto da fail2ban. Se il tuo IP viene bannato:
```bash
# Da un IP diverso (es. hotspot telefono):
ssh trgb
sudo fail2ban-client set sshd unbanip IL_TUO_IP

# Vedere IP bannati:
sudo fail2ban-client status sshd
```

Reti private sono in whitelist. Bantime: 10 minuti.

## 10.6 Setup iniziale backup e sicurezza

```bash
sudo bash /home/marco/trgb/trgb/setup-backup-and-security.sh
```

---

# 11. Anti-conflitto push ↔ uso attivo dell'app

> **Contesto storico.** Nella notte fra 20 e 21 aprile 2026 `vini_magazzino.sqlite3` è stato corrotto **4 volte**. Le prime 3 erano spiegate dal bug `.gitignore` (WAL cancellato da `git clean -fd`, fix 1.11). La 4ª è avvenuta **senza push**: SIGTERM al backend + write pendenti in WAL = sqlite_master in stato inconsistente. **La finestra di vulnerabilità esiste ogni volta che `systemctl restart trgb-backend` avviene mentre qualcuno sta scrivendo.**

## 11.1 Opzioni valutate

| # | Metodo | Copertura | Effort | Rischio residuo |
|---|--------|-----------|--------|-----------------|
| 1 | **Soft-check pre-push in `push.sh`** — probe HTTP + log accessi ultimi 60s, chiede conferma se servizio attivo | bassa-media | XS | alto (dipende da disciplina operatore) |
| 2 | **Flag `/system/maintenance` + banner FE** — endpoint admin che setta flag, FE polla e mostra modale "gestionale in aggiornamento" | alta | M | basso (ma polling 30s = finestra 30s) |
| 3 | **Hard-drain** — endpoint `POST /admin/drain` ritorna 503 su write finché `stop` non arriva | alta | M | molto basso |
| 4 | **Quiet-mode WebSocket** — FE riceve push "maintenance imminent" e disabilita form | altissima | M-L | bassissimo ma richiede WS |
| 5 | **Finestre off-peak fisse** — `push.sh` blocca push fuori da 15-17 e 23-8, override con `--force` | media | XS | medio (disciplina) |

## 11.2 Raccomandazione: implementazione incrementale

**Fase a (subito, 10 min) — 1.14.a soft-check in push.sh:**

```bash
# In push.sh, prima di git push:
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -m 3 https://trgb.tregobbi.it/ || echo "000")
ACCESSI=$(ssh trgb "tail -n 200 /var/log/nginx/trgb-access.log 2>/dev/null | awk -v cutoff=\$(date -d '60 sec ago' +%s) '{gsub(/\[|\]/,\"\",\$4); split(\$4,a,\":\"); cmd=\"date -d \\\"\"a[1]\" \"a[2]\":\"a[3]\":\"a[4]\"\\\" +%s\"; cmd|getline ts; close(cmd); if(ts>cutoff)print}' | wc -l" 2>/dev/null || echo "?")

if [ "$HTTP_CODE" = "200" ] && [ "$ACCESSI" != "0" ] && [ "$ACCESSI" != "?" ]; then
  echo "⚠️  Servizio attivo: $ACCESSI accessi ultimi 60s."
  read -p "Continuare con push che causera' ~10s di downtime? [y/N] " yn
  [[ "$yn" != "y" && "$yn" != "Y" ]] && { echo "Annullato."; exit 1; }
fi
```

Zero rischio, zero infrastruttura, manda un warning chiaro.

**Fase b (1.14.b, futuro) — flag maintenance + banner FE:**

Backend:
```python
# app/routers/system_router.py
@router.get("/maintenance/status")
def get_status(): return {"active": _read_flag_file(), "since": ..., "message": ...}

@router.post("/maintenance/activate")
def activate(current_user=Depends(require_admin)):
    _write_flag_file({"active": True, "since": now, "message": "Aggiornamento in corso"})
```

Frontend: `useMaintenance()` hook polla ogni 30s, se `active=true` il layout montaa `<MaintenanceBanner/>` fisso in alto + `<MaintenanceOverlay/>` sopra i form.

`push.sh` wrappato così:
```
curl POST /maintenance/activate → git push → wait_startup_ok → curl POST /maintenance/deactivate
```

**Fase c (1.14.c, futuro) — WS quiet-mode:** solo quando serviranno anche altre feature realtime.

## 11.3 Regola operativa intanto

Finché non è in produzione 1.14.a:
- **Push SOLO a ristorante chiuso** o in finestre di traffico zero.
- **Mai push** durante il servizio (12:00-14:30 / 19:00-23:00).
- **Mai push rapidi consecutivi** (min 2 min tra uno e l'altro per far stabilizzare il backend).
- Se è un fix urgente in orario di servizio: avvisare prima il personale di non salvare per 30s, poi pushare.

---

# 12. Upgrade Ubuntu major (es. Noble 24.04 → 26.04)

> Procedura testata 2026-04-28 per upgrade Ubuntu 22.04 Jammy → 24.04.4 Noble.
> Riusabile per i futuri upgrade major LTS-to-LTS (Ubuntu rilascia nuova LTS
> ogni 2 anni: 24.04, 26.04, 28.04...).

## 12.1 Pre-flight (CRITICO)

**Snapshot Aruba (NON negoziabile)**
1. Pannello Aruba Cloud → VM trgb-server → Backup → Crea Snapshot Manuale
2. Nome: `pre-ubuntu-XX-upgrade-YYYY-MM-DD`
3. Aspetta "Completato" (3-5 min). Validità default 48h, sufficiente per la finestra di rollback.

**Backup tar.gz locale + Google Drive**
```bash
# Stop servizi per consistenza WAL
sudo systemctl stop trgb-backend trgb-frontend

# Checkpoint WAL (evita corruzione tipo S52)
cd /home/marco/trgb/trgb
for db in app/data/*.sqlite3; do
  sqlite3 "$db" "PRAGMA wal_checkpoint(TRUNCATE);"
done

# Backup tar.gz
mkdir -p ~/backups
BACKUP="pre-upgrade-XXXX-$(date +%Y%m%d-%H%M).tar.gz"
sudo tar czf ~/backups/$BACKUP \
  /home/marco/trgb/trgb/app/data \
  /home/marco/trgb_uploads \
  /etc/nginx/sites-available \
  /etc/nginx/sites-enabled \
  /etc/systemd/system/trgb-backend.service \
  /etc/systemd/system/trgb-frontend.service
sudo chown marco:marco ~/backups/$BACKUP

# Push gdrive
rclone copy ~/backups/$BACKUP gdrive:trgb-backups/ -P
```

**Cleanup `/boot`**
Verifica `df -h /boot`: deve essere **< 50%** (almeno 250MB liberi). Se più
pieno, rimuovi kernel vecchi:
```bash
sudo apt purge linux-image-X.Y.Z-NNN-generic linux-headers-X.Y.Z-NNN-generic linux-modules-X.Y.Z-NNN-generic linux-modules-extra-X.Y.Z-NNN-generic -y
sudo update-grub
df -h /boot
```

## 12.2 Upgrade

```bash
# Pre-check (no install, verifica disponibilità)
sudo do-release-upgrade -c

# Upgrade vero (60-90 min)
sudo do-release-upgrade
```

**Prompt da gestire** durante l'upgrade:
- "Continue [yN]" iniziale → `y`
- "Continue running under SSH? [yN]" → `y` (apre sshd backup su :1022)
- "Third party sources disabled... press [ENTER]" → Enter
- Dialog config file `/etc/sudoers`, `/etc/ssh/sshd_config`, `/etc/fail2ban/jail.conf`, `/etc/xrdp/xrdp.ini`, `/etc/fwupd/fwupd.conf` → **N (keep local)** o "keep the local version currently installed" SEMPRE per file con tue customizzazioni
- Snap unreachable (thunderbird/firefox/libreoffice) → **Skip** (non servono al server)
- "Daemons using outdated libraries — restart?" → `<Yes>` lasciando selezione default (i critici tipo dbus/lightdm sono già deselezionati). Se vedi `ssh.service` selezionato, deselezionalo.
- "Remove obsolete packages? [yN]" → `y`
- "Restart now? [yN]" → `y` finale

## 12.3 Fix post-upgrade (CRITICO)

Dopo il reboot, **il backend sarà giù** se Ubuntu è passato a una nuova
versione major di Python. Ricreare il venv:

```bash
# Stop loop restart
sudo systemctl stop trgb-backend

# Backup vecchio venv (cancellabile dopo conferma stabilità)
cd /home/marco/trgb
mv venv-trgb venv-trgb.OLD-$(lsb_release -cs)-$(date +%Y%m%d)

# Crea nuovo venv con Python sistema corrente
python3 -m venv venv-trgb
venv-trgb/bin/pip install --upgrade pip wheel setuptools

# Installa requirements
cd /home/marco/trgb/trgb
/home/marco/trgb/venv-trgb/bin/pip install -r requirements.txt

# Restart backend
sudo systemctl reset-failed trgb-backend
sudo systemctl start trgb-backend
sleep 3
sudo systemctl status trgb-backend --no-pager -l | head -20
```

**Possibili dipendenze mancanti** (verifica con `journalctl -u trgb-backend`):
- Pydantic v2 ha estratto `email-validator` come extra → `pip install email-validator`
- WeasyPrint può richiedere `sudo apt install -y libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b libfribidi0 libcairo2`

## 12.4 Riabilitare repo terze parti

`do-release-upgrade` disabilita i sources.list di terze parti perché non hanno
release per la nuova versione al momento dell'upgrade. Per TRGB serve riabilitare:

```bash
# Node 20.x (per Vite frontend)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo bash -
sudo apt install -y nodejs

# (Opzionale, non serve a TRGB) Docker
# (Opzionale, non serve a TRGB) Google Chrome
```

Node è in genere ancora installato e funzionante dopo l'upgrade, il repo
serve solo per gli aggiornamenti minor futuri.

## 12.5 Verifica finale

Probe HTTP per confermare backend + endpoint critici:
```bash
curl -sI -o /dev/null -w "%{http_code}\n" https://trgb.tregobbi.it/                              # 405 atteso
curl -s  -o /dev/null -w "%{http_code}\n" https://trgb.tregobbi.it/uploads/inesistente.jpg       # 404 atteso
curl -s  -o /dev/null -w "%{http_code}\n" https://trgb.tregobbi.it/uploads/menu_carta/0/0.jpg    # 404 atteso (mount carta vivo, file inesistente)
curl -s  -o /dev/null -w "%{http_code}\n" https://trgb.tregobbi.it/lista-spesa/items/             # 401 atteso
curl -s  -o /dev/null -w "%{http_code}\n" https://trgb.tregobbi.it/dashboard/cucina               # 401 atteso
```

Status servizi:
```bash
sudo systemctl status trgb-backend trgb-frontend nginx --no-pager -l | head -25
```

## 12.6 Cleanup post-upgrade (dopo 24-48h)

Quando confermi che tutto funziona stabilmente:
```bash
rm -rf /home/marco/trgb/venv-trgb.OLD-*
rm ~/backups/pre-upgrade-*.tar.gz   # solo se confermato pinato anche su gdrive
```

---

# Fine DEPLOY.md


## Prenotazioni dal sito: prenota.tregobbi.it (2026-10-20)

I clienti prenotano su **prenota.tregobbi.it**, non su app.tregobbi.it: lì c'è solo la pagina di prenotazione (mai il login), e nginx inoltra al server solo `/api/public/prenota/*`; ogni altro `/api/` è 404. È anche l'unico indirizzo che può stare in un iframe nel sito (`frame-ancestors` tregobbi.it), app.tregobbi.it resta `SAMEORIGIN`. File: `deploy/sites/prenota.tregobbi.it/nginx.conf`.

Una tantum:

1. DNS (pannello del dominio tregobbi.it): `prenota  A  80.211.131.156`.
2. Sul VPS, dopo il push:
   ```bash
   cd ~/trgb/trgb
   sudo cp deploy/sites/prenota.tregobbi.it/nginx.conf /etc/nginx/sites-available/prenota.tregobbi.it
   sudo ln -s /etc/nginx/sites-available/prenota.tregobbi.it /etc/nginx/sites-enabled/
   sudo nginx -t && sudo systemctl reload nginx
   sudo certbot --nginx -d prenota.tregobbi.it
   ```
3. ~~Il frontend Vite accetta l'host (`allowedHosts`)~~ — non serve più dall'8/12/2026: `allowedHosts` è stato tolto, il sito nuovo si aggiunge solo in nginx (`deploy/sites/`).
4. Impostazioni › Prenotazioni › Dal sito: «Indirizzo pubblico» = `https://prenota.tregobbi.it`.

Verifica: `https://prenota.tregobbi.it` mostra la prenotazione; `https://prenota.tregobbi.it/api/auth/login` → 404.

Fatto il 2026-10-20 (DNS Aruba, certificato Let's Encrypt fino al 2027-01-18, rinnovo automatico). **Non ricopiare** il `nginx.conf` del repo sopra quello installato: certbot ci ha aggiunto il blocco 443 con il certificato; per cambiarlo modifica il file sul server.
