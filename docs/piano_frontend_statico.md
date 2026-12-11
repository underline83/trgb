# Piano — Frontend statico in produzione (T.2b)

> Scritto il 2026-12-02. Stato: **DA FARE**, primo della fila (Marco, 2026-12-02).
> Sostituisce i passi sparsi in `analisi_hardening_vps.md §3.A`. Niente di questo è ancora stato eseguito.

## Stato al 2026-12-02 sera

Marco ha anticipato a stasera (mercoledì, chiuso). Fatto: build di prova pulita (4,7 s), lettura del VPS (V1, V3, V4, V5 chiuse: API su `trgb.tregobbi.it`, 16 GB / 8 core, prenota inoltrava a Vite, carta vini non toccata), file pronti nel repo.
**Cambi rispetto al piano qui sotto:** i file vanno in `/var/www/trgb-app` (non in `frontend/dist`); la build usa `--mode vps` (stesso `.env.vps` di prima); il giro delle pagine si fa sul gestionale vero dopo il passaggio, con Vite di riserva; i passi 6-10 li fa `tools/deploy/frontend_statico_attiva.sh`, il ritorno `frontend_statico_indietro.sh`.
**Da fare:** push → script → giro pagine → Fase 4.

## Stato al 2026-12-03

Passaggio fatto il 2/12 alle 20:32; pagina bianca fino all'1:23 del 3/12 (import circolare `vendor` ↔ `vendor-react`, corretto: vedi changelog 2026-12-03). All'1:27 Marco: «sembra ok».
**Deciso da Marco (3/12):** «testiamo fino al 9 e il 9 spegniamo Vite». Fino a mercoledì 9 dicembre Vite resta acceso di riserva; il 9, se non ci sono stati problemi, Fase 4.

## CHIUSO il 2026-12-08 alle 23:07 — Vite spento

Push `a4145469` alle 23:05, build nuova pubblicata dal VPS alle 23:06, poi Marco ha lanciato `frontend_statico_chiudi.sh`: «vite spento». Visto da fuori da Claude: app, prenota, backend e i 13 file della pagina rispondono 200; `version.json` senza più `live`. L'uscita dello script non è stata incollata in chat: l'esito è quello riferito da Marco. Documenti aggiornati: `deploy.md`, `installazione_nuovo_server.md`, `roadmap.md` (T.2b), `analisi_hardening_vps.md` §3.A. Resta, con calma: togliere il ramo morto `data.live` in `useUpdateChecker` e `trgb-frontend` dalla riga sudoers.

## Stato al 2026-12-08 sera — Fase 4 com'era stata preparata

Marco, 8/12 a locale chiuso: «possiamo procedere» (un giorno prima del 9). Nessun problema segnalato sul frontend statico dal 3/12.

Fatto nel repo (non ancora sul VPS):
- `frontend/vite.config.js`: tolti il cerotto HMR (`hmr:false` + `ws:false` in `--mode vps`), la «revisione live» di `version.json` e `allowedHosts`. Build di prova fatta in una copia: passa, `version.json` giusto, controllo dei chunk verde.
- `tools/deploy/post-receive.new.sh` → v2.2: riavvia solo `trgb-backend`.
- `push.sh -f`: non riavvia più `trgb-frontend`; dopo `npm install` pubblica la build (`frontend_pubblica.sh`).
- `tools/deploy/frontend_statico_chiudi.sh` (nuovo): controlla, installa l'hook v2.2, `systemctl disable --now trgb-frontend`, ricontrolla (8 controlli).

Da fare, in quest'ordine (li lancia Marco):
1. `./push.sh "[core] T.2b Fase 4: spegnimento Vite sul VPS"` — gira ancora l'hook vecchio, che riavvia Vite un'ultima volta: è atteso.
2. `ssh -t trgb 'bash /home/marco/trgb/trgb/tools/deploy/frontend_statico_chiudi.sh'`

Dopo l'esito verde restano i documenti: `deploy.md`, `installazione_nuovo_server.md`, T.2b in `roadmap.md`, §3.A di `analisi_hardening_vps.md`. `frontend_statico_indietro.sh` diventa storico (riaccendere Vite: `sudo systemctl enable --now trgb-frontend`). Il ramo `data.live` in `useUpdateChecker` resta come codice morto innocuo, da togliere con calma.

## Perché adesso

1. **È il prerequisito dell'app** (Capacitor impacchetta una build, non un dev server). Il refactor monorepo R1–R8c è chiuso: questo è l'unico blocco tecnico rimasto prima di Capacitor.
2. **`prenota.tregobbi.it` gira sullo stesso Vite dev** (`allowedHosts` in `vite.config.js`). Dal 1° gennaio 2027 il widget TRGB sostituisce TheFork sul sito: la pagina pubblica di prenotazione non deve dipendere da un dev server.
3. **Il cerotto del 2026-12-01** (`hmr:false` + `ws:false` in `--mode vps`) cade da solo: con i file statici non esiste più niente che ricarichi la pagina.
4. Sorgenti e sourcemap non più esposti, pagine più veloci, niente «Vite è caduto = gestionale giù».

## Cosa NON cambia

- Codice React: zero modifiche previste.
- Sviluppo sul Mac: resta `npm run dev` su `localhost:5173`.
- `./push.sh "messaggio"`: stesso comando. La build la fa il VPS.
- Backend, database, connettore MCP: non toccati.

## Stato letto dal repo (2026-12-02)

| Cosa | Stato |
|---|---|
| `vite.config.js` — `build` con chunk per modulo, `version.json` scritto in `dist/` | già pronto |
| `frontend/.env.production` → API `https://trgb.tregobbi.it` | già pronto |
| `sw.js` network-first, cache legata a `BUILD_VERSION` | già pronto |
| Banner «aggiornamento disponibile» (`useUpdateChecker`) | c'è; oggi usa `live:true` del dev server, con la build torna al confronto su `version` |
| Config nginx di `app.tregobbi.it` | **non è nel repo** (`deploy/sites/` ha solo prenota, trgb.it, underlinestudio.it) → va letta dal VPS |
| Hook post-receive sul VPS | **non è nel repo** → va letto dal VPS |
| `push.sh` | riavvia `trgb-frontend` solo con `-f`; nessuna build |

## Da verificare PRIMA di toccare qualcosa

- **V1 — Variabili in `--mode vps`.** Non esiste `frontend/.env.vps`: da dove prende oggi `VITE_API_BASE_URL` il servizio? (unit systemd o `.env` sul VPS). La build usa `.env.production`: controllare che il valore sia lo stesso.
- **V2 — La build passa?** Mai fatta dal 2026-08-02. `npm run build` sul Mac, poi `npm run preview`.
- **V3 — Tempo e memoria della build sul VPS.** Se la RAM non basta, la build si fa sul Mac dentro `push.sh` e si carica `dist/` (alternativa B).
- **V4 — `prenota.tregobbi.it`.** Come nginx la limita alla sola pagina di prenotazione, e che regga con i file statici.
- **V5 — Carta vini pubblica** su `trgb.tregobbi.it`: è servita dal backend, non dovrebbe essere toccata. Confermare.

## Due strade per la build

| | A — build sul VPS (hook) | B — build sul Mac (push.sh) |
|---|---|---|
| Come | post-receive: `npm ci && npm run build` | `push.sh` builda e carica `dist/` |
| Pro | push identico a oggi; un solo posto che builda | il VPS non fatica; l'errore di build si vede prima del push |
| Contro | serve RAM sul VPS; build fallita = va gestita | push più lento; dipende dal Mac |
| Scelta di partenza | **A**, come deciso l'8/5/2026 | riserva se V3 va male |

In entrambi i casi la build va in una cartella nuova e si scambia solo se è riuscita (`dist.new` → `dist`): una build rotta non spegne mai il gestionale.

## Passi

**Fase 0 — Prova sul Mac (30-45 min, nessun rischio, si può fare in qualsiasi giorno)**
1. `cd frontend && npm run build` → deve finire senza errori.
2. `npm run preview` e giro delle pagine a rischio: Magazzino Vini (thead fisso, 1266 vini), Scheda Vino (tab e parti lazy), Dashboard Vini (Recharts), Prenotazioni › Servizio e Mappa, Comanda, schermo di cucina, pagina pubblica di prenotazione.
3. Console pulita. Se una pagina si rompe: si sistema e si riparte da 1. **Niente VPS finché la Fase 0 non è verde.**

**Fase 1 — Lettura del VPS (15 min, sola lettura)**
4. Leggere config nginx di `app.` e `prenota.`, unit `trgb-frontend.service`, hook post-receive. Chiudere V1, V3, V4, V5.
5. Salvare le config attuali nel repo (`deploy/sites/app.tregobbi.it/`) — oggi mancano.

**Fase 2 — Passaggio (1-2 ore, a osteria chiusa)**
6. Copia di sicurezza delle config nginx.
7. Hook: build in `dist.new`, scambio solo se riuscita.
8. nginx `app.tregobbi.it`: `root …/frontend/dist`, `try_files $uri /index.html`, `assets/` con cache lunga, `index.html`, `sw.js`, `version.json` e `manifest.webmanifest` **senza cache**. Vite resta acceso su 5173 come riserva.
9. Stessa cosa per `prenota.tregobbi.it`.
10. `nginx -t`, reload, primo push con commit dedicato.

**Fase 3 — Verifica (30 min + 24-48 ore di osservazione)**
11. Login, Vini, Acquisti, Cucina, Prenotazioni, Comanda, da Mac, iPad e iPhone (icona sulla Home).
12. Push di prova: la notifica arriva e apre TRGB.
13. Push finto di una modifica: esce il banner «aggiornamento disponibile».
14. Prenotazione di prova da `prenota.tregobbi.it`.

**Fase 4 — Chiusura (dopo 24-48 ore senza problemi)**
15. Spegnere e disabilitare `trgb-frontend.service`; togliere la riserva da nginx.
16. Togliere il cerotto HMR e il ramo `live` da `vite.config.js`; `push.sh -f` non riavvia più `trgb-frontend`.
17. Docs: chiudere T.2b in `roadmap.md` e §3.A in `analisi_hardening_vps.md`, aggiornare `deploy.md` e `installazione_nuovo_server.md`, cancellare la regola «non si fa la build».

## Ritorno indietro

Fino alla Fase 4 è un comando: si rimette la config nginx salvata al passo 6 e si ricarica nginx. Vite è ancora acceso, il gestionale torna com'era in meno di un minuto. Nessun dato è coinvolto.

## Rischi

| Rischio | Quanto | Come si copre |
|---|---|---|
| Una pagina funziona in dev e non in build (import lazy, ordine dei chunk) | medio | Fase 0 sul Mac |
| Telefono con la versione vecchia in cache dopo un push | medio | `index.html`/`sw.js`/`version.json` senza cache + banner; passo 13 |
| Chunk vecchio richiesto dopo un push (pagina aperta da ore) | basso | banner di aggiornamento; `assets/` della build precedente tenuti un giro |
| Build fallita sul VPS | basso | `dist.new` + scambio solo se riuscita |
| Farlo sotto le feste | alto se va storto | fatto il 9/12, tre settimane prima del widget; Vite di riserva fino alla Fase 4 |

## Quando (deciso)

**Mercoledì 9 dicembre 2026** per il passaggio (Fase 2) — Marco, 2026-12-02: «mercoledì 9 (o forse anticipiamo pure se saremo pronti)».
Si può anticipare se Fase 0 e Fase 1 sono chiuse e verdi; la Fase 2 resta comunque a osteria chiusa.

## Dopo: verso l'app

Chiuso T.2b: Capacitor (iOS + Android), canale APNs nel mattone notifiche, account Apple Developer (99 USD/anno) e Google Play (25 USD una volta). Stima di aprile 2026: 3-6 settimane di lavoro.
