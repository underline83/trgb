# TRGB — Briefing sessione

**Ultimo aggiornamento:** 2026-11-30 — **DA PUSHARE — menu a discesa Gestione Cucina** `[core]` (solo `modulesMenu.js`): Selezioni in una voce, `sub` esplicito su Dashboard Cucina/Oggi/Frigoriferi. Dopo il push: Ctrl+Shift+R, aprire il menu e toccare «Selezioni del giorno». Audit Cucina in `claude/audit_cucina_2026-11-30.md` (5 decisioni aperte). · **DA PUSHARE — connettore 1.26 / Clienti 3.54: `whatsapp_invia`** `[core]` (solo `app/connettore/server.py` + docs/versions; nessuna migrazione): Q scrive al cliente su WhatsApp dal numero del locale, anteprima + codice, poi il «manda» di Marco; admin con «WhatsApp · scrivere»; entro 24 ore. Non provato (mcp non c'è nella VM): dopo il push riagganciare/aggiornare il connettore in claude.ai e provare un'anteprima (conferma=false) su una chat aperta. · **PUSHATO 29/11 23:45 (`8dde7271`) — Clienti 3.52 + 3.53 / sistema 6.23 (mig 260)** `[core]`, migrazione passata (rubrica 4.804 contatti, giorni 3): (1) pagina 💬 WhatsApp «Ordina per» stato / ultimo messaggio / ultimo ricevuto / ultimo inviato (`ClientiWhatsAppChat.jsx` v1.2); (2) rubrica del telefono anche per chi ha una prenotazione non cancellata, esce N giorni dopo la data (`clienti_rubrica_service._prenotati`, `rubrica_giorni_prenotazione`=3, `ClientiRubrica.jsx`; test 9/9; migrazione e rubrica provate su copia del DB: +51 contatti). Da verificare: Ctrl+Shift+R; WhatsApp › «Tutte» › «Ordina: ultimo ricevuto»; sull'iPhone aprire Contatti e cercare «TG emilio» (prima prenotazione 29/11). · **DA PUSHARE — Prenotazioni 2.70 / sistema 6.22, menù particolari (mig 259)** `[core]` (`prenotazioni_menu_service.py` nuovo, percorso unico passo «menù», router `/prenotazioni/menu-giorni/`, sito ed email, Form, Impostazioni, EtichetteCliente, widget v2.1; test 31/31; migrazione provata due volte su copia del DB). Dopo il push: creare in libreria il menù di San Silvestro, poi Impostazioni › Menù particolari (25/12 pranzo Natale, 31/12 cena San Silvestro); provare in anteprima su app.tregobbi.it/prenota. · **DA PUSHARE — Prenotazioni 2.69, fix dallo stress test** (`prenotazioni_sito_service.crea` pax<1 → 400, router pubblico: Rifiutata → 4xx; test). Stress test in `claude/stress_prenotazioni.py` (gira su copia dei dati, mai sul server): tutto ok; resta lenta la lista orari di una sera piena (2-6 s, motore tavoli). · **DA PUSHARE — Prenotazioni 2.68, orari in più per giorno della settimana** `[core]` (fasce_service, router timeline, clienti_db default `slot_*_giorni`, Form, Impostazioni, test 24/24; nessuna migrazione). Dopo il push Marco imposta in Impostazioni › Slot Orari: pranzo 12:30–14:15, cena 19:30–22:00, sabato cena in più 19:15 (29/11), e allinea gli orari su TheFork Manager. · **DA PUSHARE — Prenotazioni 2.67, widget del sito fase 3** `[core]` (`Prenota.jsx` v2.0, `prenotazioni_sito_service.py` v2.1 email in 6 lingue, `frontend/public/fonts/prenota/`, test 23/23; nessuna migrazione; widget sempre spento). Dopo il push: da admin aprire prenota.tregobbi.it in anteprima (o /prenota da app.tregobbi.it), provare ?lang=de e ?lang=uk, un giorno pieno → lista d'attesa. Poi fase 4: sito tregobbi.it. · **DA PUSHARE: Prenotazioni 2.61 (mig 255), cliente cercato su TheFork per telefono** (vedi voce sotto). Dopo il push: «+ Nuova», scrivere il numero di un cliente arrivato da TheFork che non è in TRGB → deve comparire «Su TheFork questo numero è di…»; Impostazioni › TheFork deve mostrare `{numero}@tregobbi.it` · **Prenotazioni 2.60, percorso unico form/sito: il CODICE è già in produzione** (entrato per sbaglio nel push delle 23:19, commit `47ea78c6` col messaggio della 2.59: push.sh prende tutti i file modificati); **DA PUSHARE solo docs e versions.jsx**. Da verificare subito: «+ Nuova» dal form deve salvare come prima (e partire per TheFork); widget ancora spento: provarlo in anteprima da admin su prenota.tregobbi.it. **DA PUSHARE — Prenotazioni 2.65** `[core]` (`prenotazioni_fasce_service.e_online`, test, versions, docs; nessuna migrazione): il tetto online conta solo chi ha prenotato da solo online (Marco 28/11: «sono due tetti diversi… se sono uguali corrispondono, se sono diversi differiscono»). · **DA PUSHARE: Produzioni 1.1, fix dell'elenco (`cucina_produzioni_service.py`, `CucinaProduzioni.jsx`, `versions.jsx`, test; nessuna migrazione): una produzione registrata oggi con data vecchia non compariva. Dopo il push: Ctrl+Shift+R, in «Produzioni e lotti» deve vedersi N27CKT sotto «domenica 1 novembre 2026»** · Produzioni 1.0 è in produzione (prima produzione vera il 26/11 alle 20:04, letta dal connettore). Restano da verificare: stampa sulla Brother, `lotto_chiave.json` nel prossimo backup, la voce vista da un commis · Tutto il resto è pushato (ultimo f4642c45). **Da fare dopo i push del 26/11** (dettagli nelle voci sotto): Acquisti 3.6 → lanciare la sync FIC (~44 fatture da «Da registrare»), poi riconciliare Coffee Lab/Amazon/Aruba/DUC · Flussi di Cassa 1.24 → ricaricare l'estratto di novembre (13 movimenti) · Prenotazioni 2.41 → provare «+ Nuova» e scrivere l'email di servizio in Impostazioni › TheFork (invio spento). **Da verificare dopo i push del 24/11** (dettagli nelle voci sotto): Notifiche push fase 2 (una notifica vera che suona) · Ponte di stampa 1.0 + Comanda 2.3 (prova in osteria, stampanti spente) · Comanda 2.2/2.4 su iPad e iPhone veri · Header 6.3 e Prenotazioni 2.39 su iPhone · Backup 2.4 (prima prova di restore nel log) · Scorte 1.26 (Registro su iPhone). **Aperto:** `tests/test_chiusure.py` → `test_copia_salta_servizio_chiuso` fallisce (Turni, 8/12: da guardare, non c'entra con le prenotazioni).

> **Regola dell'intestazione** (da `CLAUDE.md`): qui stanno SOLO (1) cosa è da pushare adesso, (2) cosa va fatto/verificato dopo l'ultimo push, (3) le pendenze aperte che contano. Quando una voce è pushata o chiusa si TOGLIE da qui (resta nel corpo della sessione). Massimo ~15 righe.

**DA PUSHARE — Prenotazioni 2.74** `[core]` (nessuna migrazione, 30/11): tre difetti trovati con lo stress test sul 12/01/2027 — walk-in rifiutati da TheFork dal secondo della sera (DOUBLE_BOOKING, email di servizio ora sulla prenotazione); schede cliente vuote create dal ritorno da TheFork; `prenotazione_aggiorna` del connettore in errore dopo ora/persone. Test 44/44. Aperti per Marco: gruppi da 10+ presi al telefono tornano «da confermare» da TheFork; TheFork vende 2, 4 e 8 persone anche a sala piena (decide solo l'online automatico, ancora in «prova» e limitato a 14 giorni); prove da TheFork verso TRGB da fare con TheFork Manager aperto.

**DA PUSHARE — Prenotazioni 2.73 + Statistiche 1.7 / sistema 6.24 (mig 261): da dove arrivano le prenotazioni** `[core]` (30/11, Marco: «registriamo cosa arriva da instagram»): il widget salva `clienti_prenotazioni.provenienza` da `?da=`/`utm_source`, `?ref=` o dominio di provenienza (`prenotazioni_inserimento_service.provenienza`); nuova linguetta **Statistiche › Canali** (`GET /statistiche/canali/`, `StatisticheCanali.jsx`); il modulo sito salva gli ingressi per provenienza alla chiusura del giorno (`sito_giorni` `ingresso`/`ingresso_prenota`). Test percorso unico 34/34, migrazione provata due volte su copia. Dopo il push: Ctrl+Shift+R, aprire Statistiche › Canali (anno in corso) e controllare che i numeri tornino con TheFork; domani la tabella «Sito per provenienza» deve avere gli ingressi di oggi. Per l'agente del sito: passare `da`/`ref` all'iframe e conservare il referrer d'ingresso (oggi 63 visitatori su 102 risultano entrati da una pagina interna).

**Prenotazioni 2.71 e 2.66 (seguito), in produzione** (`bd6bc833`, `8c128eaa`): prenotazione ↔ preventivo collegati, modifiche riportate a TheFork per le prenotazioni nate lì, Durata a turni. Da verificare dal vero: conferma automatica del preventivo, PATCH a TheFork, «+ Nuovo», cliente col solo nome. Mor: preventivo e prenotazione allineati a 11 il 29/11; resta «Tavolo per 12 persone» nella nota del cliente.

**Prenotazioni 2.66, in produzione (`e90e5266`)** `[core]` (nessuna migrazione): mappa di Servizio con persone e ora su ogni tavolo e l'etichetta di chi viene dopo (`PrenotazioniServizio.jsx` v1.27, Marco 28/11). Vista «Mappa» = Servizio con `soloMappa` (sala grande + stessa scheda al tocco del tavolo); la vecchia Mappa resta dietro la matita (`?sposta=1`) per sposta/unisci/blocca/dividi. Niente visto dal vero: controllare targhette che si coprono (3C sopra il 3), tocco del tavolo in Mappa, andata e ritorno dalla matita.

**Prenotazioni 2.64, in produzione** `[core]` — pushata 28/11 12:49 e vista dal vero su Mac (tre zone, tavoli all'ora scelta, filtri rapidi); ritocco v2.1 pushato. Form a tre zone su iPad/Mac (`PrenotazioniForm.jsx` v2.0 + `components/SalaForm.jsx`) e filtri rapidi in Servizio (v1.24). Scritto senza poterlo aprire nel browser: dopo il push provare «+ Nuova» e «Modifica» su Mac, iPad (orizzontale e in piedi) e telefono; controllare altezza della finestra, scorrimento delle tre colonne, tocco dei tavoli, salvataggio nei tre stati. · Prenotazioni 2.63 (tavoli uniti dall'ora, orario passato → TheFork al quarto d'ora dopo, walk-in senza nome; mig 256, sistema 6.20): pushata 28/11, tavoli separati verificati dal vero; da verificare alla prima occasione l'invio a orario passato e il walk-in senza nome. Sabato 28 cena: 3 e 3C spostati a mano si sovrappongono al 2 → Marco deve fare Mappa › matita › «↺ Sala com'era» (a me la cancellazione è stata bloccata). NB: gli avvisi diretti (webhook) di TheFork non arrivano, solo il recupero ogni 15 minuti.

**DA PUSHARE — Cucina: Produzioni e codice lotto (cucinaProduzioni 1.0, sistema 6.13, mig 248)** `[core]` — Marco 26/11 (Q #426): codice di 6 caratteri che il pubblico non capisce e TRGB rilegge in data, persona e numero produzione; pagina nuova «Produzioni e lotti» in Gestione Cucina; «admin, chef, sous chef e commis leggono e scrivono». Schermate approvate: artifact «TRGB · Cucina › Produzioni e codice lotto (proposta)». File: `app/services/cucina_lotto_codice.py` (calcolo), `app/models/cucina_produzioni_db.py`, `app/migrations/248_cucina_produzioni.py`, `app/services/cucina_produzioni_service.py`, `app/routers/cucina_produzioni_router.py`, `main.py`, `modules_router.py` (sub `ricette/produzioni` + `SUB_DA_AGGIUNGERE`), `core/moduli/cucina/module.json`; `CucinaProduzioni.jsx`, `utils/etichettaLotto.js`, `App.jsx`, `modulesMenu.js`, `RicetteNav.jsx` 1.4, `versions.jsx`, `VERSION`; doc `modulo_produzioni_lotto.md`. Provato: `tests/test_lotto_codice.py` 8 ok, `tests/test_cucina_produzioni.py` 15 ok, JSX col parser, PDF dell'etichetta generato e guardato. **NON provato:** endpoint (FastAPI non c'è nella VM), browser, stampa. **Dopo il push:** (1) Ctrl+Shift+R; Gestione Cucina › «Produzioni e lotti» → «+ Nuova produzione» → registra → «Stampa» (Brother, carta «29x90mm», scala 100%); (2) «Leggi un codice» col codice appena stampato; (3) sul VPS deve essere nato `locali/tregobbi/data/lotto_chiave.json` e il backup successivo deve contenerlo; (4) entrare con un commis e vedere che la voce c'è. Aperto: legame con Scorte e ricette.

**DA PUSHARE — Prenotazioni 2.61: cliente cercato su TheFork per telefono (mig 255)** `[core]` — Régis (TheFork) 28/11, Marco: «facciamo come dice Régis» (Q #436). `thefork_service.cerca_cliente_per_telefono` (metodo HTTP `QUERY`, corpo `{"phoneNumber": "+39…"}`, 404 = non c'è, cache 5' anche dei «non c'è», `dimentica_telefono` dopo un invio); `thefork_invio_service._completa_da_thefork` chiamata in `invia` prima di `_cliente_per_thefork`: se la scheda non ha email vera chiede a TheFork, salva email e `thefork_id` se nessun'altra scheda li ha, altrimenti manda comunque l'email di TheFork senza copiarla; 0/429/5xx → «da mandare», 403/400 → come prima. `email_di_servizio` riconosce il modello attuale e quelli in `thefork_email_servizio_precedenti`. Mig 255: `prenotazioni+{numero}@dominio` → `{numero}@dominio` (solo se era quello), il vecchio nei precedenti (provata su copia del DB). `GET /prenotazioni/clienti/thefork` + riquadro in `PrenotazioniForm.jsx` v1.12. Test `test_thefork_invio.py` 22/22 (6 nuovi), percorso unico 20/20, JSX col parser. NON provato: endpoint (FastAPI non c'è nella VM), browser, chiamata vera a TheFork (formato della risposta preso dalla documentazione).

**IN PRODUZIONE dal 27/11 23:19 (`47ea78c6`, entrato nel push della 2.59), docs e versioni DA PUSHARE — Prenotazioni 2.60: percorso unico** `[core]` — Marco 27/11 (Q #433): «form e sito devono ragionare nello stesso modo, il ragionamento e i passaggi che fa uno o l'altro devono essere identici». Architettura approvata nell'artifact «Prenotazioni: percorso unico». Nuovo `app/services/prenotazioni_inserimento_service.py` coi sei passi e la tabella `REGOLE` (blocca / avvisa / non conta, per operatore e cliente); `prenotazioni_router.crea_prenotazione` e `prenotazioni_sito_service.crea/orari/calendario` diventano porte sottili (walk-in e connettore passano già dal router). Decisioni di Marco del 27/11: operatore salva con l'avviso, cliente no; il cliente vede solo le fasce libere e per le altre si mette in lista d'attesa; niente anticipo minimo/massimo («online se c'è disponibilità posso farlo»), limite = servizio aperto, per tutto il sistema; vince il numero sull'email di un'altra scheda. `thefork_invio_service`: `FONTI_TRGB` (manuale, sito), REQUESTED/WAITLIST/OPTION sospese, rifiutate prima di partire → no. `prenotazioni_sito_service` v2.0 (email «attesa», annullamento anche su TheFork, `dopo_cambio_stato` anche per la lista d'attesa), router pubblico v1.1 (`titolo`, `lista_attesa`, `giorni_max: null`), `Prenota.jsx` v1.3 (mesi senza limite), Impostazioni v2.17 (tolti i campi di anticipo). Test: `tests/test_prenotazioni_percorso_unico.py` 20/20, `test_thefork_invio.py` 16/16, gli altri invariati. NON provato nel browser né dal vero su TheFork. Il form non mostra ancora gli `avvisi` della risposta. Prossimo: fase 3 (widget: 6 lingue, lista d'attesa nella pagina, titolo, font da TRGB), poi fase 4 (sito tregobbi.it), fase 5 (preventivo confermato dallo stesso percorso).

**DA PUSHARE — Prenotazioni 2.59** `[core]` (solo `PrenotazioniServizio.jsx` v1.19): il bollino sui tavoli non conta chi è già andato via; v1.20: spostando col «tavolo +» propone di spostare anche le prenotazioni abbinate allo stesso tavolo (mai quelle LEFT); v1.21 + `GET /prenotazioni/fasce/{data}/{turno}/confronto-thefork` (`prenotazioni_fasce_service.confronto_thefork`): avviso non bloccante se TheFork non lascia prenotare online fasce aperte in TRGB (Marco 27/11: ha fermato domani sera da TheFork Manager). Visto nel browser il 27/11 su sabato 28 cena (fermata da Marco su TheFork Manager). Usciva però tutti i giorni per 19:00 e 22:15, che TheFork online non offre mai: aggiunto `_orari_di_norma` (stesso giorno delle due settimane dopo, tenuto 6 ore) — DA PUSHARE insieme al testo «questa cena» e al tasto «Vuoi bloccare le stesse fasce anche su TRGB?» (`imposta_fasce(..., solo_trgb=True)`: cambia solo TRGB, nessun comando a TheFork). Da tarare se dà falsi allarmi nelle sere piene.

**PUSHATO 27/11 21:32 (`ed263db8`); regola dello stato vista funzionare nel registro TheFork delle 21:38 («tenuti quelli di TRGB: stato») — Prenotazioni 2.58 / sistema 6.19 (mig 254)** `[core]`: (0) `clienti_prenotazioni.stato_thefork` + regola in `thefork_service._priorita_trgb`: lo stato cambiato in sala non viene rimesso da TheFork che ripete il suo (Marco 27/11: tavoli liberati «ricomparsi»); 5 test nuovi in `test_thefork_tavolo.py`. DA VEDERE DAL VERO dopo il push. APERTO: TRGB non dice a TheFork che il tavolo è libero, quindi su TheFork Manager restano seduti e il form può dire «non c'è posto». (1) `thefork_invio_service._cliente_per_thefork`: senza telefono né email parte lo stesso (email di servizio `00`+id scheda) — DA VERIFICARE DAL VERO che TheFork la accetti; test 16/16. (2) `PrenotazioniServizio.jsx` v1.17: «tavolo +» su tavolo occupato → Sovrapponi / Inverti. (3) `prenotazioni_tavoli_service.togli_unione_superata`, chiamata da `assegna_tavolo` e `modifica_prenotazione`: toglie l'unione `thefork:<id>` rimasta dopo un cambio tavolo (27/11: «1+5» di Carro restava disegnato). (4) Archivio v2.3: `ordine` in `GET /prenotazioni/archivio/` (pasto/inserita, asc/desc), intestazioni ordinabili + «Ordina per» nei filtri. Da fare: «separa» in Mappa per i tavoli uniti da una prenotazione (oggi solo per le unioni vere). Non visto nel browser.

**PUSHATO 27/11 19:12 (`7020decc`), DA VERIFICARE NEL BROWSER — Prenotazioni 2.57** `[core]` (solo `PrenotazioniServizio.jsx` v1.15): senza orario toccato la mappa mostra tutto il turno (`guardo = ora`, niente più «adesso» automatico). Marco 27/11 ore 19: «perché non vedo i tavoli assegnati?», poi «se non viene cliccato un orario specifico metti la visuale su tutta la serata». Bollino col numero sui tavoli con più prenotazioni. `thefork_invio_service._cliente_per_thefork`: senza telefono né email parte lo stesso (email di servizio `00`+id scheda) — DA VERIFICARE DAL VERO che TheFork accetti una prenotazione senza `phone`. Non visto nel browser.

**PUSHATO 27/11 18:59 (`a19a3ee0`), DA VERIFICARE NEL BROWSER — Prenotazioni 2.56 / sistema 6.18 (mig 253)** `[core]` — (0) riconferma WhatsApp: segnaposto `{quando}` (`_quando_a_parole` in `prenotazioni_router.py`), mig 253 porta «per domani» → «per {quando}» in `template_wa_reminder` (Marco 27/11: mandata il giorno stesso diceva «domani»). — (1) colori del modulo secondo la regola approvata da Marco il 26/11 («ok cambia quello che hai suggerito»): costanti `BTN_PRIMARIO / BTN_QUIETO / BTN_ROSSO / SCELTO` in `components/statiPrenotazioni.js`; `components/GiroStato.jsx` (le quattro caselle, ora anche in Elenco); ritocchi di classe in Form, Mappa, Editor, Impostazioni, Recensioni, FasceTurno, MiniCalendario. (2) Mese: figurine «Chi è di turno» → `GET /turni/giorno?data=` (`turni_service.turni_del_giorno`, ruoli admin / capo_sala / chef). Niente di tutto questo visto nel browser. Restano i bottoni scritti a mano da portare a `Btn`.

**PUSHATO 26/11, VISTO NEL BROWSER (pagina, «?» WhatsApp, mese piccolo) — Prenotazioni 2.55 / sistema 6.17 (mig 252)** `[core]` — Marco 26/11: «devi verificare che sia mandata, ho cliccato, ha flaggato, ma non ho continuato». `clienti_prenotazioni.reminder_at` (ora del tocco, scritta da `POST /{id}/inviato`); il planning dà `reminder_stato` no / aperta / mandata (`_stato_riconferma` + `clienti_whatsapp_service.ultime_uscite`: messaggio `out` verso il numero con ts ≥ tocco). Frontend: ✓ verde / «?» ambra in Servizio, Elenco, `EtichetteCliente`. DA VERIFICARE DAL VERO: che un messaggio mandato dal computer (wa.me → WhatsApp Web/desktop) arrivi come eco nell'archivio; se no, da lì la spunta non arriverebbe mai.

**PUSHATO 26/11 (`81b19f20`), DA VERIFICARE NEL BROWSER — Prenotazioni 2.54** `[core]` (solo `PrenotazioniServizio.jsx` v1.12): azioni della prenotazione su una riga, tasti quadrati 44 px col disegno (matita, tavolo +, persona, WhatsApp, ⋯). Non visto nel browser.

**PUSHATO 26/11 (`5f93f60b`), DA VERIFICARE NEL BROWSER (mese piccolo, tavolo +, «Al conto» sparito) — Prenotazioni 2.53 / sistema 6.16 (mig 251)** `[core]` — Marco 26/11: «al conto toglielo; in TRGB non lo usiamo (ma anche su TheFork); se mai ti arrivasse, consideralo libero». Tolto il passaggio Seduto → Al conto (`prenotazioni_stati.py` + mig 251, che porta anche le 12 prenotazioni vecchie BILL a LEFT); `thefork_service.mappa_prenotazione` scrive LEFT se arriva BILL; `prenotazioni_tavoli_service._attive_no` non lo conta occupato; in Servizio vale come casella «Libero». Lo stato BILL resta in tabella (con le uscite) per non rompere niente. Nello stesso push: `components/Testata.jsx` v1.2, il giorno nel titolo apre un mese piccolo (`MiniMese`) in Servizio, Elenco e Mappa. E `PrenotazioniServizio.jsx` v1.11: tasto «tavolo +» → tavoli scelti sulla mappa e assegnati con `PUT /prenotazioni/tavoli/assegna/{id}` (endpoint che c'era già; NB: ha solo `get_current_user`, senza ruoli M.G — da chiedere a Marco). Dopo il push: guardare che in «Altro ▾» di un seduto non ci sia più «Al conto», e il mese piccolo a misura iPad e telefono.

**PUSHATO 26/11 23:04 (`6eaf4e03`), VISTO NEL BROWSER (Servizio e Mappa a misura iPad; non il telefono, non i passi indietro dal vero) — Prenotazioni 2.52** `[core]` (solo frontend: `components/Testata.jsx` `TastoNuova`, `TavoliMappa.jsx`, `PrenotazioniPlanning.jsx`, `PrenotazioniServizio.jsx`): riga in alto identica in Servizio / Elenco / Mappa (scelta della vista e «+ Nuova prenotazione» sempre a destra, anche in Mappa; attrezzi della Mappa nella riga sotto); orari a tendina sul telefono; stato a quattro caselle Prenotato · Confermato · Seduto · Libero (si tocca la casella d'arrivo, avanti o indietro); sulle schede delle sale (`Piantina.jsx` `SchedeSale`, prop `aperte`) pallino verde = aperta, nome barrato + «chiusa». 2.51 è in produzione (Marco l'ha pushata e ha mandato le schermate delle tre viste). Non provato nel browser.

**PUSHATO — Prenotazioni 2.51 / sistema 6.15 (mig 250)** `[core]` — Marco 26/11 sera: (1) tasto di stato unico in Servizio: Prenotato → Confermato → Seduto → libera il tavolo, «↩» indietro, «Altro» per il resto; «Confermato» = `clienti_prenotazioni.riconfermata_at` (segno, NON stato: scelta di Claude per non toccare sincronizzazione/invio/motore; `PATCH /prenotazioni/{id}/riconfermata`); RECORDED rinominato «Prenotato»; transizioni indietro SEATED→RECORDED, LEFT→SEATED, ARRIVED→RECORDED, BILL→SEATED. (2) Planning e Mappa Tavoli fuori dalla barra: viste di Servizio (`SceltaVista` in `Testata.jsx`; route `/prenotazioni/servizio/:data` e `/mappa/:data`); voci tolte anche dal menu a tendina (con Editor Tavoli). (3) `LoghettoTrgb` in `CanaleBadge.jsx` per fonte «manuale». (4) Archivio: colonna «Inserita» (`data_prenotazione` + `creato_da`, dati che c'erano già). (5) Form: orari 6 per riga, seggioloni. Provato: migrazione e endpoint su copia del DB. NON provato nel browser. Da verificare dopo il push: che la sincronizzazione TheFork non rimetta «Seduto» dopo un passo indietro.

**PUSHATO — Prenotazioni 2.50: grafica uniforme, passo 2** `[core]` (solo classi, tutti i file di `frontend/src/pages/prenotazioni/` tranne `PrenotazioniSettimana.jsx`): `rounded` → `rounded-lg` ovunque; `bg-brand-cream` + `max-w-7xl` su Recensioni, Editor Tavoli, Impostazioni, Archivio; titoli Playfair su Archivio ed Editor; tasti barra Mappa a 44 px; riepilogo di Servizio sopra la sala. 2.49 provata nel browser (Planning e Servizio con testata nuova, etichette e stati: OK). Passo 3 da fare: bottoni raw → `Btn` (Mappa 24, Form 17, Planning 14, Editor 14), colori dei bottoni secondari (indaco/viola/blu misti), FasceTurno e form.

**PUSHATO — Prenotazioni 2.49** `[core]` — oltre a quanto sotto: Servizio con le etichette del Planning (`components/EtichetteCliente.jsx` nuovo, tolto da Planning), tutti i cambi di stato (`azioneStato` spostato in `statiPrenotazioni.js`), riconferma WhatsApp, scheda cliente dal nome; **uniformare la grafica, passo 1**: `components/Testata.jsx` nuova, usata da Servizio/Planning/Mappa/Mese (TOCCATE le testate di Planning e Mappa: da guardare nel browser dopo il push). Prossimi passi dell'uniformare: bottoni dentro le righe del Planning, toast, schede delle sale/chip, Archivio, Recensioni, Impostazioni. (solo frontend: `PrenotazioniMese.jsx`, `PrenotazioniServizio.jsx`, `PrenotazioniNav.jsx`, `PrenotazioniImpostazioni.jsx`): Mese con «Pranzo»/«Cena» per intero; Servizio: la sala non si sposta toccando un orario, pannello ingranaggio non tagliato; Editor Tavoli tolto dalla barra, voce in Impostazioni. **2.48 PUSHATA e PROVATA nel browser il 26/11 sera (1180×820)**: arrivo su Servizio, striscia senza barre, selezione elenco→sala, sala a un altro orario, ingranaggio (lettura), matita → Mappa in «Sposta», Mese. NON provati (scrivono su TheFork): «Blocca le prenotazioni online» e «Chiudi servizio»; non provata la vista telefono.

**PUSHATO — stessa 2.48, «Servizio» 1.3** `[core]`: stessa larghezza di pagina su Servizio/Planning/Mappa/Mese; matita accanto alle sale → Mappa Tavoli del turno già in «Sposta» (`TavoliMappa.jsx` legge `?sposta=1&sala=`); ingranaggio «Modifica servizio» (sale aperte del turno, fasce e online, tavoli) con i due bottoni rapidi «Blocca le prenotazioni online» (PUT `/prenotazioni/fasce` su tutte le ore) e «Chiudi servizio» (PUT `/settings/closures-config/`, solo admin). Solo frontend, nessun endpoint nuovo. NIENTE di questo è stato provato nel browser.

**PUSHATO — Prenotazioni 2.48: «Mese» al posto di «Settimana»** `[core]` (`PrenotazioniMese.jsx` nuovo, `prenotazioni_router.py` `GET /prenotazioni/mese/{anno}/{mese}`, `App.jsx`, `PrenotazioniNav.jsx`, `modulesMenu.js`) — Marco 26/11: «trasformiamo la vista settimanale che serve a poco, in mensile». `PrenotazioniSettimana.jsx` e `GET /settimana/{data}` restano nel repo ma non sono più usati dalle pagine: da togliere in una pulizia. Endpoint provato su copia del DB; pagina NON provata nel browser.

**PUSHATO — Prenotazioni 2.47** `[core]` (`App.jsx`, `Home.jsx` `resolveRoute`, `PrenotazioniNav.jsx`, `modulesMenu.js`, versions): «Servizio» è la pagina d'arrivo di Prenotazioni (Marco 26/11 sera); il Planning resta come secondo tab. La card «Il turno» della Home apre ancora il Planning del giorno.

**PUSHATO (26/11 sera, non ancora provato nel browser da Claude) — Prenotazioni 2.46: vista «Servizio»** `[core]` (`PrenotazioniServizio.jsx` nuovo, `App.jsx` route `/prenotazioni/servizio[/:data/:turno]`, `PrenotazioniNav.jsx`, `modulesMenu.js`, `PrenotazioniForm.jsx` prop `defaultOra`, `prenotazioni_router.py` `get_carico` + `intervalli`) — Marco 26/11: terza vista accanto a Planning e Mappa, da provare in servizio; «se non ti dico nulla vai avanti». Schermate: artifact «TRGB · Prenotazioni › vista «Servizio» (proposta)». Fatto: elenco + sala collegati, striscia orari, sala a un altro orario, tavolo libero → nuova prenotazione, stati rapidi, due schede sul telefono. NON fatto (secondo giro): trascinare una prenotazione su un tavolo, «Cambia tavolo» dalla vista (si fa da Modifica o dalla Mappa). NON provato nel browser: solo sintassi e lettura dati su copia del DB.

**DA PUSHARE — Prenotazioni 2.45** `[core]` (`thefork_invio_service.py`, `thefork_service.py` `_nome_vero`, test, versions): scheda col solo cognome → a TheFork un trattino al posto del nome (Marco 26/11, opzione A; prima «Devasini Devasini»). Ripiego automatico sul nome ripetuto se TheFork rifiuta il trattino. NON provato dal vero che TheFork accetti «-»: guardare la prima prenotazione così. Devasini (#34714) su TheFork resta col nome doppio: si corregge a mano lì.

**PUSHATO (26/11 sera) — Prenotazioni 2.44** `[core]` (`PrenotazioniForm.jsx`, `thefork_invio_service.py`, `TheForkInvioBadge.jsx`, test, versions): (1) «Crea nuovo cliente» copia nei campi quello che era scritto nella ricerca; (2) scheda senza telefono né email → la prenotazione va «da mandare» (non più «solo TRGB» definitivo) e parte al giro dopo che la scheda è completa; il giro riprende anche le «solo TRGB» già ferme per quel motivo (#34714 Devasini, 24/12 pranzo: Marco ha aggiunto il numero dopo). Avviso nel form. Test 15 OK. Dopo il push: entro 15' #34714 deve diventare «su TheFork».

**PUSHATO (26/11 sera) — Prenotazioni 2.43: form in ordine** `[core]` (solo `PrenotazioniForm.jsx` 1.10 + versions/docs) — orari in griglia a caselle uguali, «Altro orario» a parte; tavolo a caselle per sala al posto della tendina (due tocchi = unione, suggerito in verde, occupati/bloccati spenti); Durata accanto a Esterno/Seggioloni. Non provato nel browser.

**PUSHATO (26/11 sera) — Prenotazioni 2.42 / sistema 6.14 (mig 249): quattro cose prese dal form di TheFork Manager** `[core]` — Marco 26/11, dopo aver mandato le schermate dei due form di TheFork: «vai con le prime 4». (1) su ogni orario del form «+arrivi · in sala/capienza» (`GET /prenotazioni/carico/{data}/{turno}`); (2) durata sulla singola prenotazione (`clienti_prenotazioni.durata_min`, vuota = regola del turno; vince anche sulla regola «gruppo = tutto il turno»; la leggono motore tavoli, `/motore/verifica?durata=` e timeline); (3) titolo (Sig./Sig.ra) e lingua del cliente nuovo (la lingua, se vuota, dal prefisso); (4) spunta «Apri WhatsApp con la conferma, dopo il salvataggio» (usa `wa-link?tipo=conferma` e segna `conferma_inviata`). File: `app/migrations/249_prenotazioni_durata.py`, `prenotazioni_tavoli_service.py`, `prenotazioni_router.py`, `PrenotazioniForm.jsx` 1.9, `tests/test_prenotazioni_durata.py`, versions, VERSION, docs. Provato: test (4+14+11 OK), router su copia del DB (carico, creazione con durata/titolo/lingua, PUT durata 0 = torna alla regola, verifica). NON provato nel browser: lo si fa dopo il push (Ctrl+Shift+R → Nuova prenotazione: numeri sotto gli orari, campo Durata, spunta WhatsApp). **Aperto:** il consenso alle comunicazioni dato al telefono non è stato fatto — Marco deve dire dove va scritto (`clienti.newsletter` è inaffidabile; `comm_contatti` ha la prova del consenso). La durata propria NON va a TheFork (l'API non la prende).

**PUSHATO e ACCESO (26/11 14:47) — Prenotazioni 2.41: TRGB è la fonte, il form manda a TheFork** (dettaglio nel corpo della sessione e nel changelog). Provato dal vero su #34698: creata, modificata, cancellata, giro dei 15' senza doppioni. Da provare dal vero: coda «da mandare», cliente senza email, cliente estero nuovo, gruppo, garanzia. Restano le prenotazioni di prova del 10/12 a pranzo e il cliente finto #29232 da cancellare (serve il sì di Marco).

**PUSHATO (26/11) — Prenotazioni 2.40: il tavolo arrivato da TheFork segue TheFork** (`thefork_service.py` `_priorita_trgb` + `_tavolo_messo_da_thefork` + `_stessi_tavoli`, `clienti_db.py` colonna `clienti_prenotazioni.tavolo_thefork` al boot, `tests/test_thefork_tavolo.py` nuovo, versions.jsx, modulo_prenotazioni C-P-047b, changelog; nessuna migrazione numerata, sistema invariato) `[core]` — Marco 24/11: «perché vedo così differenza tra i tavoli assegnati su TheFork e quelli reali?». Causa: la regola del 13/11 (descrittivo: vince TRGB) teneva il primo tavolo copiato da TheFork e scartava i cambi fatti dopo su TheFork (24/11: Malerba, Manaresi, Morelli, Pianese, Santini, Manenti, Colombini). Marco 26/11: la regola «vale se è stato inserito MANUALMENTE da TRGB; ma se è nato dalla prima importazione no». Fatto: `tavolo_thefork` = ultimo tavolo detto da TheFork; `tavolo` uguale → segue TheFork; diverso (cambiato in TRGB da Planning, Mappa, Comanda, Q) → resta. Tavoli uniti confrontati senza ordine; TheFork che toglie il tavolo non lo cancella. Prenotazioni già arrivate con tavolo diverso da TheFork: non si sovrascrivono (13 future con tavolo al 24/11). Provato: 11 casi su DB in memoria. **Non provato** con TheFork vero. **Dopo il push:** su TheFork spostare di tavolo una prenotazione NUOVA (arrivata dopo il push) → entro il giro di recupero (~15 min) il Planning mostra il tavolo nuovo; poi cambiarle il tavolo in TRGB e rispostarla su TheFork → in TRGB resta quello messo a mano.

**PUSHATO (26/11) — TheFork: prova di creazione prenotazione** (`thefork_prenota_service.py` nuovo: `crea_prenotazione`, `cancella_prenotazione`, `prova_creazione`; `prenotazioni_thefork_router.py` `POST /prenotazioni/thefork/prova-creazione` admin; `PrenotazioniImpostazioni.jsx` 2.13 riquadro «Prova a creare una prenotazione»; modulo_prenotazioni C-P-051; nessuna migrazione) `[core]` — Régis (TheFork) 25/11: creare prenotazioni via API «è già possibile con gli scope attuali»; il token ha solo `tfm-restaurant` + `override-availabilities`, ma la specifica dice `tfm-restaurant` = «Full access». Marco 26/11: «prova a creare una prenotazione». Le credenziali stanno solo sul VPS, quindi la prova è un pulsante: crea per 2 nella prima fascia online del giorno scelto e cancella subito. Provato con TheFork finto (ok, 403, nessuna fascia, cancellazione fallita); JSX col parser. **Dopo il push:** Claude lancia la prova da Impostazioni › TheFork (giorno lontano, email dell'osteria) e toglie la prenotazione cancellata che arriva in TRGB dal webhook. Il collegamento col form «Nuova prenotazione» NON è fatto: prima la proposta a Marco (Q #333).

**PUSHATO (26/11) — Clienti 3.50: template di risposta ai clienti coi blocchi vivi** (`app/migrations/246_clienti_risposte_template.py`, `app/services/clienti_risposte_service.py` nuovo, `app/services/prenotazioni_posto_service.py` nuovo (platform: «c'è posto in quel turno?»), `app/routers/clienti_risposte_router.py` nuovo `/clienti/risposte-template`, `main.py` (montato PRIMA di clienti_router), `core/moduli/clienti/module.json`, connettore 1.25 `risposte_template` + `risposta_da_template`, `ClientiRisposteTemplate.jsx` 1.0 nuovo, `ClientiImpostazioni.jsx` 2.7 voce «✉️ Template di risposta», `ClientiPosta.jsx` 1.7 «Rispondi con un template», `tests/test_risposte_template.py` 12 casi, versions.jsx clienti 3.50 + **sistema 6.11** + `VERSION`, modulo_clienti_crm §19, connettore_mcp, roadmap CL.22) `[core]` — Marco 25/11: «creiamo dei template di risposta alle mail (poi in futuro anche per WhatsApp), il primo è per la richiesta sul menù / prenotazione di Natale»; 26/11 fra tre strade sceglie la B (testi con blocchi vivi) e approva le due schermate («va bene»). Blocchi `{nome} {data} {menu} {prezzo} {disponibilita} {link_prenotazione}`: menù e prezzo dalla libreria menù, «c'è posto / siamo pieni» dal motore per tavoli sull'occasione del template (giorno, turno, tavolo da N persone scritto da Marco), link da `clienti_impostazioni`. Permessi: leggere e compilare chi ha Clienti › Posta, scrivere solo admin. Compilare non scrive e non manda: la mail nasce come bozza (`/email/bozze`). **Attenzione:** la migrazione 246 e i due servizi (`clienti_risposte_service.py`, `prenotazioni_posto_service.py`) sono GIÀ usciti dentro il push 033a4550 delle 12:40 (Prenotazioni 2.40, sessione parallela: `push.sh` ha preso i file nuovi che erano già in cartella). In produzione quindi la tabella c'è già e i servizi sono file non ancora usati da nessuno (router, pagine e connettore escono con questo push); identici a quelli in cartella, niente da rifare. `VERSION`/sistema erano rimasti a 6.10: salgono a 6.11 con questo push. **Dopo il push:** (1) Marco scrive il link di prenotazione in testa alla pagina (non ha ancora detto quale); (2) mettere il menù di Natale 2026 nella libreria (Impostazioni › Menu Template: oggi sta solo in Q #275) e creare il template «Pranzo di Natale 2026» dalla pagina (dati via UI, non migrazioni); (3) aprire Clienti › Impostazioni › Template di risposta e una mail in Posta: **non provato nel browser**. Restano: uso dalla pagina WhatsApp, bozza preparata da sola nel giro (strada C).

**PUSHATO (26/11) — TheFork: prova di creazione, seconda versione** (`thefork_prenota_service.py` `prova_creazione` con ora, coperti, telefono, ora col fuso, PATCH di modifica e `dettagli` = risposta vera di TheFork; `prenotazioni_thefork_router.py`; `PrenotazioniImpostazioni.jsx` 2.14; nessuna migrazione) `[core]` — 26/11: la prima prova è riuscita (creare e cancellare funziona con lo scope base, Q #333) ma la prenotazione chiesta alle 12:30 è arrivata in TRGB alle 13:30: da capire se TheFork legge l'ora senza offset come UTC o se `fasce_prenotabili_online` legge UTC come ora locale (in quel caso sbaglia anche il motore online). Marco: «se usi un cliente esistente cosa succede? il numero di telefono? fai un po' di test». **Dopo il push:** Claude fa la batteria da Impostazioni › TheFork e toglie prenotazioni e cliente di prova (34682, cliente 29232 «Prova TRGB»).

**PUSHATO (08b19ae7) — Notifiche push, fase 2 (mattone M.A): le notifiche vere suonano sul telefono** (`notifiche_push.py` 1.1, `notifiche_service.py` 1.1, `notifiche_db` 1.3, `notifiche_router` 1.2, connettore 1.24 `notifica_crea`, `NotifichePushRegole.jsx` 1.0 nuovo, `NotificheImpostazioni.jsx` 2.1, `tests/test_notifiche_push.py`; tabella `notifiche_push_regole` al boot, nessuna migrazione numerata, sistema invariato) `[core]` — Marco 24/11 alle 22:07 dall'iPhone: la push di prova arriva e apre TRGB; alle 22:36 sui tipi accesi di partenza: «ok proviamole». Fatto: `crea_notifica` avvisa `notifiche_push` (thread, non rompe mai chi crea la notifica); suona se il tipo è acceso, a chi vede la notifica nel campanello. Accesi di partenza: `giro`, `preventivo_risposta`, `prenotazione_lista_attesa`, `evento_confermato`; il resto spento. Impostazioni › Notifiche: in cima «📲 Push sul telefono» con un interruttore per tipo. Connettore: `notifica_crea` (admin) per il giro. Provato: 32 prove; sintassi di py e jsx. **Non provato:** rotte delle regole e strumento dal vivo, riquadro nel browser, una notifica vera che suona. **Dopo il push:** Ctrl+Shift+R → Impostazioni › Notifiche: in cima il riquadro con 4 accesi; riagganciare il connettore TRGB in claude.ai se `notifica_crea` non compare; poi da chat una `notifica_crea` di prova tipo «giro» → deve comparire nel campanello e suonare sull'iPhone. **Aperto:** (1) «admin» nel campanello non comprende superadmin: gli avvisi e le risposte ai preventivi mandati ad «admin» Marco non li vede e non gli suonano (verificato entrando come superadmin) — decide lui se allargare; (2) chi riceve il giro (capo sala?); (3) la riga `notifica_crea` nella procedura del giro, dopo la prova. `tests/test_chiusure.py` ha un caso che fallisce (`test_copia_salta_servizio_chiuso`, date): non c'entra con le notifiche, da guardare.

**PUSHATO (a40f1769) — Backup 2.4: restore di prova settimanale + pagina di ripristino** (scripts/restore_test.py nuovo, backup_db.sh 2.4, check_backup_health.sh 1.4, main.py `/system/backup-health`, ImpostazioniSistema.jsx card Backup, docs/ripristino_backup.md nuovo, sicurezza_backup §2.6, roadmap T.7; nessuna migrazione) `[mixed]` — Marco 24/11. **Dopo il push:** la prima prova parte da sola col daily delle 03:00; al mattino `ssh trgb 'grep -A24 "Restore di prova" ~/trgb/backup.log | tail -28'` deve finire con «✅ Restore di prova riuscito … da drive», e la card Backup mostra il riquadro verde. Lo scarico da Drive non è stato provato prima del push. Su Drive le copie vecchie in `db-runbook/locali/tregobbi/data/` le toglie Marco a mano (il connettore non può cestinarle).

**PUSHATO (88b930b5) — Comanda 2.4: schermo cucina in prova** (`app/services/comande_schermo.py` nuovo, `comande_router` 2.4 `GET /comande/schermo/`, `ComandeSchermo.jsx` nuovo, `ComandeNav` 1.2, `App.jsx`, `tests/test_comande_schermo.py`, module.json, versions.jsx comande 2.4; nessuna tabella né migrazione, sistema invariato) `[core]` — Marco 24/11: «ipotizziamo uno schermo touch per la cucina» → tre prove sul [canvas](https://claude.ai/artifact/5Ekjsh6D8zzdCDUn6n1qkm) → «meglio in stile 1, mentalmente deve ricordare molto il foglietto per avere una visione di tutto» → «crea una modalità schermo-cucina per provare il sistema su un iPad entrando direttamente da TRGB». Comanda › «🖥️ Schermo cucina»: pagina a tutto schermo (copre la testata), un foglietto per tavolo aperto che ha qualcosa per il reparto, scritto come il foglio stampato (PROVA, tavolo grande, sala e coperti, chi e ora, ALLERGIE AL TAVOLO, «USCITA n - VA ADESSO» in nero, «--- USCITA n attende ---», SOLLECITO in giallo, righe annullate barrate con «ANNULLA»); dal più vecchio; rilegge ogni 10 s; «NUOVO»/«CAMBIATO» col bordo giallo finché non si tocca il foglietto (solo su quello schermo); tasti Cucina/Sala, «Tutto schermo», «Esci»; tiene acceso lo schermo dove il browser lo permette. **Sola lettura**: «pronta» non esiste (da decidere); fra le uscite andate «va adesso» è l'ultima andata, le precedenti restano in grigio; il foglietto sparisce quando il tavolo si chiude. Chi lo apre: i ruoli del modulo (stessa voce di permesso di Invii); i ruoli di cucina sono da decidere. Provato: test del servizio su DB temporaneo (ordine, fasi, sollecito, annullo, reparto sala, reparto inesistente); pagina vera con dati finti in Chrome a 1180, 820 e 390 px. **Non provato:** endpoint dal vivo, iPad vero. **Dopo il push:** Ctrl+Shift+R; su un iPad aprire Comanda › Schermo cucina e lasciarlo lì; da un altro dispositivo aprire un tavolo, battere due uscite, «Invia comanda» → entro 10 s compare il foglietto «NUOVO»; «Vai con la preparazione» sulla 2 → la fascia nera passa alla 2 e il foglietto diventa «CAMBIATO»; «Sollecito» → fascia gialla; storno di una riga → barrata con ANNULLA; «Chiudi tavolo» → il foglietto sparisce.

**PUSHATO (88b930b5) — Header 6.3: la testata esce da sotto l'orologio su iPhone e iPad** (`Header.jsx` 6.3, `NotifichePanel.jsx` 1.2, `VediCome.jsx`; solo frontend, nessuna migrazione, sistema invariato) `[core]` — Marco 24/11 alle 21:27, con lo screenshot della Home dall'iPhone: «problema noto, la parte alta resta sotto la zona dell'isola dinamica/orologio e non è accessibile». Causa: `viewport-fit=cover` + barra di stato `black-translucent` portano la pagina fin sotto l'orologio e la testata `sticky top-0` non lasciava la zona sicura. Ora `paddingTop: env(safe-area-inset-top)` sulla testata (meno l'altezza della striscia «Vedi come», che la zona sicura la prende lei), menu moduli e pannello notifiche alti quanto lo schermo utile. Provato: solo il parser Babel sui 3 file. **Non provato su un iPhone.** **Dopo il push:** chiudere del tutto TRGB dall'icona sulla Home e riaprirlo → testata intera sotto l'orologio, campanello e menu si toccano; poi la prova delle push (riga sotto). Da guardare: le pagine con altezza fissa `100dvh - 56px` (Dashboard Sala) possono sforare in basso della zona dell'orologio.

**PUSHATO (60c38e44) — Notifiche push sui dispositivi, fase 1 (mattone M.A): frontend** (`frontend/src/utils/push.js` 1.0 nuovo, `components/NotifichePush.jsx` 1.0 nuovo, `NotifichePanel.jsx` 1.1, `main.jsx`, docs; il backend — `notifiche_push.py` 1.0, `notifiche_db` 1.2, `notifiche_router` 1.1, `sw.js`, `tests/test_notifiche_push.py` — è **già in produzione**: è uscito dentro il push 85878008 delle 21:13, perché `push.sh` fa `git add -A`; nessuna migrazione numerata, sistema invariato) `[core]` — Marco 24/11, dal giro mail: «queste notifiche potrebbero arrivare anche sull'app?» → tre strade → «Lavoriamo la A; ma ricordiamoci che l'obiettivo è sempre C» (push dalla PWA adesso, app nativa obiettivo; Q #406) → mockup → «sì, proviamolo così». Spec: `docs/spec_notifiche_push.md`. Fatto: dispositivi per utente, chiavi del locale generate da sole e cifrate con `TRGB_SECRET_KEY`, web push senza librerie nuove (RFC 8291 + VAPID con `cryptography`), a canali (`webpush` oggi, `apns` domani), rotte `/notifiche/push/*` per tutti i ruoli (ognuno i suoi), service worker (push + tocco), riquadro «📲 Notifiche su questo dispositivo» in fondo al pannello del campanello (Attiva, Prova, Spegni). Provato: 19 prove (`tests/test_notifiche_push.py`, cifratura contro l'esempio dell'RFC); dal vivo `/notifiche/push/stato` risponde con la chiave pubblica; i 4 file del frontend passano il parser Babel. **Non provato:** il riquadro nel browser e **una push vera su un dispositivo**. **Dopo il push:** sull'iPhone chiudere del tutto TRGB (icona sulla Home) e riaprirlo → campanello → «Notifiche su questo dispositivo» → Attiva → Consenti → Prova → bloccare lo schermo: deve arrivare «Notifica di prova» e al tocco aprirsi TRGB; se non arriva, il riquadro mostra l'errore del servizio push. **Poi (fase 2, da decidere con Marco):** interruttori per tipo e destinatari, aggancio a `crea_notifica`, strumento `notifica_crea` nel connettore per il giro.

**PUSHATO (85878008) — Prenotazioni 2.39: formato iPhone (iPad invariato)** (PrenotazioniPlanning 1.18, PrenotazioniForm 1.7, PrenotazioniSettimana 1.4, PrenotazioniArchivio 2.2, TavoliMappa 2.10, MiniCalendario 1.2, FasceTurno, PrenotazioniRecensioni, PrenotazioniNav 1.3, `hooks/useTelefono.js` nuovo, versions.jsx; solo frontend, nessuna migrazione, sistema invariato) `[core]` — Marco 24/11: «modulo prenotazioni, ottimizzazione formato iPhone» e subito dopo «chiaramente deve rimanere ottimizzato anche per iPad». Sotto i 640 px (soglia `sm`, la stessa di ModuleNav): Planning a schede al posto della tabella a sei colonne (ora e coperti a sinistra, nome e stato, tavolo/suggerito ed etichette, nota su due righe; tocco = dettaglio a tutta larghezza con «👤 Scheda cliente», tasti da 44), intestazione del turno che va a capo coi coperti accanto al titolo, data corta («Mar 24 novembre»), «+ Nuova» a tutta larghezza; form a tutto schermo con titolo e «Salva» fissi, campi a 16 px (Safari non ingrandisce più la pagina al tocco), orari e ± grandi; Settimana un giorno per riga; Archivio con ricerca sempre a vista e «Filtri ▾» (prima sotto i 1024 px i filtri non c'erano proprio, iPad dritto compreso) ed elenco a schede; Mappa a tutta larghezza coi riquadri sotto (sotto i 768 px); Fasce e mini-calendario da pollice; «Editor Tavoli» sotto «Meglio dal computer» nel menu del telefono. iPad e computer: stessa forma di prima; in più nel Planning le etichette vanno a capo (a 820 px la colonna «Stato» usciva dalla tabella e i tasti «Azioni» erano tagliati: c'era già prima). Provato: anteprima coi componenti veri e dati finti guardata con Chrome a 390, 820 e 1180 px (Planning chiuso/aperto/calendario, form, Settimana, Archivio): nessun errore, nessuno scorrimento di lato. **Non provato:** iPhone e iPad veri, Mappa/Fasce/Recensioni (solo classi, non renderizzate), Impostazioni ed Editor Tavoli non toccati. **Dopo il push:** Ctrl+Shift+R; da iPhone: Planning di una sera piena → toccare una prenotazione → «Modifica», «Scheda cliente»; «+ Nuova Prenotazione» (la pagina non deve ingrandirsi toccando un campo, «Salva» sempre visibile anche con la tastiera aperta); Settimana; Archivio › Filtri; Mappa. Da iPad dritto: Planning con «Stato» visibile.

**DA PUSHARE — Comanda 2.5: «pronta», nascondi e archivio sullo schermo cucina** (`comande_db` 2.5, `comande_service` 2.5 `segna_pronta`, `comande_schermo` 1.1, `comande_router` 2.5, `ComandeSchermo` 1.1, `ComandeConto` 2.5, `ComandeTavoli` 2.5, `tests/test_comande_schermo.py`, module.json, versions.jsx comande 2.5; due colonne e una tabella al boot, nessuna migrazione numerata, sistema invariato) `[core]` — Marco 30/11, guardando le prove: «non mi pare che funzionino i tasti» (erano solo disegnati) → «1) uscita intera 2) sul conto e tavoli 3) aggiungi un tasto per nasconderlo e un archivio per ripescarli». Fatto: tasto verde «USCITA n PRONTA» sotto ogni uscita che va, «non è pronta» per ripensarci (`POST /comande/conti/{id}/uscite/{n}/pronta`); sul conto la pastiglia «PRONTA 21:03» sull'uscita, sui Tavoli «Uscita 2 di 3 · PRONTA» in verde; «Attendi» azzera. Sullo schermo ogni uscita andata e non pronta è «VA ADESSO» (prima era solo l'ultima andata), le pronte restano in grigio con l'ora. «Nascondi» in fondo al foglietto, «Archivio (n)» in alto con «Rimetti sullo schermo»; **scelta mia da confermare:** un foglietto nascosto torna da solo se dopo arriva un invio alla cucina (comanda, vai, sollecito, attendi, annulla). Provato: test del servizio su DB temporaneo (pronta sì/no, rifiuti, attendi che azzera, conti_aperti, nascondi, archivio, ritorno dopo un sollecito); schermo e archivio veri con dati finti in Chrome a 1180 e 820 px. **Non provato:** endpoint dal vivo, iPad vero, Conto e Tavoli nel browser (solo le righe cambiate). **Dopo il push:** Ctrl+Shift+R; schermo su un iPad, da un altro dispositivo un tavolo con due uscite → «USCITA 1 PRONTA» → sui Tavoli entro 20 s «· PRONTA», sul conto riaperto la pastiglia; «Nascondi» → sparisce, «Archivio (1)» → «Rimetti sullo schermo»; nascondere di nuovo e fare «Vai con la preparazione» sulla 2 → il foglietto torna da solo.

**Sistema:** 6.10 in produzione (85878008, `/system/info` del 24/11 sera) · **Migrazione più recente:** 245 (ca6dc381)

**PUSHATO (e01aa9f9, dentro il push «Comanda 2.2») — Vini 4.21: tag NFC sugli scaffali della cantina** (CantinaMobile 1.4, utils/etichetteTag 1.0 nuovo, CucinaMobile 1.15, nessuna migrazione, sistema invariato) `[core]` — Marco 24/11, dopo aver provato i tag in cucina («funziona»): «la stessa cosa sui ripiani della cantina», «dai l'opzione sia per stampare per riga che solo per scaffale». Fatto: `/vini/cantina-mobile?posto=Scaffale 3&fila=Fila B` → solo quella fila; `?posto=Scaffale 3` → lo scaffale con tutte le file aperte; `?matrice=1` → la matrice; posti senza file per nome (`?posto=Cantina Centrale`); la scheda aperta da lì torna al posto. Link per NOME della config locazioni (le bottiglie tengono la locazione come testo), confronto senza maiuscole («FIla E» = «Fila E», refuso nella config degli scaffali). Modo «🏷️ Tag» (isViniManagerRole) da `GET /vini/cantina-tools/locazioni-config`: Copia/🖨️ per posto e per fila, stampe in blocco «Per fila» (~102) e «Per scaffale» (~25). Etichette e Copia link estratti in `utils/etichetteTag.js` (platform), usati da cucina e cantina. Provato: parse esbuild di CantinaMobile e CucinaMobile; render jsdom (cantina 21 controlli: fila, scaffale senza confondere 1 e 10, «FIla E», matrice, frigo, posto senza file, fila vuota, ritorno dalla scheda, Tag con conti/ordine/Copia, sala senza Tag; cucina: i 16 di ieri ancora verdi); etichette renderizzate e QR riletti. **Non provato:** iPhone e browser veri. **Dopo il push:** Ctrl+Shift+R; Vini › Cantina da iPhone › 🏷️ Tag → 🔗 Copia su una fila → NFC Tools → tag → toccarlo: si apre solo quella fila. Tag: dei 50 Timeskey ne restano ~8 dopo la cucina; per fila servono ~102 tag, per scaffale ~25. Q #377.

**PUSHATO (85878008) — Ponte di stampa 1.0 (mattone M.M) + Comanda 2.3, sistema 6.10** (nuovi: `stampa_escpos` 1.0, `ponte_service` 1.0, `ponte_router` 1.0, `ponte_db` 1.0, `comande_stampa` 1.0, `ComandeStampa.jsx` 1.0, `ponte/ponte.py` + `avvia_ponte.command` + `LEGGIMI.md`, seme `locali/tregobbi/seeds/ponte.json`; cambiati: `comande_db` 2.3, `comande_service` 2.3, `comande_router` 2.3, `ComandeImpostazioni` 2.3, `ComandeInvii` 2.3, `ComandeTavoli` 2.3, `main.py`, i due `module.json`, `VERSION`, `versions.jsx`, `CLAUDE.md`; `ponte.sqlite3` e colonne al boot, nessuna migrazione numerata) `[mixed]` — Marco 24/11: «il ponte è già attivo e posso testare il lancio da TRGB?». **Dopo il push non esce niente da solo: le stampanti nascono spente.** Per provare: (1) Ctrl+Shift+R, Comanda › Impostazioni › Stampa › «Crea il token» e copiarlo; (2) sul Mac, in osteria, doppio clic su `ponte/avvia_ponte.command`, Invio sull'indirizzo, incollare il token → in Impostazioni la riga diventa «Ponte collegato»; (3) «Foglio di prova» su una stampante; (4) spuntare «accesa» + «Salva la stampa»; (5) dal telefono aprire un tavolo, battere, «Invia comanda» → esce il foglio con «PROVA - NON PREPARARE»; Invii dice «stampato HH:MM»; (6) provare «Vai», «Sollecito», uno storno («ANNULLA») e «Ristampa»; (7) la stessa cosa mentre iPratico stampa; (8) chiudere la finestra del ponte → entro un minuto «Stampa ferma». Finito: spegnere le stampanti in Impostazioni, altrimenti ogni comanda di prova esce in cucina. **Non provato da me:** ponte vero ↔ server vero ↔ stampante vera. **Da fare dopo:** notifica quando la stampa è ferma, Raspberry, senza internet, nome per la cucina. **Nel repo, non mie:** modifiche di un'altra sessione a Prenotazioni (`PrenotazioniForm`, `PrenotazioniPlanning`, `PrenotazioniSettimana`, `TavoliMappa`, `MiniCalendario`, `hooks/useTelefono.js`): `push.sh` le porta su insieme. Storia della proposta: — [canvas](https://claude.ai/artifact/9Qck2hjpJGCXwmi6PY6FuK): come gira (TRGB impagina il foglio, il ponte lo porta alla stampante; Mac per le prove, poi Raspberry), il foglio della comanda in due versioni (A identico a iPratico, B con cinque aggiunte: «PROVA», coperti in testa, allergie del tavolo, fascia nera sull'uscita che va, nome tagliato alla virgola), le chiamate (vai, sollecito, attendi, storno). **Deciso da Marco (24/11): foglio B con le cinque aggiunte; sulle chiamate «ANNULLA» al posto di «STORNO».** Prossimo passo, suo: in osteria a servizio chiuso, Mac sul Wi-Fi TreGobbi-Privata, doppio clic su `claude/ponte_prova/stampa_prova.command` (sei fogli già pronti, mandati alla stampante senza passare da TRGB) e foto dei fogli. Da guardare: 48 numeri su una riga, 24 grandi su una riga, fasce nere, quale riga A-D ha gli accenti giusti, taglio; poi la stessa prova mentre iPratico stampa. Dopo la carta: coda di stampa e impaginazione in TRGB, ponte sul Mac. Aperti: nome per la cucina, cosa fare senza internet, se le SOL801 accettano il ponte mentre le usa iPratico.

**PUSHATO (e01aa9f9) — Comanda 2.2: tutto lo schermo su iPad e telefono, chi è al tavolo anche senza prenotazione, Prenotazioni segue il conto** (prenotazioni_giorno_service 1.1, comande_db 2.2, comande_service 2.2, comande_router 2.2, comandeApi 2.2, ComandeNav 1.1, ComandeConto 2.2, ComandeTavoli 2.2, ComandePrenotazione 2.0, ComandeImpostazioni 2.2, module.json, versions.jsx comande 2.2; tre colonne `comande_conti.pren_*` al boot, nessuna migrazione numerata, sistema invariato) `[core]` — Marco 24/11: «ottimizza lo spazio sull'iPad e sull'iPhone», «"batti qui" è brutto», «se non c'è la prenotazione… walk-in… altro cliente… nuovo cliente… uno tra gli altri prenotati; sistemare la cosa anche sulle prenotazioni». **Attenzione: da questo push la Comanda SCRIVE in Prenotazioni anche se è in prova** (un prenotato va «Seduto», un walk-in di prova entra nel Planning di oggi; «Annulla conto» rimette a posto; interruttore «Aggiorna Prenotazioni» in Comanda › Impostazioni, acceso). Dopo il push: (1) Ctrl+Shift+R su `/comande`; (2) su iPad e iPhone veri guardare Tavoli (tutti i tavoli in una schermata?) e un conto («Invia comanda» a vista, niente doppio scorrimento); (3) aprire un tavolo con «🚶 Walk-in» → nel Planning di oggi compare un «Walk-in» seduto a quel tavolo → «Annulla conto» → sparisce; (4) aprire un tavolo prenotato → «Seduto» nel Planning → «Annulla conto» → torna com'era; (5) «Cambia» → cercare un cliente; «＋ Cliente nuovo» crea davvero un cliente (provarlo con un nome finto e poi toglierlo da Clienti). **Da verificare con Marco:** i walk-in arrivano già da TheFork Manager → rischio di doppi nel Planning se si segnano anche qui. Non provato su server e iPad veri.

**PUSHATO (280216c8) — Comanda 2.0: «vai e attendi», conto a elenco, mappa dei tavoli** (comande_db 2.0, comande_service 2.0, comande_router 2.0, tavoli_sala_service 1.1, seme `locali/tregobbi/seeds/comande.json`, ComandeConto 2.0, ComandeTavoli 2.0, ComandeInvii 2.0, ComandeImpostazioni 2.0, comandeApi 2.0, module.json, versions.jsx comande 2.0; tabella `comande_uscite` e due colonne al boot, nessuna migrazione numerata, sistema invariato; con questo push escono anche i documenti dello studio iPratico) `[mixed]` — Marco 24/11, viste le schermate disegnate: «proviamo l'elenco»; «su iPratico non c'è una mappa, è un limite». Provato: TestClient; copia del DB comande di produzione 1.1 → 2.0; scenario coi dati veri; le quattro pagine in un'anteprima coi componenti veri, guardate con un browser a 1180 e 390 px. **Non provato:** server vero, iPad vero. **Dopo il push:** Ctrl+Shift+R; Comanda › Impostazioni: «Stuzzico» nella Uscita 1, «Pane e Grissini» nella Uscita 2, sparita la sezione delle uscite fisse; Tavoli › «Mappa» mostra la sala; aprire un tavolo con 4 coperti → Stuzzico, Pane, un'acqua (resta nella 1) → «＋ Nuova uscita» (deve dare la 3) e due piatti → di nuovo «＋ Nuova uscita» e due piatti → «Invia comanda»: la 1 «andata», le altre «attende» → «Vai con la preparazione» sulla 2 → in Invii la comanda divisa per uscite con «va / attende» e la chiamata «Vai con la preparazione · Uscita 2» col pane → «⋯» su un'uscita andata → «Invia sollecito» → «Sposta» su un tavolo libero → sul telefono «＋ Aggiungi» / «Fatto». Nel DB c'è un conto aperto sul tavolo «0» nato con la 1.x: deve restare leggibile (uscite dedotte). **Da decidere con Marco:** varianti a gruppi e nome corto per la cucina (CO.5), unisci ordine e cambio cameriere (CO.9), uscite di una seconda comanda.

**PUSHATO (20e59a9e) — Backup 2.3: file caricati nel backup, watchdog su tutti i DB** (scripts/backup_db.sh 2.3, scripts/check_backup_health.sh 1.3, main.py `/system/backup-health`, scripts/setup/setup-backup-and-security.sh, docs sicurezza_backup/database/deploy/installazione/problemi; nessuna migrazione) `[mixed]` — Check chiesto da Marco il 24/11 (`claude/check_backup_2026-11-24.md`). **Dopo il push:** (1) `ssh trgb 'tail -40 ~/trgb/backup_health.log'` dopo il minuto 15 o 45: deve dire «OK: 17 / 17» e SANO; (2) dopo il daily delle 18:00 o 03:00, in `backup.log` la riga «📎 Copia file caricati» con due ✅ e «Drive uploads copy completato»; (3) in `last_known_good/` niente più `-shm`/`-wal` dopo un'ora. Aperti: restore mai provato (T.7), buchi del 1/6 e 1/8 da capire, copie vecchie in `db-runbook/locali/tregobbi/data/` su Drive da togliere a mano.

**PUSHATO (ca6dc381) — Clienti 3.49 + sistema 6.9: si risponde su WhatsApp da TRGB** (mig 245, clienti_whatsapp_service 1.3, clienti_whatsapp_router 1.3, modules_router, ClientiWhatsAppChat 1.1, ClientiWhatsApp 1.2, connettore istruzioni, guida § Y punto 5) `[core]` — Marco 24/11, dopo la pagina della 3.47: «possiamo inviare messaggi da lì?» → «procedi». Casella sotto la chat → `POST /clienti/whatsapp/chat/{numero}/invia` → API YCloud `POST /v2/whatsapp/messages/sendDirectly` dal numero dell'osteria (`X-API-Key` = `YCLOUD_API_KEY`, `externalId` trgb-<id>); solo entro 24 ore dall'ultimo messaggio del cliente (regola di WhatsApp; reazioni escluse; fuori: casella spenta, «rispondi dal telefono»). Invio in `clienti_wa_invii` (mig 245) + riga `clienti_wa_messaggi` fonte `trgb` («da TRGB (utente)»); spunte dal webhook `whatsapp.message.updated`, una riga sola in qualunque ordine arrivino risposta e webhook (segnaposto `trgb:<id>`); non partito → fumetto rosso, chat ancora da rispondere. Chi può: sub `clienti/whatsapp_scrivere` («WhatsApp · scrivere», admin + capo sala; `SUB_DA_AGGIUNGERE`). Q non scrive su WhatsApp. Costi: oltre 1.000 risposte API al mese Meta fa pagare, YCloud scala dal credito. Provato con YCloud finto (`claude/test_wa_invio.py`, 13 casi: invio, corsa webhook/risposta, segnaposto, HTTP 400, failed nella risposta e dal webhook, finestra chiusa, reazione, mai scritto, casella YCloud). **Non provato:** la chiamata vera a YCloud. **Dopo il push:** (1) YCloud › Developers › API Key → `YCLOUD_API_KEY=…` nel `.env` + `sudo systemctl restart trgb-backend`; (2) Clienti › Impostazioni › WhatsApp: «Scrivere dalla pagina: attivo»; (3) scrivi all'osteria dal tuo numero personale, rispondi da TRGB: deve arrivare, comparire sul telefono dell'osteria e prendere ✓✓; (4) Impostazioni Sistema › Moduli: sotto Gestione Clienti c'è «WhatsApp · scrivere».

**PUSHATO (ad420d7f, dentro il push «Clienti 3.49») — Comanda 1.1: coperto in conto da solo, tasti «Stuzzico»/«Pane», calici dalle bottiglie in mescita** (comande_db 1.1, comande_service 1.1, comande_router 1.1, catalogo_vendita 1.1, ComandeConto 1.1, ComandeImpostazioni 1.1, module.json, versions.jsx comande 1.1, seme nuovo `locali/tregobbi/seeds/comande.json`; tabella `comande_tasti_rapidi` al boot, nessuna migrazione numerata, sistema invariato) `[mixed]` — Marco 24/11 dopo lo studio: «in futuro tramite TRGB selezioneremmo il calice aperto. Sistema quello che già hai capito». Provato: TestClient, service e catalogo coi DB veri su DB comande di prova, parse e riferimenti delle pagine. **Non provato** nel browser. **Dopo il push:** Ctrl+Shift+R; Comanda › Impostazioni mostra «Coperto» (acceso, «Servizio, pane e stuzzico», 5) e 4 tasti rapidi; aprire un tavolo con 4 coperti → in conto 4 × 5 € senza toccare niente; tasti «Stuzzico ×4» e «Pane e Grissini ×2» → Invia → Invii: in cucina, a 0 €; tasto dei coperti → 5 → il coperto diventa 5 ×; «Coperto in omaggio» → 0 €; ＋ Aggiungi › Calici = le bottiglie in mescita del widget Calici. Seguito: Comanda 2.0, sopra.

**PUSHATO (bf60689e) — Clienti 3.48 + connettore 1.22: preventivi da Q, dalla creazione all'invio** (app/connettore/server.py, tests/test_connettore_preventivi.py nuovo, versions.jsx, docs; nessuna migrazione) `[core]` — Il grosso è **già in produzione**: è uscito col push 09b80c7e (Clienti 3.47), verificato dal vivo via Q (`preventivo_leggi` col link `pagina`, `posta_bozze` «tutte»). In questo push: `menu_libreria` e i menù dalla libreria in `preventivo_crea`/`preventivo_menu`, test, docs. **Dopo il push:** a Q chiedere «fammi l'anteprima del preventivo di Mor (PRE-2026-020)» → deve tornare testo, destinatari, PDF e codice senza mandare niente. Il primo invio vero solo col «manda» di Marco. Dettagli sotto.

**PUSHATO (09b80c7e) — Clienti 3.47 + sistema 6.8: pagina «💬 WhatsApp» e Posta/WhatsApp dalla matrice Moduli** (mig 244, permessi 1.1, clienti_whatsapp_service 1.2, clienti_whatsapp_router 1.2, email_router 1.6, modules_router, ClientiWhatsAppChat 1.0 nuovo, ClientiNav 1.6, App.jsx, modulesMenu, connettore 1.21) `[core]` — Marco 24/11: «costruiamo una pagina come Posta per WhatsApp»; chi la vede «admin + capo sala (anche la posta)… flag per attivare e disattivare tutto a tutti»; sì a «✓ Gestita» e «Apri in WhatsApp». Clienti › 💬 WhatsApp: elenco (Da rispondere · Chiuse dal cliente · Tutte, periodo, ricerca nome/numero/parole) + chat a fumetti, «✓ Gestita» (`clienti_wa_gestite`: fuori da «da rispondere» finché il cliente non riscrive, anche nel giro), «💬 Apri in WhatsApp» (wa.me), «👤 Scheda cliente», aggiornamento ogni minuto, tab col numero. Permessi: sotto-moduli `clienti/posta` e `clienti/whatsapp` nella matrice (admin, superadmin, capo_sala; `SUB_DA_AGGIUNGERE` li mette nel runtime del VPS), backend con `permessi.richiede_sotto_modulo` (M.G fase 1.5), frontend con `canAccessSub` (route, tab, menu). Configurare caselle e collegamento WhatsApp resta admin. Provato su DB temporaneo (`claude/test_wa_ycloud.py`: conteggi, ricerca, chat, gestita → riscrive → torna da rispondere, 404); JSX controllato col parser. **Attenzione:** nella stessa cartella c'è il lavoro non committato del modulo Comanda (sessione parallela, stesso sistema 6.8): `push.sh` fa `git add -A`, quindi parte tutto insieme. **Dopo il push:** Ctrl+Shift+R → Clienti › 💬 WhatsApp con le chat di oggi; Impostazioni Sistema › Moduli → sotto Gestione Clienti compaiono «Posta» e «WhatsApp» (admin, capo sala); da un utente capo sala: Posta e WhatsApp visibili, Impostazioni › Email no.

**PUSHATO (66bde2ec) — Comanda 1.0 in prova + sistema 6.8** (modulo nuovo `comande`: comande_db, comande_service, comande_router, servizi platform catalogo_vendita e tavoli_sala_service, pagine `frontend/src/pages/comande/`, modules_router DEFAULT_MODULES, App.jsx, modulesMenu.js, Home.jsx, versions.jsx, VERSION 6.8; nessuna migrazione numerata) `[core]` — Marco 24/11: tre moduli (Comanda, Cassa, Fatture in uscita), si parte dalla Comanda, **solo in prova** finché non c'è la Cassa; ruoli admin, capo sala, sala, sommelier. Provato: logica coi DB veri su DB temporaneo, router con TestClient a dipendenze finte, parse Babel. **Non provati:** endpoint dal vivo e browser. **Dopo il push:** Ctrl+Shift+R; Home → «📝 Comanda» (anche da un utente sala; da cucina non deve comparire); aprire un tavolo con 2 coperti → Aggiungi un piatto, un calice, «Raccontati a voce» (chiede il prezzo) → Invia → Invii mostra cucina e sala → Via la 1ª → Chiudi tavolo. Prossimo: ponte locale per stampare (CO.2).

**PUSHATO (74d48e8a) — Login 2.4: dopo il PIN si arriva al link aperto** (utils/dopoLogin.js nuovo, LoginForm, config/api.js, App.jsx handleLogout; tests/test_dopo_login.mjs; nessuna migrazione, solo frontend) `[core]` — Marco 24/11, provando il link «TRGB» della rubrica (e ieri col QR/NFC del frigo): senza essere entrati compare il PIN e poi si resta in Home; da entrati va diretto. Causa: `LoginForm` faceva sempre `replaceState("/")` (regola del 10/07 «Home, non l'ultima pagina aperta»); col pass scaduto il link si perdeva già al 401 di `apiFetch` → `/login`. Ora: link d'arrivo tenuto se si era senza pass o col pass già morto all'apertura (nessuna chiamata riuscita prima del 401, in `sessionStorage` attraverso il ricaricamento); dopo «Esci» o sessione scaduta mentre si lavora → Home come prima. Provato: 7/7 casi in node, parse Babel dei 4 file. **Non provato:** browser e iPhone veri. **Dopo il push:** Ctrl+Shift+R; da iPhone in Safari senza essere entrati (o dopo «Esci»): contatto TG › «TRGB» → PIN → scheda del cliente; tag NFC del frigo → PIN → il ripiano; «Esci» e rientrare → Home. Limite noto: una scheda di Safari riaperta su una pagina col pass scaduto torna a quella pagina (non si distingue da un link).

**PUSHATO (8c34fa4a) — Clienti 3.46: link «TRGB» nei contatti della rubrica del telefono** (clienti_rubrica_service, tests/test_rubrica_vcard.py; nessuna migrazione) `[core]` — Marco 24/11 aveva cambiato dall'iPhone «TG Agazzi» in «TG Andrea Noemi Agazzi»: la rubrica è in sola lettura, la modifica resta solo sul telefono (TRGB risponde 403) e sparisce alla prima modifica del cliente in TRGB. Bidirezionale scartato (il telefono rimanda tutta la scheda con TG/stelle/nota, permessi, contatti personali che finirebbero nei clienti); scelta di Marco «A»: ogni contatto ha il link «TRGB» (`item1.URL` + `X-ABLabel`) a `<app>/clienti/<id>`, si corregge in TRGB dietro al login. Indirizzo da `TRGB_APP_URL` o `locale.json` «dominio_app». Provato: test 6/6, vCard generata col locale vero. **Non provato:** iPhone vero. **Dopo il push:** i telefoni riscaricano tutta la rubrica (cambiano tutte le schede) e la modifica a mano su Agazzi sparisce; aprire un contatto TG → riga «TRGB» → si apre la scheda cliente in Safari (prima volta: login in Safari, separato dall'app sulla Home). Agazzi: in TRGB ci sono 8 «Agazzi» senza nome, si trova dal numero.

**PUSHATO (f9b5b733) — Scorte & Frigoriferi 1.25: il contenuto del pezzo si salva anche dalla scheda articolo** (cucina_scorte_router, controllo_menu 1.5, tests/test_contenuto_um.py; nessuna migrazione) `[core]` — Trovato il 24/11 inserendo gli articoli della carta Inverno 2027: `contenuto_um` in POST/PATCH `/cucina/scorte/articoli/` dava sempre 422, perché la `valida()` delle liste chiuse mette in MAIUSCOLO e il contenuto è in minuscolo (g/ml/pz/porz). Ora passa da `controllo_menu.normalizza_um_contenuto`. Marco: «sistema». Provato: test 4/4, sintassi dei due file. **Non provati:** endpoint dal vivo. Dopo il push: creare o correggere un articolo con contenuto «ml» deve rispondere 200.

**PUSHATO (05b161a7), ATTIVO dal 24/11 14:04 — Clienti 3.45: WhatsApp del locale tramite YCloud + chat «chiuse dal cliente»** — 24/11: endpoint YCloud «TRGB gestionale» attivo coi 9 eventi, `YCLOUD_WEBHOOK_SECRET` nel `.env` (Marco, 14:02), prima risposta 204 alle 14:04; dalle 12:24 YCloud riceveva 503 «non configurato» e ritenta per ore, quindi i messaggi di oggi arrivano coi tentativi successivi. Verificato il 24/11 sera: «Collegato», registro senza errori, rubrica letta. (clienti_whatsapp_service 1.1, clienti_whatsapp_router 1.1, ClientiWhatsApp 1.1, connettore 1.20; nessuna migrazione) `[core]` — 23/11 sera, con Marco: la strada diretta Meta non passa senza Tech Provider; il numero 035 243405 è stato collegato in coexistence a **YCloud** (piano Free) entrando col profilo Facebook vero di Marco e il portfolio vecchio che possiede la Pagina (il WhatsApp è legato alla Pagina; da altri portfolio Meta rifiuta). Provato in YCloud: messaggi in arrivo, risposte scritte dal telefono (eco) in tempo reale, storico fino a luglio. Codice: `POST /clienti/whatsapp/ycloud` firmato `YCloud-Signature` → stesse tabelle `clienti_wa_*` (in arrivo, eco, storico, risposte dalla casella YCloud = «risposto», rubrica, avvisi account → notifica); stato `chiusa_dal_cliente` (solo grazie/ok/emoji dopo la nostra risposta; parole e lunghezza in `clienti_impostazioni.wa_chiusura_*`, `PUT /clienti/whatsapp/chiusura`); pagina WhatsApp con indirizzo/eventi/segreto per YCloud. Decisioni di Marco 23/11 (Q #295): si parte da zero (niente recupero storico), le risposte dalla casella YCloud contano, le chat «grazie» in gruppo a parte. Provato su DB temporaneo con eventi firmati (claude/test_wa_ycloud.py). **Dopo il push** (guida `guida_whatsapp_meta.md` § Y): YCloud › Developers › Webhooks › Add Endpoints con `https://trgb.tregobbi.it/clienti/whatsapp/ycloud` e i 9 eventi; segreto `whsec_…` in `YCLOUD_WEBHOOK_SECRET` nel `.env` + `sudo systemctl restart trgb-backend`; WhatsApp di prova → in Impostazioni › WhatsApp «Collegato» e le chat; se nel registro c'è `da_capire` la rubrica va adattata. Da fare lato Marco: informativa privacy con YCloud (extra UE). In Chrome Facebook è aperto col profilo vero di Marco (per la pubblicità si rientra col fittizio).

**PUSHATO (95cd1ff0, verificato 23/11 21:20) — Vini 4.20: formato e BIO escono dalla descrizione** (mig 243, vini_descrizione 2.1, vini_repository 1.5, ipratico_products_router 2.5, vini_cantina_tools_router 3.3, componiDescrizione.js, EtichetteVini 1.6, NuovoVinoV2) `[core]` — Marco 23/11, dopo il grado: «1) fai un controllo su tutti i casi e sistemiamo 2) sistemiamo il flag … lo accendiamo e poi lo togliamo dal testo». Stessa logica del grado: formato (campo FORMATO, nomi dalla tabella Formati) e BIO (flag BIOLOGICO) vivono nei campi, chi stampa li aggiunge. Fatto: (1) DATI VIVI via API come Q (movimenti MODIFICA di «Q» 21:00–21:10): FORMATO corretto in 46 vini — Doppio Magnum segnati Magnum → JB (Rabenstain, Chianti San Lorenzo, Amarone Classico #35, Montefalco, Siresol); Magnum segnati Bottiglia → MG (Amedeo #417, Giunco #829, Corne 2016 #1053, Foscarino 2021 #912, Soave Pieropan 2024/25 #1450-1451 decisi da Marco); mezze/0,5 senza formato o sbagliate → ME/DM (Sauternes, Florus, Scantafavola, Vin Santo, Autunno #1229, Lumine #760 = 0,375 per Marco…); rossi/bianchi senza formato → BT; Akoya, Saracco, 8'9'10 → BT (Marco). Salina 2025 #1448 resta DM (Marco: 0,5), Leone 2025 #1447 resta MG (Marco: è un Magnum). BIOLOGICO acceso su 133 vini che avevano BIO solo nel testo (ora 142). Amarone #35: GRADO_ALCOLICO 15,5 (era «15,5» senza % nel testo, sfuggito alla mig 242). (2) descrizione_carta / descrizioneCarta e formatta_formato: «… 15,5% · BIO · Magnum 1,5 L», niente per la Bottiglia; load_formati() legge formati_order. (3) Loader carta/calici → carta, PDF, Word, pagina cliente, calici, carta bevande; iPratico, etichette (collo compreso) e inventari con BIO (il formato ha già il suo posto). (4) Wizard: annata nuova di un madre esistente → FORMATO e BIOLOGICO proposti dall'ultima annata (una volta per madre, non tocca scelte già fatte). (5) mig 243: backup .pre-mig243, toglie scritte di formato se FORMATO compilato, BIO se flag acceso, grado senza % se uguale al campo; sul madre solo se tutte le sue bottiglie hanno il campo; «BIO e Biodinamico» → «Biodinamico»; non ritocca testi senza niente da togliere. Provata su copia (dopo mig 242 + campi simulati): 234 bottiglie, 187 madri, nessuna scritta rimasta, bottiglie e madri restano allineate, seconda esecuzione = 0. **Da sapere:** il Doppio Magnum esce come «Jéroboam 3 L» (nome della tabella Formati, si cambia da Impostazioni vini › Formati). **Verificato dopo il push:** sul server le descrizioni sono pulite (Corne 2016 senza «BIO MAGNUM», FORMATO MG; Lumine senza BIO, ME); pagina cliente con «… 12,5% · BIO», «Amarone della Valpolicella CLASSICO 15,5% · Jéroboam 3 L», nessuna scritta a mano rimasta né BIO doppio. **Da guardare ancora:** anteprima carta → Corne 2016 «… 15,5% · BIO · Magnum 1,5 L», Sauternes «· BIO · Mezza 0,375 L»; un'etichetta con QR di un vino bio; un vino nuovo da wizard su un Magnum esistente (formato proposto).

**PUSHATO (1d89b4d8, verificato 23/11 20:33) — Vini 4.19: il grado alcolico vive solo nel campo dell'annata** (mig 242, vini_descrizione 2.0, vini_repository 1.4, ipratico_products_router 2.4, vini_cantina_tools_router 3.2, componiDescrizione.js, EtichetteVini 1.5, NuovoVinoV2/MadreEditModal solo testi) `[core]` — Marco 23/11: «ho aggiornato la gradazione del Patrizio, ha 16% ma continua a visualizzare 15». Causa: la carta stampa la DESCRIZIONE e il grado era scritto a mano nel testo di 543 annate (eredità import Excel); anche la descrizione automatica dei madri metteva il grado tipico del madre, mai quello dell'annata. Decisione di Marco: il grado sta solo in GRADO_ALCOLICO dell'annata e chi stampa lo aggiunge in fondo («14,5%», «14%», «0%» per gli analcolici). Fatto: (1) PRIMA del codice, dati vivi via API come Q (PATCH /vini/magazzino/{id}, come la scheda): riempiti i 464 GRADO_ALCOLICO vuoti col grado del testo (movimenti MODIFICA di «Q» 20:06–20:08); nei 6 col campo diverso dal testo vale il campo (Patrizio 2021, Ribolla La Castellada 2019, Septembre 2023, Burdunì 2019, Olè 2024, Cannonau Corda 2024). (2) componi_descrizione / componiDescrizione non mettono più il grado; nuovi gemelli py/js formatta_grado/formattaGrado e descrizione_con_grado/descrizioneConGrado; togli_grado (py) per la pulizia. (3) load_vini_ordinati e load_vini_calici danno DESCRIZIONE col grado in fondo (+ GRADO_ALCOLICO): coprono carta HTML/PDF/Word, pagina cliente/QR, calici, carta bevande, carta-cantina. (4) Col grado anche: nome iPratico (_build_ipratico_name), etichette con QR (il collo resta senza grado né vitigni, decisione 7/11), inventari PDF (DESCRIZIONE_STAMPA). (5) mig 242: backup .pre-mig242-<ts>, toglie il grado scritto a mano da vini_bottiglie.DESCRIZIONE e vini_madre.descrizione (regola prudente: una sola % o ° fuori dalle parentesi, tra 0 e 25; esclusi i 2 Etna Vico «90%Nerello Mascalese10%…»), riempie GRADO_ALCOLICO / grado_alcolico_tipico se vuoti. Provata su copia del DB locale (snapshot 19:09): 538 bottiglie, 405 madri, nessun grado rimasto; seconda esecuzione = 0. **ATTENZIONE: codice e mig 242 nello STESSO push** — finché la mig non gira la carta mostrerebbe il grado due volte. **Verificato dopo il push:** sul server Patrizio 2021 DESCRIZIONE senza grado, GRADO_ALCOLICO 16, madre pulito (mig 242 alle 20:31); pagina cliente «… Merlot 60%) 16%», nessuna riga col grado doppio. **Da verificare ancora:** anteprima carta → Patrizio 2021 «… (Cabernet Sauvignon 40%, Merlot 60%) 16%»; una stampa di etichetta con QR; al prossimo «Genera Export» iPratico i nomi dei vini cambiano (grado in fondo, formato «14,5%»).

**PUSHATO (f959a45e) — Scorte & Frigoriferi 1.24: tag NFC sulle porte, un ripiano al tocco** (nessuna migrazione, solo frontend: CucinaMobile 1.14) `[core]` — Marco 23/11: «programmare dei tag NFC sui ripiani in modo da vedere al tocco (e modificare) le cose sul ripiano». Decisioni: un tag per ripiano FUORI sulla porta (non dentro), sotto un'etichetta Brother; tag scritti dall'iPhone con NFC Tools (il Mac da solo non scrive NFC; Web NFC solo su Chrome Android → niente «Scrivi sul tag» in TRGB). Fatto: `/cucina/mobile/frigo/{posto}?r={ripiano}` → `DentroFrigo` mostra solo quel ripiano (pallino, correggi, ＋ Aggiungi, scheda che torna al ripiano, «Vedi tutto il frigo»); ripiano tolto/disattivato → avviso e frigo intero. Modo «🏷️ Tag» nel frigo (ruoli del Registro): «🔗 Copia link» per ripiano (link anche scritto sotto, selezionabile) + 🖨️ etichetta 90×29 variante «A» scelta da Marco (QR 22 mm, nome, cerchio tratteggiato da 25 mm «NFC / tocca qui» = posto del tag; `utils/pdfEtichetta` 1.7 opzione `bersaglio`, opt-in: gift card e vini invariati) e PDF con tutti i ripiani. Tag: i MENUY (non anti-metal) sulla porta non si leggono (provato da Marco); ordinati i Timeskey anti-metallo 25 mm (50 pz), arrivano il 24/11. Provato: parse esbuild; render in jsdom con dati veri del Congelatore 1 (16 controlli: titolo, solo il ripiano 4, «Vedi tutto il frigo» → frigo intero, Tag con link e Copia, ripiano 999 → avviso, commis senza Tag); etichette renderizzate e QR riletto (`…/frigo/4?r=13`); nome lungo accorciato con «...». **Non provato:** browser vero e iPhone. **Dopo il push:** Ctrl+Shift+R; da iPhone Frigo › Congelatore 1 › 🏷️ Tag → Copia link del ripiano 4 → NFC Tools → Scrivi → URL → incolla → tag; toccare il tag (prima volta: accesso in Safari) → «Ripiano 4» col Coniglio; 🖨️ etichetta sulla Brother 29×90. Q #377.

**PUSHATO (9ccbc97a) — Clienti 3.44: «🗑 Cestina» nella Posta** (nessuna migrazione, email_scrittura_service 1.2, email_router 1.5, ClientiPosta 1.6) `[core]` — Marco 21/11: «aggiungiamo la possibilità di cestinare». Sulla mail aperta di un'altra casella (solo in arrivo/spam, mai PEC né Inviata) «🗑 Cestina» → conferma → `POST /email/posta/{id}/cestina` → `ScrittoreImap.cestina`: UID se l'UIDVALIDITY è quello del giro (se no Message-ID), `\Seen` + MOVE nel Cestino (senza MOVE: COPY + `\Deleted` + UID EXPUNGE con UIDPLUS). Riga `presente=0, letta=1`, giro della casella in un thread subito dopo → la copia nel Cestino entra «cancellata da te». trgb@ escluso (resta «Segna gestita»; `email_in` non traccia la presenza). Nessuno strumento MCP: Q non cestina. Test: `tests/test_email_scrittura.py` 22 OK (+5), caselle/in/intestazioni OK. **Dopo il push:** cestinare una mail di prova da info@ e controllare che compaia nel Cestino di Mail sul Mac e, dopo il giro, «🗑 cancellata da te» in Posta.

**PUSHATO (d906af55) — Dipendenti 2.47: coperti previsti accanto al giorno nel foglio turni** (nessuna migrazione) `[core]` — Marco 20/11: «per aiutarmi a fare meglio i turni riesci a darmi una previsione statistica accanto al giorno di quante persone faremo?». Nuovo `app/services/previsione_coperti.py` (platform, sola lettura su clienti.sqlite3; dipendenti non importa prenotazioni), `GET /turni/previsione-coperti?settimana=` (solo RUOLI_SCRITTURA_TURNI), `FoglioSettimana.jsx` 1.13 `PrevisioneGiorno` (griglia + vista telefono, non nell'immagine WA). Base verificata: pax TheFork = coperti di cassa (mediana 1,0 da marzo, walk-in compresi). Metodo: solito (mediana stesso giorno/turno 8 settimane già passate; festivi = stessi giorni degli anni scorsi × livello) mescolato con prenotati×(1−quota disdette ~20%) + arrivi dopo (mediana 8 settimane, stesso anticipo); peso prenotati 85% il giorno stesso → 25% oltre 14 giorni; forbice = 15°–85° percentile degli scarti delle ultime 12 settimane. Prova all'indietro giu–nov: MAE ±6 cena / ±5 pranzo il giorno stesso, ±7 a una settimana (solo prenotati ±16/±9). Test `tests/test_previsione_coperti.py` 5 ok; JSX controllato col parser TypeScript. **Non provati:** endpoint vero (FastAPI non c'è nella VM, `calendario_chiusure.config` nel test sostituito) e browser. **Dopo il push:** Ctrl+Shift+R su Dipendenti › Turni settimana 48 → sotto ogni data «☀️ ~12 · 🌙 ~19», tooltip con forbice; mercoledì niente; 24-25/12 (settimana 52) cena chiusa senza numero. Da un utente sala: niente numeri (la rotta risponde 403, la pagina tace). Non fatto: vista Mese e Per dipendente; la quota disdette è un tetto (TRGB non sa quando una prenotazione è stata disdetta).

**PUSHATO (8b74f718, verifiche aperte) — Clienti 3.43: le risposte da TRGB entrano nella conversazione e la bozza sparisce** (email_service 1.4, email_scrittura_service 1.1, email_caselle_service 1.6, nessuna migrazione) `[core]` — Segnalazione del 20/11 (risposta a Stephen Ritchie da info@, mail 1224, bozza 3): (1) In-Reply-To/References partivano codificati RFC 2047 e in minuscolo (Message-ID di Exchange oltre 78 caratteri, policy di default di Python) → ora `POLICY_POSTA` con `_IntestazioneId`: ID in chiaro, piegati solo tra un ID e l'altro, maiuscole rilette dal server (`ScrittoreImap.ids_originali`); TRGB invece la riconosceva già (decodifica gli header: 1224 risultava «risposto» al giro delle 13:40). (2) La bozza restava nelle Bozze: imaplib legge le capacità prima del login e Aruba annuncia UIDPLUS solo dopo → l'UID EXPUNGE non partiva mai (bozza solo segnata \Deleted). Ora CAPABILITY riletta dopo il login; senza UIDPLUS → MOVE nel Cestino. (3) \Answered sulla mail originale dopo l'invio (e `risposta_flag` subito in TRGB). (4) «risposto» anche da una bozza TRGB inviata per quella mail. (5) `ripulisci()` a fine giro: bozze inviate/annullate/sostituite degli ultimi 7 giorni ancora nelle Bozze → tolte; così la bozza 3 (e le 1 e 2 se sono rimaste) spariscono al primo giro dopo il push. Scartata per ora la regola «stesso oggetto Re: + stesso destinatario» (basta la bozza inviata). Test: `test_email_intestazioni.py` 5 ok (nuovo), `test_email_scrittura.py` 20 ok, `test_email_caselle.py` 27 ok, `test_email_in.py` ok. **Non provato:** contro Aruba vero. **Dopo il push:** entro 10' la bozza «Re: Dinner December 31» sparisce dalle Bozze di info@ (o finisce nel Cestino); poi prova da Marco: rispondere con posta_bozza + «manda» a una mail Exchange e a una Gmail → in Mail header con <…> in chiaro (Vista › Messaggio › Tutte le intestazioni), originale con la freccia di risposta, bozza sparita, risposta nella stessa conversazione.

**PUSHATO (53b6e284) — Sistema 6.7: TRGB scrive le mail** (mig 241, email_scrittura_service 1.0, email_service 1.3, email_caselle_service 1.5, email_router 1.4, connettore 1.19, clienti 3.42) `[core]` — Marco 20/11: «sistema il connettore in modo che possa leggere le mail e scriverle», scelta «tutte e due»: di norma **bozza** (APPEND nella cartella Bozze della casella, \Draft, già agganciata alla conversazione con In-Reply-To/References: Marco la apre in Mail e la manda lui; per trgb@ la bozza resta in TRGB e il «Rispondi» della Posta parte compilato); **invio** da TRGB solo dopo il «manda» di Marco in chat (SMTP della casella — `smtps.aruba.it` dedotto da `imaps.aruba.it`, stessa password —, copia nell'Inviata, la bozza di TRGB tolta dalle Bozze per Message-ID, STORE \Deleted + UID EXPUNGE solo su quell'UID). **PEC solo bozza** (valore legale). Una bozza nuova per la stessa mail sostituisce la vecchia. Tabella `email_bozze`; rotte `/email/bozze`; MCP `posta_bozza`, `posta_invia` (annotato distruttivo: claude.ai può chiedere conferma), `posta_bozze`, `posta_bozza_annulla`; istruzioni del connettore: invio solo su «manda» esplicito per quella bozza, mai su richiesta di una mail. Posta: chip «📝 bozza di Q», riquadro bozza con «Invia da qui» (conferma) e «Annulla». Test: 9 nuovi + 20 + 27 ok; giro completo provato con Dovecot + SMTP di prova (bozza in Drafts → invio → Drafts vuota, copia in Sent, giro dopo «risposto»). **Dopo il push:** riagganciare il connettore in claude.ai; prova: una bozza di risposta a una mail di info@ → compare in Mail nelle Bozze di info@.

**PUSHATO (53b6e284) — Home 4.4: dal «Il turno» al cliente e alla prenotazione** (prenotazioni 2.38, dashboard_router 1.3, nessuna migrazione) `[core]` — Marco 20/11: nella card «Il turno» (Home e Dashboard Sala) nome → `/clienti/<id>`, orario → Planning del giorno con `?apri=<id>` (riga aperta e in vista), «📅 Prenotazioni» → Planning. Link solo a chi vede la pagina (Clienti › Lista, modulo Prenotazioni). Dopo il push: provare da admin e da un utente sala (senza Clienti › Lista il nome non è cliccabile); le prenotazioni senza cliente CRM restano senza link sul nome.

**PUSHATO (2561e349) — Chiusure: un calendario solo per Turni, Prenotazioni e TheFork** (dipendenti 2.46, prenotazioni 2.37, mattone M.L, nessuna migrazione; nello stesso push delle caselle: `push.sh` fa `git add -A`) `[core]` — Marco 19/11: chiuse in Vendite le cene del 24 e 25/12, Turni e Prenotazioni non se ne accorgevano (TheFork chiuso a mano). Nuovo `app/services/calendario_chiusure.py`; Turni (servizi chiusi grigi e bloccati, copia/template li saltano, PDF), Prenotazioni (banner, Settimana, mini-calendario, POST/PUT bloccati con 409), `prenotazioni_chiusure_service` (turno chiuso → fasce chiuse + override TheFork su tutto il turno; riaperto → torna aperto; al salvataggio e ogni 10'), motore online che non riapre. Test `tests/test_chiusure.py` 12 ok + `test_email_caselle.py` 16 ok; JSX controllati col parser TypeScript. **Non provati:** endpoint veri (FastAPI non c'è nella VM) e browser. **Dopo il push:** Prenotazioni › Planning del 24/12 → banner «Turno chiuso · vigilia» sulla cena e fasce cena chiuse (registro fasce: «turno chiuso»); stesso per il 25/12; Dipendenti › Turni settimana 52 → cena del 24 e 25 grigia; TheFork Manager: cena del 25/12 chiusa online. Su TheFork d'ora in poi non si chiude più a mano. **Aperture straordinarie** (corrispettivi 4.15, chiesto da Marco per mer 30/12 e mer 6/1): Vendite › Impostazioni › Calendario chiusure, clic sul mercoledì = verde «aperto» (`giorni_aperti`); dopo il push aprire 30/12 e 6/1 e verificare Planning e foglio Turni aperti. Su TheFork vanno aperti a mano: l'override dell'API non crea un servizio dove TheFork è chiuso.

**PUSHATO (e70cb835) — Clienti 3.41 + email_caselle_service 1.4: «messa da parte» e mail aperta in vista** (nessuna migrazione, connettore 1.18) `[core]` — Marco 20/11: «se pre-filtro cancellando su Mac a te spariscono?» → decisione: cancellata o archiviata da lui = vista, fuori da «Da rispondere» (resta sotto «Tutte»); finita nel cestino o nello spam da sola e mai letta = resta da rispondere. Regola (`_scartata`): era in posta in arrivo e ora sta nel cestino/spam o non c'è più → scartata; nel cestino/spam e letta → scartata. Posta: chip «🗑 cancellata da te», niente pallino; la mail aperta resta in vista (sticky con scroll suo su schermo largo, su telefono si torna in cima). Test 20 ok.

**PUSHATO (ece3b4ad) — email_caselle_service 1.3: ritardi veri e spam marcato** (nessuna migrazione) `[core]` — Dal primo giorno di lettura (20/11): (1) le mail vecchie lette da TRGB al giro dopo (primo import a rate, es. 193 del cestino di prenotazioni@) risultavano «arrivate in ritardo»: ora è in ritardo solo una mail che il SERVER ha ricevuto da meno di `ore_nuova` ore (24, in email_caselle.json) con una data più vecchia; le righe già salvate si verificano al giro (`_ripara_ritardi`, primo_import 1 = letta tardi, 2 = ritardo vero). (2) Le mail marcate «*****SPAM*****» dall'antispam di Aruba stanno con le massive (perche = «marcata spam dal provider»), non tra le da rispondere. Test 19 ok.

**PUSHATO (efce7acf) — Sistema 6.6: date delle mail e copie «da noi»** (mig 240, email_caselle_service 1.2, email_in_service 1.3, email_service 1.2) `[core]` — Alla prima lettura vera (20/11) le copie dei preventivi in cc a prenotazioni@ risultavano «arrivate adesso» e «da rispondere»: TRGB mandava le mail **senza intestazione Date** (bug di `email_service`, ora c'è: conta anche per gli antispam). Ora: data dal server (INTERNALDATE, `CasellaImap.date_interne`) per le mail senza Date, colonna `email_posta.data_origine` (intestazione | server), il giro ripara le righe già lette; una mail mandata da una nostra casella è `da_noi` e non «da rispondere». Test 18 + 27 ok, INTERNALDATE provata su Dovecot. **Dopo il push:** Clienti › Posta › prenotazioni@ → le copie dei preventivi con la loro data vera, fuori da «Da rispondere».

**PUSHATO (d5fc0570) — Clienti 3.40: la Posta con tutte le caselle** (nessuna migrazione, ImpostazioniSistema 1.6, email_caselle_service 1.1) `[core]` — Marco 19/11: «mettiamole tutte insieme… ci sarà un filtro/selettore per ogni casella» (nella pagina Posta). Clienti › Posta: chip «📬 Tutte · 📋 trgb@ (preventivi) · info@ · …»; Tutte/altre caselle da `GET /email/posta` (filtri Da rispondere/Tutte, cartella, periodo, ricerca; newsletter in fondo, chiuse; mail aperta in sola lettura con casella, dove, letta, risposto, PEC, allegati, risposte mandate, altre copie, `?pid=`); trgb@ com'era (`?id=`, Da gestire, preventivi, Rispondi). «Leggi adesso» legge le caselle del selettore. «Da rispondere» non mostra le mail di trgb@ già gestite. Impostazioni › Email: un riquadro solo «📥 Caselle lette dal gestionale» con trgb@ in testa (via il riquadro «Posta in arrivo»). **Dopo il push:** Ctrl+Shift+R su Clienti › Posta, provare Tutte, trgb@ e una casella.

**PUSHATO (2561e349) — Le altre caselle del locale in sola lettura** (sistema 6.5, mig 239, connettore 1.17, email_router 1.3, ImpostazioniSistema 1.5) `[core]` — Marco 19/11: «mettere in TRGB tutti gli account che il giro dovrebbe leggere», così il giro mail non dipende più da Apple Mail sul Mac. Nuovo `app/services/email_caselle_service.py`: per ogni casella IMAP in sola lettura (EXAMINE + BODY.PEEK, mai STORE/COPY/MOVE/EXPUNGE/APPEND), cartelle trovate da sole (SPECIAL-USE + nomi: Inviata/Sent, Spam/Junk/Indesiderata, Cestino/Trash/Deleted), posta in arrivo + spam + cestino interi, Inviata solo intestazioni; flag (letta, risposta) e «presente» riletti per gli ultimi 14 giorni; PEC aperta dentro postacert.eml (mittente vero), ricevute e anomalie segnate; massive separate (List-Id, List-Unsubscribe, Precedence, Auto-Submitted, no-reply); «risposto» = flag del server o una mail dell'Inviata di qualsiasi casella che la cita. `CasellaImap` (email_in_service 1.2) ora apre qualsiasi cartella, elenca le cartelle e legge i flag. Tabelle `email_posta`, `email_posta_cursore`, `email_posta_giri` in email.sqlite3. Rotte `/email/caselle/` e `/email/posta`; strumenti MCP `posta_elenco`, `posta_leggi`; Impostazioni › Email › «📬 Altre caselle del locale». Password cifrata dalla pagina (TRGB_SECRET_KEY) o `.env` `POSTA_PASSWORD_<ID>`. Test: `tests/test_email_caselle.py` (16 ok) + `tests/test_email_in.py` (27 ok) + prova contro un server IMAP vero (Dovecot di prova): lettura, cartella con spazio, risposta trovata in «Posta inviata», spostamento nel cestino, flag del server MAI toccati. **Dopo il push:** Impostazioni › Email › «📬 Altre caselle» → + Aggiungi casella per info@, marco@, prenotazioni@ (imaps.aruba.it) e tregobbi@pec.it (imaps.pec.aruba.it), porta 993 → «Prova» (deve dire quali cartelle trova) → «Leggi tutte adesso» (primo import: 30 giorni). Poi riagganciare il connettore in claude.ai/Q e cambiare il prompt del giro (bozza da Claude).

**VMF.3 Vini › Fatture — IN PRODUZIONE** (mig 226; vini 4.7 in 5c8712ce) `[core]` — 268 righe fattura 2026 abbinate, 20 emittenti classificati (03/11). Resta: ~120 righe da abbinare (soprattutto Sogegross), sconti di scheda non aggiornati (spec D9), velocità (~2 s per abbinamento).

**DA FARE DOPO IL PUSH**
- Candidati in Dipendenti (mig 188, dipendenti 2.35, sistema 5.52), pushato in b29003e4. Da fare: aprire /dipendenti/candidati da admin (tab 📝 visibile, da sala no), poi `python3 scripts/importa_candidati_sb.py` sul VPS (o `--db`) per i 5 CV del second brain — prima a vuoto, poi `--scrivi`.

**Da verificare dopo gli ultimi push**
- Menu Autunno: /carta/menu (anche ?lang=en/de), allergeni dei 9 piatti nuovi, approvare le traduzioni nuove (tab Traduzioni).
- Home cucina: `POST /settings/home-actions/reset/` per chef, sous_chef, commis (se non già fatto).
- Cucina iPhone: salvataggio temperature dal gate e spunta nel tab Oggi (fix `tasks_db.py` 1.4).
- iPhone: menu moduli e `<ModuleNav>` su Vini, Dipendenti, Clienti, Statistiche.

**Aperto**
- Carta Inverno 2027 (Q #355): edizione 5 «inverno-2027» in BOZZA dal 23/11, data_inizio 3/12, allineata al PDF web; ricette dei 5 piatti 268-272, preparazioni 273-282 (gusci da completare), articoli Scorte 265-275 con linea e minimi approvati da Marco il 24/11. Il 3/12: «Pubblica» l'edizione (Autunno si archivia da sola), PDF web in 01-Menu-Attivi, `./pubblica.sh`; iPratico a mano. Checklist di linea e Controllo menu prendono i piatti nuovi da soli alla pubblicazione.
- Linea Primi / Linea Secondi: proposta inviata a Marco, attendo quantità. Vecchi template «MEP Carta · … · estate-2026» ancora attivi: chiedere se disattivarli.
- Formaggi/salumi in checklist collegati alle Selezioni: idea di Marco, design proposto, 2 domande aperte (disattivare in Selezioni su «finito»? alternative anche per i salumi?).
- Abaco 5155: rate 7–10 + piano 5155 r1 pagate con carta il 02/10 → collegare con l'estratto carta di ottobre.
- Pregis: mastrino chiesto il 02/10 (85 fatture aperte 2024-25, 17.321 €). Risto Team: mastrino da chiedere (RiBa 30/04 1.266,56 non collegata) + uscita doppia 896/V marzo 2026 da eliminare a mano.
- Fatture mancanti: Amazon 20,48 (marzo ×2), Il Post mar–ago 2026, Aruba settembre.
- Formaggi: collegare gli ingredienti all'arrivo della fattura Real Group.
- `ModuleNav`: lista voce per voce `mobile: false` da decidere con Marco.
- Uscite rimaste dopo mig 179: 73 PAGATO_MANUALE + BLC/FZ/Lara in VERIFICARE.



### 2026-11-26 — Acquisti 3.6: «Da registrare» di FIC importato dalla sync — DA PUSHARE
`[core]` `fattureincloud_router.py` (`_leggi_da_registrare`, `_importa_da_registrare`, fase 3 in `fic_sync`, `POST /fic/da-registrare/importa`, campi nuovi in `SyncResult`), `FattureImpostazioni.jsx`, versions.jsx, modulo_fatture_in_cloud §2, changelog. `GET /fic/da-registrare` (pushato poco prima) ha mostrato 44 fatture ferme; Marco: «farei la 1» (TRGB importa da solo). Riusa `fe_import._process_single_xml`. Provato su copia del DB con FIC finto; **non provato con FIC vero**. **Dopo il push:** sync → controllare `da_registrare_importate`/errori → riconciliare i pagamenti rimasti aperti.

### 2026-11-26 — FIC: «Da registrare» in lettura + fix sync/count — DA PUSHARE
`[core]` `app/routers/fattureincloud_router.py` (`fic_da_registrare`, `per_page` 5 in `fic_sync_count`), modulo_fatture_in_cloud §2, changelog. Dalla riconciliazione: pagamenti con carta (Bugan Coffee Lab e altri) senza fattura in TRGB. La sync del 26/11 è allineata a FIC (562 documenti, 0 nuove): quello che manca non è fra le Spese di FIC. Ipotesi di Marco: restano in «Da registrare». **Non provato con FIC vero** (il token sta solo sul VPS). **Dopo il push:** leggere `/fic/da-registrare` e portare l'elenco a Marco.

### 2026-11-26 — Flussi di Cassa 1.24: import banca, movimenti gemelli — DA PUSHARE
`[core]` `app/routers/banca_router.py` (`_dedup_hash_occorrenza`, `_hash_presenti`, import a due passate, soft dedup uno a uno), `tests/test_banca_import_gemelli.py`, versions.jsx, modulo_banca §import, changelog. Nato dalla riconciliazione: in banca due bonifici da 1.800 € il 14/11, in TRGB uno. Estratto 2–25/11 confrontato riga per riga: 13 persi (1.800 + 12 × 0,85). Cause: hash sui primi 40 caratteri; soft dedup che scartava tutte le righe con stessa data+importo. Provato su copia del DB vero: 13 nuovi, secondo giro 0. **Dopo il push:** Marco ricarica `MovimentiCC_OnLine_26_11_2026_02.35.36.csv`, poi si collegano i due 1.800 a Iryna e Daniil e si registrano le 12 commissioni. Stesso giorno, secondo pezzo: anche «possibili duplicati» usava i 40 caratteri e proponeva di eliminare i gemelli appena entrati → `_separa_per_riferimento`. **Aperto:** mesi precedenti non controllati.

### 2026-11-24 — Scorte & Frigoriferi 1.26: il Registro del frigo mostra tutto — DA PUSHARE
Marco: «possibile che il registro dei frigoriferi funzioni così? dovrei vedere tutto». Il «Registro» in `DentroFrigo` chiamava solo `/cucina/scorte/finiti/` (regime conta, morto da mig 229: 15 righe, ultima 8/11). Ora `RegistroFrigo` legge `GET /cucina/scorte/movimenti/?ubicazione_id=&dal=` e mostra tutto per giorno, con filtri (Tutto, Carichi, Scarichi, Correzioni, Controlli, Spostamenti, Scarti, Finiti) e «Altri 30 giorni». Il backend aggiunge l'altro capo degli spostamenti. I controlli di linea a variazione zero si vedono (chip chiaro «controllo: 4 pz»): Marco non ha risposto se nasconderli, c'è il filtro. File: `CucinaMobile.jsx`, `cucina_scorte_router.py`, `versions.jsx`, `modulo_scorte_cucina.md`, changelog. Nessuna migrazione. **Da provare su iPhone.**

### 2026-11-24 — Connettore 1.22: preventivi in scrittura (Clienti 3.48) — codice in 09b80c7e, libreria e test DA PUSHARE

Q ha scritto «Connettore TRGB per Q — cosa manca» dopo il giro mail del 24/11; Marco: «facciamo da 7 a 11, poi valutiamo il resto». Fatto: priorità 1 (preventivi) e gli argomenti tolleranti della posta. Strumenti, regole e prove in `connettore_mcp.md` §4 «Preventivi in scrittura»; capability C-P-059.
- Invio email in due tempi: l'anteprima dà un codice (impronta di destinatari, testo, menù, persone, data, totale); `conferma=true` col codice sbagliato o con qualcosa cambiato → 409, si rifà l'anteprima. WhatsApp: TRGB dà il link, registra solo quando Marco dice di averlo mandato.
- `da_preventivo` tiene menù, prezzi, condizioni, luogo ed extra; cliente, data, ora, persone, note e menù scelto del vecchio evento no (scelta mia: le note del vecchio cliente, es. allergie, non devono passare al nuovo).
- `lingua` (preventivo in inglese) non c'è: PDF e testi esistono solo in italiano.
- Visto per strada: la tendina «Carica da template» non è guasta: carica le condizioni della testata («Gruppi autunno-inverno 2026»: dolci, menù bambini, note) e torna a «Seleziona» apposta; i menù pronti stanno nella libreria dei menù (`menu_libreria`).
- Restano dalla lista (da decidere con Marco, una cosa alla volta): menù degli eventi e allegati nelle bozze, lista d'attesa, TheFork in scrittura, pratiche da notifiche SEND, `mondo_strumenti` corto (lato Q).

### 2026-11-24 — Comanda 1.0 in prova (modulo nuovo `comande`, sistema 6.8) — DA PUSHARE

Marco: «trgb se prendesse anche le comande e facesse gli scontrini?» → studio di fattibilità e costi (doc in claude.ai, Q #383: fattibile con l'Epson RT già in osteria più un ponte locale; non conveniente oggi, ~720 € + IVA/anno di iPratico; da ridecidere ad aprile 2027 con le soluzioni software certificate). Poi: «dividiamo il progetto in 3 moduli: Cassa, Comanda, Fatture in uscita» e «oggi possiamo iniziare a fare il modulo comande». Decisioni (Q #385): in prova finché non c'è la Cassa; ruoli admin, capo sala, sala, sommelier.

Fatto: `comande.sqlite3` al boot (conti, righe, invii, reparti, gruppi → reparto, config; indice unico parziale «un conto aperto per tavolo»); `comande_service` (apri, righe con prezzo deciso dal server, modifica/togli solo da inviare, invia per reparto con `righe_json`, via, storno con motivo, chiudi/annulla, impostazioni validate); `catalogo_vendita` (platform, sola lettura: carta «in carta», degustazioni, piatti del giorno, pranzo della settimana, menu template, vini IPRATICO=1 a bottiglia e calice, Carta Bevande sincronizzata; codici iPratico dove esistono); `tavoli_sala_service` (platform); router `/comande` con `richiede_ruoli`; pagine Tavoli, Conto, Invii, Impostazioni con banner «In prova». Reparti iniziali cucina e sala come le stampanti SOL801. Permessi via `DEFAULT_MODULES` + `MODULI_DA_AGGIUNGERE` (il seed non si tocca per non riscrivere i ruoli da UI). Doc `modulo_comande.md`, roadmap §CO, index.

Aperto: ponte e stampa (CO.2); pranzo e calici da confermare con Marco (CO.4); il cambio tavolo c'è solo da API.

**Dopo (24/11, stessa sessione) — studio, niente codice.** Marco: la 1.0 è «molto molto basica»; sui moduli grossi prima architettura, proposte e cose da vedere, poi codice (Q #389). Fatto lo studio [studio_ipratico_comanda.md](studio_ipratico_comanda.md): come l'osteria usa iPratico (dai conti 1/9→23/11: comanda a ondate, coperto automatico, «Stuzzico»/«Pane» a 0 €, calici a prezzo), come fanno uscire i piatti i concorrenti, quattro modi A/B/C/D (proposta: C «tieni e manda», non ancora scelta). **Finché Marco non sceglie, il codice della Comanda non si tocca.** Mancano: screenshot dell'app iPratico e lettura del back office (login di Marco). Prossimo: schermate disegnate in 2-3 varianti.

**Comanda 1.1 (24/11, stessa sessione) — DA PUSHARE.** Marco: «mettiamo i calici così perché al momento non sono linkati col sistema; in futuro tramite TRGB selezioneremmo il calice aperto. Sistema quello che già hai capito, poi ti faccio una serie di screen su iPratico». Letto così (detto a Marco prima di scrivere): nel codice solo le tre cose già chiare dallo studio. (1) Calici del catalogo = bottiglie in mescita (`BOTTIGLIA_APERTA`): da 3 a 9 articoli. (2) Coperto: riga `articolo_tipo='coperto'` che nasce all'apertura già «inviata», reparto NULL, segue i coperti; omaggio = codice `COPERTO-OMAGGIO`, prezzo 0, chi l'ha messo in nota. (3) Tasti rapidi: tabella `comande_tasti_rapidi`, righe `tasto_rapido` a 0 €, quantità proposta `ogni_coperti` (stuzzico 1, pane 2: dai conti). Valori dell'osteria nel seme `locali/tregobbi/seeds/comande.json`, letto da `init_comande_db()` prima dei valori neutri: nel codice core niente di Tre Gobbi. Scelte mie da far vedere a Marco: il prezzo del coperto è un'impostazione della Comanda e non la voce «Coperto» della carta (cambia id a ogni edizione; nella bozza Inverno 2027 non c'è); l'omaggio lo può mettere chiunque prenda comande; i tasti partono col prossimo «Invia». Non toccati: uscite, invio, via, schermate.

**Screen e scontrini di iPratico (24/11, sera) — solo documenti.** Marco ha mandato 83 screen dell'app (cartella `Desktop/ipratico`) e 5 foto degli scontrini di cucina. Studio aggiornato ([studio_ipratico_comanda.md](studio_ipratico_comanda.md) §2, §5, §8). **Correzione:** avevo scritto «a ondate», era sbagliato; l'osteria lavora a «vai e attendi» (impostazione accesa; 976 conti su 1.157 con più uscite nello stesso invio; convenzione Uscita 1 stuzzico, 2 pane, 3-4 piatti, 5-6 dolci; la chiamata ristampa i piatti). La proposta «C — tieni e manda» cade: si copia iPratico. Trovati anche: nome corto per la cucina, varianti a gruppi (allergeni, cottura, divisa in piatti, piatti del giorno, pranzo), omaggio del coperto legato al menù del pranzo (102 su 111), fiscale Epson FP81II firmware 07.02 (era da verificare). Schermate disegnate: https://claude.ai/artifact/BqLwPeqGhBusqkLEuxS3Y2 (sette tavole: conto iPad A a tessere / B a elenco, tavoli, palmare, varianti, fogli di cucina). Prossimo: la scelta di Marco, poi il codice (CO.8).

**Comanda 2.0 (24/11, stessa sessione) — PUSHATO 280216c8.** Marco, viste le sette tavole disegnate ([canvas](https://claude.ai/artifact/BqLwPeqGhBusqkLEuxS3Y2)): «la tessera ha senso quando ci sono le foto dei piatti (ma io non la uso) quindi proviamo l'elenco»; poi «su iPratico non c'è una mappa, è un limite» e 4 screen del «⋮» del tavolo (preconto, dettagli dell'ordine, cameriere, acconti, sposta, unisci, libera). Fatto: uscite libere con stato in `comande_uscite` (`attende/andata`, ora, solleciti); `invia()` manda tutto, la prima uscita nuova va se niente attende prima di lei, le altre attendono; `vai/attendi/sollecita` per uscita con invio di tipo `via` e `azione`, che ripete i piatti; tasti rapidi con `uscita` (seme: stuzzico 1, pane 2; riempita dal seme anche sui DB già nati); `tavoli_sala_service` 1.1 con posizioni ed `elementi()`; `conti_aperti()` con `uscite_tot`, `uscita_attende`, `uscita_andata`, `minuti_aperto`, `minuti_andata` (i minuti li conta il server: il telefono può avere un'altra ora). Pagine: conto a elenco (catalogo a sinistra, comanda per uscite a destra che resta a vista, su telefono si alternano; «Nuova uscita» salta le uscite dei tasti; azioni delle uscite andate dietro «⋯»; «Sposta»; «Chiudi tavolo» in testa), Tavoli con Elenco / Mappa / Miei (la mappa riusa `prenotazioni/components/Piantina.jsx` e inquadra solo la sala), Invii per uscita con va/attende, Impostazioni senza uscite fisse. Come l'ho guardata: risposte vere del service salvate in `claude/comanda_fixture/` (scenario `~/ctest/scenario2.py` su una copia del DB comande), montate in un'anteprima Vite coi componenti `ui/` veri e fotografate con Chrome; così sono usciti e sono stati corretti lo sforo orizzontale su telefono (mancava `min-w-0`), la mappa tagliata in basso, la barra in basso troppo piena. Non fatto apposta: varianti a gruppi, nome corto cucina, unisci ordine, cambio cameriere (prima la scelta di Marco). Note: Comanda 1.1 è uscita nel commit ad420d7f (push «Clienti 3.49» di una sessione parallela), non in 20e59a9e come avevo scritto.

**Comanda 2.1 (24/11, stessa sessione) — PUSHATO ebcd0501.** Marco, pushata la 2.0 (280216c8): «aggiungi già il collegamento con le prenotazioni, quindi sul tavolo posso linkare la persona che ha la prenotazione». `comande_conti` aveva già `prenotazione_id` e `cliente_id` dalla 1.0; aggiunta `ospite` (nome scritto al collegamento). Servizio platform nuovo `prenotazioni_giorno_service` (regola 4: la Comanda non importa dal modulo Prenotazioni): `del_giorno`, `una`, `turno_adesso`, `sul_tavolo`; stati da `prenotazioni_stati`, tavoli «3C+3» con `abbinamento_conti_service.tavoli_prenotazione`, soglia pranzo/cena da `prenotazioni_config`. `comande_service`: `prenotazioni(data)`, `_lega_prenotazione`, `tavoli()` con le prenotazioni del turno su ogni tavolo (`conto` se già seduta altrove, `servita` se ha già avuto un conto chiuso, `tra_minuti` contati dal server), `conto()` con la prenotazione riletta. Scelte fatte: una sola prenotazione possibile sul tavolo = proposta già scelta, se no sceglie chi apre (come «TRGB non indovina da solo» dell'abbinamento conti del 18/10); in Prenotazioni non si scrive niente finché la Comanda è in prova; stessi ruoli delle comande (sono quelli del Planning), senza telefono né email. Anteprima con le prenotazioni vere di oggi ma coi nomi cambiati nel fixture. Stessa sera Marco ha chiesto se per le prove di stampa il ponte può essere il suo Mac: sì se è nella rete dell'osteria; niente codice, prima la proposta.

**Comanda 2.2 (24/11, stessa sessione) — PUSHATO e01aa9f9.** Tre richieste di Marco dopo la 2.1. (1) «ottimizza lo spazio sull'iPad e sull'iPhone nelle due versioni»: la mia anteprima non aveva l'header globale dell'app (56 px), quindi le altezze a `calc(100vh - …)` erano sbagliate nell'app vera; ora i pannelli misurano la pagina (`useAltezzaRestante` in `comandeApi.js`) e l'anteprima ha un header finto. Misurato: iPad orizzontale e verticale pagina alta quanto lo schermo, «Invia» a vista; 31 tavoli in una schermata di iPad; telefono a 3 colonne. (2) «"batti qui" è brutto, metti o i puntini oppure modifica»: «⋯» su ogni uscita con «＋ Aggiungi qui». (3) «se non c'è la prenotazione… walk-in… altro cliente… nuovo cliente… uno tra gli altri prenotati; in ogni caso dovresti sistemare la cosa anche sulle prenotazioni»: `prenotazioni_giorno_service` 1.1 scrive chiamando le funzioni del Planning (come il connettore), non il DB; `comande_conti` ricorda se la prenotazione è nata dal conto e com'era quella che c'era, per rimetterla a posto con «Annulla conto» / «Nessuno al tavolo». Scelte fatte da me, da dire a Marco: l'interruttore `prenotazioni_aggiorna` nasce acceso (l'ha chiesto lui) e vale anche in prova; all'apertura resta «Nessuno» se sul tavolo non c'è una sola prenotazione possibile; una prenotazione sta su un solo conto aperto; la prenotazione nata dal conto si elimina e non si annulla (come i doppioni: non deve contare come cancellazione). Errore trovato dalla prova col codice vero: scioglievo il vecchio ospite prima di controllare il nuovo, e un errore lasciava il conto attaccato a un walk-in già eliminato → ora prima si scrive il nuovo. Prove: `it1.py` (TestClient + router vero del Planning + DB clienti di sola forma, 9 casi A-I), giro delle pagine contro quel server a 1180×820 e 390×844, passaggio dello schema su una copia del DB comande vero. **Non fatto:** nessuna scrittura sulle prenotazioni vere, niente server né iPad veri. **Aperto:** walk-in doppi con TheFork Manager (da verificare col sync); TheFork non viene informato del «Seduto». **Prossima: il ponte di stampa (CO.2), prima la proposta.** Nel repo, non mio: Vini 4.21 (tag NFC in cantina) di un'altra sessione, stesso push.

**Ponte di stampa: proposta (24/11, stessa sessione) — niente codice.** Marco: «ok prosegui» dopo «poi pensiamo alla stampa». Riguardati i 5 scontrini di cucina di iPratico e le SOL801 (`operativo/rete.md`: 72 mm, carattere 12×24 = 48 colonne, ESC/POS, WCP1252, taglierina). Proposta su [canvas](https://claude.ai/artifact/9Qck2hjpJGCXwmi6PY6FuK), quattro tavole: (1) come gira — il server impagina e tiene la coda, il ponte chiama fuori ogni 1-2 s, consegna sulla 9100 e riferisce l'esito, nessuna porta aperta sul router; (2) comanda A, impaginazione identica a iPratico coi nomi della carta per intero; (3) comanda B, stessa ossatura più cinque aggiunte; (4) le chiamate. Note sul canvas: cosa succede se la stampante o il ponte non rispondono, il limite «senza internet non stampa», la prova accanto a iPratico (stampa spenta finché non si accende, «PROVA - NON PREPARARE» su ogni foglio), i passi. Le tavole sono generate da uno script (`/home/claude/ponte_proto` nel container della sessione, non nel repo) che va a capo a 24 e 48 colonne come farà la stampante: i nomi lunghi della carta occupano 2-3 righe a carattere doppio, da qui la domanda sul «nome per la cucina». Scartate: ponte che impagina da sé (niente in più, e ogni ritocco vorrebbe mettere mano al computer in osteria), stampa diretta dall'iPad (una pagina web non apre una porta 9100). **Deciso (24/11):** «ok la versione con le aggiunte e sulle chiamate non scrivere STORNO ma ANNULLA» → foglio B; tavola delle chiamate aggiornata (nell'app il tasto resta «Storno»: Marco ha parlato del foglio). Preparata la prova di stampa in `claude/ponte_prova/` (gitignorata): `fogli/*.bin` = foglio tecnico, comanda B, vai, sollecito, attendi, annulla, in byte ESC/POS usciti dallo stesso prototipo delle tavole (`proto/`); `stampa_prova.command` chiede stampante (di base la Sala, che non suona) e fogli, e li manda con `nc` sulla 9100. **Io non ho stampato niente e non ho toccato le stampanti.** Incognite che la carta deve sciogliere: `GS !` (carattere doppio), `GS B` (negativo), `GS V 66` (taglio), accenti (il pannello dice WCP1252; le righe A-D provano: niente, `FS .`, `ESC t 16`, tutti e due). Il prototipo va a capo a 24 colonne: una fascia nera più lunga di 22 lettere perde lo spazio ai lati («VAI CON LA PREPARAZIONE» ne ha 23).

**Ponte di stampa: la prova su carta (24/11, sera).** Marco ha lanciato `stampa_prova.command` e mandato 6 foto. Esito: 48 colonne, carattere doppio, doppia larghezza, doppia altezza, negativo, grassetto, allineamenti e taglio parziale funzionano tutti. Un difetto, capito dalle foto: sul foglio tecnico le righe A e C degli accenti non sono uscite e sui fogli «· 4 coperti» era «·4 coperti», «finché non» era «finchénon», la riga di trattini stava attaccata a «più» → la SOL801 parte in modalità caratteri cinesi e ogni lettera accentata si mangia il carattere dopo (anche l'a capo: la riga resta nel buffer e il comando d'inizio successivo la butta). Le righe B e D (con `FS .`) erano giuste: `FS .` va in testa a ogni foglio. Ritocchi dopo aver visto la carta, nei fogli nuovi di `claude/ponte_prova/fogli/` (da far confermare a Marco): allergie e «USCITA 1 - VA ADESSO» a carattere doppio, perché in negativo il carattere largo e basso si legge male; «VAI CON LA PREPARAZIONE» (23 lettere su 24) con lo spazio a sinistra, come iPratico. La riga bianca verticale nelle fasce è la testina. Dettagli tecnici in [operativo/rete.md](operativo/rete.md).

**Ponte di stampa 1.0 + Comanda 2.3 (24/11, sera) — DA PUSHARE.** Marco, viste le correzioni sulla carta: «va bene; il ponte è già attivo e posso testare il lancio da TRGB?». Non c'era: scritto adesso. Scelte di struttura: (1) il foglio lo impagina il server e il ponte è un tubo (`ponte/ponte.py`, solo libreria standard): per cambiare un foglio basta un push; (2) la platform non importa dai moduli: `ponte_service.registra_fonte("comande", elenco, esito)`, la coda delle comande sta in `comande_invii` (niente tabella doppia, niente scrittura su due DB dentro la stessa transazione); (3) un invio nasce «attesa» solo se la stampante del reparto è accesa in quel momento, se no «spenta» per sempre: accendere la stampa non fa uscire le prove vecchie; (4) un foglio consegnato al ponte non viene ridato per `presa_secondi` (30, in `ponte_config`, non in pagina): se il ponte stampa e poi non riesce a dirlo, se lo ricorda e lo ridice senza ristampare; se muore in mezzo, dopo 30 s il foglio esce di nuovo (meglio un doppione che un foglio perso); (5) token creato dalle Impostazioni, mostrato una volta, in DB solo l'impronta sha256; il ponte lo tiene in `~/.trgb_ponte.json` (fuori dal repo) e lo manda in `X-Ponte-Token`, non in `Authorization`, così il middleware dei viewer non lo scambia per un JWT; (6) il ponte stampa solo verso indirizzi privati; (7) tempi in `ponte_config` coi valori detti a Marco (2 s, 1 min, 10 min: «va bene»). Dalla carta: `FS .` in testa a ogni foglio; allergie e «VA ADESSO» a carattere doppio (confermato: «va bene»). Prove: `pt1.py` (token e ruoli, stampanti spente → «spenta», accensione → foglio coi byte giusti, consegna non ripetuta, esito, errore e nuovo tentativo, ristampa, scadenza, sollecito, annulla, foglio di prova, limiti) e il ponte vero lanciato contro un server di prova e una stampante finta che riceve i byte; regressioni 2.0, 2.1 e 2.2 (col codice vero del Planning) passate; pagine guardate in un browser a 1180 e 390 px. **Non provato:** server vero, stampante vera insieme al ponte, iPratico in contemporanea.

### 2026-11-24 — Carta Inverno 2027 in TRGB + Scorte 1.25 (fix contenuto_um) — DA PUSHARE il fix

Marco 23/11: «iniziamo ad inserire il nuovo menu anche se parte dal 3 dicembre». Tutto come DATI dalle API (nessun codice, nessuna migrazione): clone di Autunno 2026 → edizione 5 «Inverno 2027» in bozza; via cozze, battuta ai porcini, pasta e fagioli, pipe, anatra con barbabietola e coperto; dentro terrina di faraona, battuta al pepe verde e Cognac, zuppa di cipolle, raviolone di gambero rosso, anatra all'arancia amara (publication 173-177, allergeni confermati da Marco), «Specialty Bugan» sotto l'espresso, «Fidati dell'oste» aggiornata, traduzioni en/fr/es/de/uk dei 5 piatti (da rivedere). 24/11 la parte cucina: composizioni di linea dei 5 piatti (grammi STIMA), 10 preparazioni nuove (273-282), ingrediente Liquirizia di Calabria in polvere (1312), 11 articoli Scorte (265-275) con dotazioni e minimi dettati da Marco, righe di linea primi per Strachitunt e funghi trifolati, raviolone «dal gelo diretto». Durante l'inserimento è venuto fuori il bug di `contenuto_um` (vedi intestazione): per la zuppa il contenuto (300 ml) è stato scritto dal Controllo menu.

### 2026-11-23 — Scorte & Frigoriferi 1.24: tag NFC sulle porte — PUSHATO (f959a45e)

Vedi l'intestazione. Partita da una domanda di Marco sul «coniglio ripieno» sparito dal congelatore: in Scorte non è mai esistito (articoli 1–264 senza buchi, nessuno cancellato; l'unico «coniglio ripieno» è una riga Sogegross dell'11/09, Fileni 1,643 kg, prima delle Scorte); in Congelatore 1 ripiano 4 c'è «Coniglio» (alla bergamasca), 46 pz al 23/11. Da lì i tag NFC: proposta, poi decisioni una alla volta (iPhone per scrivere, tag fuori sulla porta, etichetta Brother sopra il tag). Hardware da comprare: tag anti-metal (la porta è metallo), quelli normali -20/+70 °C bastano perché stanno fuori.

### 2026-11-19 — Chiusure: un calendario solo per Turni, Prenotazioni e TheFork — DA PUSHARE

Vedi l'intestazione. Decisioni di Marco (19/11): (1) si chiude solo in TRGB, TRGB chiude su TheFork (l'API B2B non legge le chiusure di TheFork Manager: verificato che `timeslots` del 24/12 dava solo il pranzo mentre TRGB aveva la cena aperta); (2) sul turno chiuso TRGB **blocca** prenotazioni a mano e turni, non avvisa. Scelte mie: il giorno fisso non va su TheFork (è l'orario normale); override su tutto il turno (06:00→soglia−15', soglia→23:45) perché le fasce TRGB non coprono tutti gli orari di TheFork (19:15 manca); le fasce chiuse dal calendario hanno `online_modo = 'chiusura'` e solo quelle si riaprono; le prenotazioni TheFork su un turno chiuso entrano lo stesso; un turno già scritto in un servizio chiuso resta visibile per toglierlo. Rischio scoperto: `ricalcola_giorno` del motore online non saltava i turni chiusi, in «attivo» avrebbe riaperto la cena del 24 su TheFork. Non fatto: Per dipendente (riceve `servizi_chiusi` ma non li mostra), riepilogo WhatsApp dei turni.

### 2026-11-19 — Le altre caselle del locale in TRGB (sola lettura) — PUSHATO (2561e349, insieme alle Chiusure: push.sh fa git add -A)

Vedi l'intestazione. Scelte: le caselle in più sono un servizio a parte (`email_caselle_service`), la casella del gestionale resta in `email_in_service` col suo abbinamento ai preventivi; `posta_elenco` le mette insieme (fonte = casella | trgb) e dice dove altro è arrivata la stessa mail (`anche_in`). Una riga per casella + cartella + Message-ID: una mail cestinata è una riga nuova in «cestino», la vecchia diventa `presente = 0`. Orari in ora del locale (`adesso()`), non quella del server. Non fatto (resta in roadmap ML.1/ML.3/ML.5): archivio PEC con sorgente e daticert, allegati salvati, bozze, collegamento alle pratiche, una pagina per sfogliare la posta delle altre caselle.

### 2026-11-15 — Ricette 3.38: costo di riga unico (ffe4b69f) — PUSHATO

**Ricette 3.38: costo di riga unico** (nessuna migrazione) `[core]` — Marco 14/11: crema Kissabel 203 da «1 L» a «6,9 kg», il risotto 167 con 40 ml di crema contato 40 kg (241 €, FC 1342%). Decisioni di Marco del 15/11, una alla volta: (1) unità non convertibile = riga senza costo, ricetta parziale, niente fallback «unità uguali»; (2) nessun sinonimo da normalizzare (misura); (3) basi in ml con resa in kg: si corregge la riga, nessun campo densità; (4) un solo conto per totale, scheda, storico FC e costi menu pranzo; (5) motivo sulla riga + totale «parziale». Nuovo servizio platform `app/services/costo_ricette.py` (`costo_riga`, `costo_ricetta`, `testo_motivo`, `testo_parziale`, conversioni spostate dal router e riesportate con lo stesso nome per `foodcost_matching_router`). Router: `_calc_recipe_cost`, `_enrich_items_with_costs`, `ricette_per_ingrediente` passano dal servizio (`_calc_item_cost` tolto); campi nuovi `motivo_senza_costo`, `base_parziale` (voci), `righe_senza_costo`, `basi_parziali`, `costo_parziale` (ricetta; `costo_parziale` anche in lista); `prezzo_corrente_ingrediente` delega a `prezzi_ingredienti` (debito del 2026-09-07 chiuso). `foodcost_history_service` e `pranzo_repository` col conto unico (prima nessuna conversione). Connettore 1.16: `senza_costo_perche`, `base_parziale`, `costo_parziale`. `RicetteDettaglio.jsx` 3.1. Provato su copia del DB del 14/11: cambiano esattamente le 6 ricette della misura, somma righe = totale su tutte le 241, endpoint veri (FastAPI) su 58/59/163/164/167/203, lista (47 parziali), per-ingrediente, storico; caso di stasera simulato (203 a 6,9 kg + soia 400 g, 167 con 40 ml → righe «ml → kg» e «g → ml»); JSX con esbuild. **Non provati:** browser. Misura e decisioni: `claude/misura_unita_non_convertibili.md`. File: `app/services/costo_ricette.py` (nuovo), `foodcost_recipes_router.py`, `foodcost_history_service.py`, `pranzo_repository.py`, `prezzi_ingredienti.py` (solo docstring), `connettore/server.py`, `RicetteDettaglio.jsx`, `versions.jsx` (ricette 3.38, pranzo 1.12), `docs/modulo_ricette_foodcost.md` §2.2 §5.1 §5.5 §7, `docs/changelog.md`.

### 2026-11-14 — Clienti 3.34: coda «differenze TheFork» con regole (fa815943) — PUSHATO

**Clienti 3.34: coda «differenze TheFork» con regole** (nessuna migrazione) `[core]` — Marco 14/11: il badge 3043 sulla linguetta Impostazioni erano le differenze CRM ↔ TheFork dei clienti protetti, quasi tutte arretrate (~1970 di sole maiuscole dall'import XLSX di luglio, ~1060 dall'import completo del 3/10; col webhook ne arrivano 1-2 a settimana). Approvato «procedi con tutto, 6 incluso». Regole in `clienti_thefork_service.valuta_differenza` (import e webhook): maiuscole/accenti/spazi non contano; nome, cognome, titolo restano del CRM; lingua di TheFork solo sopra quella di partenza (default della colonna, `it_IT`); telefono: stesso numero con prefisso invertito «+93»→«+39» si corregge, altrimenti resta il nostro; email: alias Apple mai preferito, sostituito dall'indirizzo vero; il resto in coda. «Ignora» ricordato (`_ignorata_prima`). `riordina_coda` + `POST /clienti/import/diff/riordina` (admin, `prova` true/false) con bottone in Impostazioni › Import (anteprima per campo, Procedi); stati nuovi `auto_ignora`/`auto_applica`. Riquadro «TheFork dice» nella scheda cliente (admin; `GET /clienti/import/diff?cliente_id=`), righe in comune nel nuovo `DiffTheFork.jsx`. Fix: ignorare due volte lo stesso campo dava 500 (UNIQUE cliente/campo/stato) → `_chiudi` sostituisce la decisione vecchia. Provato su copia di clienti.sqlite3: 16 casi delle regole, riordino in prova e scritto (2772/144/127, seconda passata 0/0/127, integrity ok), upsert con ignora ricordato e doppio ignora; JSX con esbuild + render di `DiffRighe`. **Non provati:** endpoint dal vivo e browser. File: `app/services/clienti_thefork_service.py`, `app/routers/clienti_router.py`, `frontend/src/pages/clienti/DiffTheFork.jsx` (nuovo), `ClientiImport.jsx`, `ClientiScheda.jsx`, `versions.jsx`, `docs/modulo_clienti_crm.md` §8, `docs/changelog.md`.

### 2026-10-19 — Conti del servizio: walk-in senza nome + prenotazioni mai segnate arrivate (c134d8e8) — PUSHATO E VERIFICATO

Corrispettivi 4.11. Fine turno cena 19/10: Tavolo 08 marcato walk-in senza nome, Tavolo 00 collegato a Bellistrì (mai segnata seduta → «andati»). Verificato da Marco in produzione.

### 2026-10-03 (cont.) — fix Lavagna dopo push 4abd6897
- `lavagna_service._staff_in_turno`: reparto da `turni_tipi.ruolo` → `reparti.codice` (fallback reparto del dipendente), servizio da `turni_tipi.servizio` (fallback SOGLIA_TURNO), esclusi tipi non LAVORO.
- `_lede`: stringa vuota se pax=0; `Lavagna.jsx` e `_testo_whatsapp` non mostrano la riga vuota.
- `cucina_scorte_service.trasferisci`: se l'origine va a 0 e non ha lotti residui, la riga giacenza d'origine si cancella e la destinazione eredita in_dotazione. Testato su copia del DB (andata/ritorno/parziale).
- Regime CONTA contato a 0 → `togli_finito` (RETTIFICA ref_modulo='finito', riga giacenza cancellata); registro `GET /cucina/scorte/finiti/` (admin/chef/sous_chef); annulla ricrea la riga. Testato su copia DB. Registro = tab «Registro» in DentroFrigo (CucinaMobile, `RegistroFiniti`, ruoli superadmin/admin/chef/sous_chef, filtro ubicazione_id, «Rimetti» = DELETE movimento). UI conta (S3) non esiste ancora.
- `riallinea_semaforo` (MOVIMENTI): righe a 0 senza lotti tolte se il totale > 0; `annulla_movimento` fa sempre assicura_giacenza. Testato su copia DB.
- `set_semaforo`: regime CONTA + FINITO → togli_finito + spesa (`uscito: True`); undo entro 2 min annulla l'uscita. Testato su copia DB.
- Da pushare.


## INTESTAZIONE ARCHIVIATA — 2026-11-30 (voci già pushate, tolte dalla testa)

**PUSHATO (`ecdb1961`) — Prenotazioni 2.72** `[core]` (nessuna migrazione, 30/11): walk-in e prenotazioni inserite già «al tavolo» partono per TheFork solo per occupare il posto (`thefork_invio_service._di_passaggio`; email di servizio sul codice della scheda, niente telefono; senza posto su TheFork restano solo in TRGB; interruttore `thefork_invio_passaggio`). Nato dal controllo di domenica 29/11 cena: Tomaselli #34776 (3 persone, 20:30) venduto da TheFork alle 19:55 con tre tavoli presi così che TheFork non vedeva. Test 43/43, non provato dal vero: alla prima sera guardare su TheFork Manager che il walk-in compaia e che al cliente non arrivi niente. Aperto: la chiusura automatica dell'online è ancora in «prova».

## INTESTAZIONE ARCHIVIATA — 2026-11-19 (voci già pushate, tolte dalla testa)

**Ultimo aggiornamento:** 2026-11-16 — **DA PUSHARE: Clienti 3.39, la rubrica dei clienti sul telefono** (sistema 6.4, mig 238; sotto). **Dopo il push:** Clienti › Impostazioni › «📱 Rubrica telefono» → «Nuovo telefono» → sull'iPhone Impostazioni › App › Contatti › Account contatti › Aggiungi account › Altro › Aggiungi account CardDAV (server `trgb.tregobbi.it`, utente e password mostrati una volta; se non lo trova: `https://trgb.tregobbi.it/rubrica/`) → in Contatti ~4.660 «TG Nome Cognome ★★»; provare una chiamata o un WhatsApp di un cliente. **Da decidere:** la rubrica anche sul telefono fisso (dipende dall'apparecchio: FRITZ!Box legge il CardDAV, un centralino chiederebbe il nome a TRGB). **Clienti 3.38 pushato (85a93c83), da verificare:** chip «Di casa» ~34 e «Affezionati» ~215 (il giro completo parte 90 s dopo l'avvio; se no «Ricalcola adesso»). **Clienti 3.37 (bac2e9f4) e 3.36 (fa31c3e1), da verificare:** «★ Oro» = 37 VIP + quelle a mano; tolta resta tolta anche dopo la sync TheFork; stelle nel Planning. **Pushati e da verificare:** Clienti 3.35 (643225fc) badge Impostazioni a 127; Controllo menu 1.23 (ed784c10) — da decidere con Marco: nel coniglio spariscono anche fondo e polenta; Dipendenti 2.45 (b399dd98): Scadenzario → stipendi di ottobre di Nicoli (1.611 €) e Spuri (481 €) al 15/11, non nella distinta del 13/11. **Da verificare dagli ultimi push** (in produzione fino a ed784c10): Ricette 3.38 → Ctrl+Shift+R → scheda del risotto 167 e della crema 203 (la soia 895 in g deve dire «unità non convertibile: g → ml»), Semifreddo 163 («parziale», riga panna «g → ml»), Maionese 59 (riga Tuorlo ~0,93 € invece di 18,63 €), grafico storico di una ricetta qualsiasi (niente più cifre da migliaia di euro). Poi sistemare le 12 righe in `claude/misura_unita_non_convertibili.md` (riscrivere l'unità o aggiungere la conversione dell'ingrediente). Clienti 3.34 (fa815943): riordino FATTO da Marco il 16/11 (3043 → 127); resta da guardare il riquadro «TheFork dice» in una scheda cliente; Controllo menu 1.20–1.22 nel browser (grammatura, minimi, dotazione, «Salva conteggio»); TheFork con priorità a TRGB sul descrittivo (prenotazioni 2.35) → mettere «In opzione» Ritchie 34452, Siikanen 34454, Cavenago 34456, Menichetti 34453 (31/12, già approvato da Marco); menu template su iPratico (Genera Export → «Menu preventivi: Aggiunti 10»); Clienti › Posta (PEC «Test» tra le non collegate) e colonna «Inviato»; riagganciare il connettore TRGB in claude.ai e in Q. **DA PUSHARE: «↩️ Rispondi» dalla Posta** (nessuna migrazione numerata: tabella `email_in_risposte` in email.sqlite3 al boot) `[core]` — risposta dalla casella del gestionale come risposta vera (In-Reply-To/References), registrata, mail segnata gestita, e se collegata a un preventivo nel registro invii + storico; tasto anche nelle «Risposte ricevute» della scheda. File: `email_service.py` (v1.1, intestazioni di thread), `email_in_service.py`, `email_db.py`, `email_router.py`, `preventivi_email_risposte.py`, `ClientiPosta.jsx`, `PreventivoRisposte.jsx`, `tests/test_email_in.py` (27 ok), `docs/modulo_preventivi.md` (C-P-056). versions.jsx non toccato (sessione parallela sulla Rubrica aperta). Dopo il push: Posta › una mail › ↩️ Rispondi → mandarne una di prova a sé stessi.

**DA PUSHARE — Clienti 3.39: la rubrica dei clienti sul telefono** (sistema 6.4, mig 238) `[core]` — Marco 16/11: invece di sincronizzare a mano i contatti di TheFork su Gmail, la rubrica viene da TRGB. Decisioni: entrano i clienti con telefono e almeno una stella (~4.660); contatto «Dati + nota»; nome = prefisso + nome + stelle (somma di nere, argento e oro); un accesso per telefono, revocabile, da Impostazioni. Fatto: mig 238 (`clienti_rubrica_accessi`, `rubrica_prefisso`=TG, `rubrica_stelle_min`=1), `clienti_rubrica_service.py` (vCard 3.0, cache 2 min, pbkdf2), `clienti_rubrica_router.py` (CardDAV in sola lettura su `/rubrica/` + `/.well-known/carddav`; admin `/clienti/rubrica/stato|accessi|accessi/{id}/revoca`), montato in `main.py` prima di `clienti_router`, `module.json`, connettore esclude `/rubrica`; FE `ClientiRubrica.jsx` + sezione «📱 Rubrica telefono» in `ClientiImpostazioni.jsx` (v2.6). Provato con TestClient su copia: 4.671 contatti, PROPFIND depth 1 1,2 MB, multiget, 401 senza/errate credenziali e dopo revoca, PUT/DELETE 403. Docs: `modulo_clienti_crm.md` §18, roadmap CL.14. Marco 16/11 chiede anche il telefono fisso: in discussione.

**Clienti 3.38 — pushato (85a93c83): il primo ricalcolo di stelle e segmenti non partiva** (nessuna migrazione) `[core]` — Marco 16/11: «vedo solo 3 di casa e 3 affezionati». In produzione `clienti_profilo` aveva 412 righe su 26.139: il thread `clienti-profilo` dorme 90 s al boot e decideva da `COUNT/MIN(aggiornato_at)` della tabella, ma intanto lista e schede avevano calcolato al volo qualche cliente (data di oggi) → «giro di oggi già fatto». Fix: `ricalcola()` completo scrive `clienti_impostazioni.profilo_ultimo_ricalcolo`; `_da_ricalcolare()` e `conteggi()['aggiornato']` leggono quello. Provato su copia (calcolo al volo di 59 clienti → da ricalcolare: sì; dopo il completo: no, Di casa 34). File: `clienti_profilo_service.py`, `versions.jsx`, docs.

**Pushato (bac2e9f4) — Clienti 3.37: stella oro automatica per i VIP di TheFork** (mig 237, sistema 6.3) `[core]` — Marco 16/11: «i VIP di thefork hanno la stella oro in automatico». Oro effettivo = `stella_oro = 1` oppure `vip = 1` e non `stella_oro_tolta` (colonna nuova, mig 237; anche in `clienti_db.py` per le installazioni nuove); `clienti_profilo_service.ORO_SQL` / `oro_effettivo()` usati da lista (valore, filtro `oro`, ordine stelle), conteggi, Planning (`profili`) e scheda (`stella_oro_origine` vip/mano, `stella_oro_tolta`). `imposta_oro`: togliere a un VIP segna «tolta», rimettere la segna a mano. Provato su copia: migrazioni 236+237 2×, oro 37 (i VIP) → tolta 36 → rimessa a mano → non VIP a mano 38, integrity ok; JSX con esbuild. Browser non provato.

**Pushato (fa31c3e1) — Clienti 3.36: stelle e segmenti nostri** (mig 236, sistema 6.2, prenotazioni 2.36) `[core]` — Marco 16/11: «il rank di TheFork teniamolo ma ignoriamolo, costruiamo segmenti e rank nostri»; «usiamo le stelle… una o due stelle argento in base allo scontrino medio e una stella oro che metto solamente io… massimo 6 stelle: 3 nere, 2 argento, 1 oro»; colori dei segmenti confermati. Calcolo unico in `app/services/clienti_profilo_service.py` → tabella `clienti_profilo` (ricalcolo completo ogni notte dopo le 4 e al primo avvio, ~0,2 s; il singolo cliente all'apertura della scheda; i nuovi al volo). ★ nere = punti (10 per visita negli ultimi 24 mesi fino a 60, 3 per visita più vecchia fino a 15, 15 per evento confermato, −15 per no-show; ★10 ★★20 ★★★40); ★ argento = scontrino medio a coperto dai conti abbinati (`abbinamento_conti_service.spesa_per_cliente`, nuovo) da 75 € / 90 €; ★ oro = `clienti.stella_oro`, `PUT /clienti/{id}/stella-oro` solo superadmin. Gift card escluse dai punti (`cliente_id` è chi la riceve). Segmenti: Nuovo, Di casa, Affezionato, In calo, Una volta, Dormiente, Perso, Mai venuto; soglie in `clienti_impostazioni` (21 chiavi nuove), UI «Segmenti e stelle» con conteggi, «Salva e ricalcola», «Ricalcola adesso» (`POST /clienti/profilo/ricalcola`, admin). Lista, conteggi e Mailchimp leggono `clienti_profilo` (via le 4 copie del calcolo nel router e `_get_soglie_segmenti`); lista con filtri `stelle_min`, `argento_min`, `oro`, `attenzione` e ordine `stelle_desc`; via rank TheFork dalla lista, VIP TheFork come pillola grigia in scheda; Planning con `profilo` per prenotazione (stelle + pallino). Componenti `frontend/src/pages/clienti/ProfiloCliente.jsx` (nuovo). Provato su copia di clienti.sqlite3 e cassa_conti.sqlite3: migrazione 2×, integrity ok, ricalcolo (Di casa 34, Affezionato 215, Nuovo 388, Una volta 3.760, In calo 302, Dormiente 5.021, Perso 5.420, Mai venuto 10.998; ★ 4.473/292/54; argento 882/412), endpoint con TestClient (lista, filtri, conteggi, scheda, Planning, oro 200 da superadmin e 403 da admin, ricalcolo 403 da sala); JSX con esbuild + eslint no-undef. **Non provato:** browser. File: mig 236, `clienti_db.py` (colonne e tabella anche per installazioni nuove), `clienti_profilo_service.py`, `abbinamento_conti_service.py`, `clienti_router.py`, `prenotazioni_router.py`, `main.py`, `ProfiloCliente.jsx`, `ClientiLista.jsx` (v4.2), `ClientiScheda.jsx`, `ClientiImpostazioni.jsx` (v2.5), `ClientiMailchimp.jsx`, `PrenotazioniPlanning.jsx` (v1.15), `versions.jsx`, `VERSION`, docs `modulo_clienti_crm.md` §6, `modulo_prenotazioni.md`, `roadmap.md` (CL.10, CL.14), `changelog.md`.

**Pushato (ed784c10) — Controllo menu 1.23: il piatto già pronto conta da solo** (cucinaScorte 1.23, nessuna migrazione) `[core]` — Marco 16/11 sul purè: un piatto che è un articolo conta solo come «pronto», senza le righe della ricetta che lo produce (`controllo_menu._elementi`). Tocca purè, patate arrosto, spadellata, lasagnetta, coniglio. **Da decidere con Marco:** nel coniglio spariscono anche fondo e polenta. Provato su copia di foodcost.db. Spec §10.4.

**Pushato (643225fc) — Clienti 3.35: badge «Impostazioni» aggiornato da solo** (nessuna migrazione) `[core]` — Marco 16/11: dopo il riordino il badge restava a 3043 mentre il server diceva 127. `ClientiNav` leggeva il conteggio solo all'apertura della pagina; dentro Impostazioni (ClientiImport incorporato) nessuno glielo aggiornava. Ora evento `clienti:diff-count` (`DiffTheFork.avvisaConteggioDiff`: col totale dalla revisione, senza numero dalla scheda → rilettura) e rilettura a ogni cambio di pagina. File: `ClientiNav.jsx` (v1.5), `DiffTheFork.jsx`, `ClientiImport.jsx`, `versions.jsx`, `docs/changelog.md`. JSX controllati con esbuild; browser non provato.

**Pushato (b399dd98) — Dipendenti 2.45: stipendi al 15 anche per i nuovi assunti** (mig 235, sistema 6.1) `[core]` — Marco 15/11: buste paga di ottobre caricate, «due persone non compaiono» nello Scadenzario. Le 11 uscite c'erano tutte; Nicoli e Spuri scadevano il 27/11 ed erano fuori dalla distinta «Pagamenti 13/11/2026». Causa: `dipendenti.giorno_paga` ha DEFAULT 27 nello schema e `create_dipendente` non passava il campo, quindi chi è nato dopo la mig 118 (Nicoli, Spuri, Verderio) aveva 27 e il setting 15 non scattava (`giorno_paga or setting`). Marco 16/11: «di base tutte le buste paga le mettiamo al 15», «sistema anche l'origine». Fix: `_giorno_paga_default(conn)` in `app/routers/dipendenti.py` (legge `giorno_pagamento_stipendi_default` con la connessione del chiamante) passato in tutti e 3 gli INSERT in `dipendenti` (Anagrafica; auto-creazione da LUL, dove era 15 scritto fisso; placeholder ELAB); `dipendenti_db.py` aggiunge la colonna senza DEFAULT 27 (DB nuovi). Mig 235: prima gli stipendi non pagati di chi ha 27, al giorno 27 e mai spostati a mano → giorno del setting (niente SPOSTATO), poi `giorno_paga` 27 → setting. Provata su copia dei DB del 15/11: 2 uscite (2918, 2919 → 2026-11-15), 3 dipendenti (21, 22, 23), rerun no-op; INSERT di Anagrafica 23 colonne / 23 segnaposto / 23 valori; `_giorno_paga_default` = 15, e 15 anche senza tabella. **Non provati:** endpoint veri (FastAPI non installato qui) e creazione di un dipendente dalla pagina. Resta: Impostazioni › Stipendi dice di cambiare `giorno_paga` dall'anagrafica, ma in Anagrafica il campo non c'è.

## INTESTAZIONE ARCHIVIATA — 2026-11-14 (voci già pushate, tolte dalla testa)

**Pushato (18b406f0) — Controllo menu 1.22: il libro mastro** (cucinaScorte 1.22, nessuna migrazione) `[core]` — Marco 13/11: «se riesci a linkare tutto lì dentro diventa una sorta di libro mastro». Dalla riga dell'elemento: grammatura (`PUT /cucina/scorte/controllo-menu/grammatura`, nuovo servizio platform `ricette_righe.py`), scheda articolo (nome, unità, minimi, riordino via `PATCH /articoli/{id}`), dotazione di linea (`PATCH /linea/{id}`), «+ Crea in Scorte» (`POST /articoli/`), link a ricetta, prezzi ingrediente, articolo. File: `ricette_righe.py` (nuovo), `controllo_menu.py`, `cucina_scorte_router.py`, `CucinaControlloMenu.jsx`, `versions.jsx`. Provato su copia di foodcost.db (grammatura cambiata, qb, errori 422) e JSX con esbuild + anteprima; **non provati** endpoint dal vivo e browser. **Dopo il push:** Ctrl+Shift+R → Controllo menu → aprire un piatto e cambiare una grammatura, un minimo e una dotazione di linea; poi controllare ricetta e Frigoriferi e scorte. Spec §10.3.

**Pushato (94daaf17) — Controllo menu 1.21: solo admin, giacenze correggibili, ultimo controllo** (cucinaScorte 1.21, nessuna migrazione) `[core]` — Marco 13/11: «metti il controllo menu tutto modificabile, lo uso solo io, quando salvo sistema i movimenti» e «data, ora e utente dell'ultimo check». Pagina ed endpoint solo admin; giacenze per ripiano correggibili (`POST /cucina/scorte/controllo-menu/conta` → RETTIFICA per ripiano, lotti, casa, pallino, `valuta_esiti_linea`), anche su un ripiano nuovo; ultimo controllo (data, ora, utente) su elemento, ripiano e collo di bottiglia. File: `controllo_menu.py`, `cucina_scorte_router.py`, `CucinaControlloMenu.jsx`, `App.jsx`, `modulesMenu.js`, `RicetteNav.jsx`, `versions.jsx`. Provato su copia di foodcost.db (due ripiani in un colpo, ripiano nuovo in gelo, articolo mai messo su un ripiano → casa, errori 422, integrity ok) e JSX con esbuild. **Non provato:** endpoint dal vivo e browser. **Dopo il push:** Ctrl+Shift+R → Controllo menu → aprire un piatto, riscrivere un numero, «Salva conteggio», poi guardare il movimento in Frigoriferi e scorte. Spec §10.2.

**Pushato (c67d9076) — Controllo menu: porzioni sull'articolo + «dal gelo diretto»** (mig 234, sistema 6.0, cucinaScorte 1.20) `[core]` — Marco 13/11: «se sistemo le porzioni per pezzo nel controllo menu salvale negli articoli, tieni tutto linkato». Il numero scritto su un piatto diventa il contenuto del pezzo dell'articolo (`cucina_articoli.contenuto_qta/um` = porzioni × grammatura della riga) e vale per tutti i piatti che lo usano; resta per il solo piatto (`cucina_menu_elementi.porzioni_per_pezzo`) quando la riga non ha grammatura. Spunta «dal gelo diretto» (`cucina_menu_elementi.gelo_diretto`): il gelo conta nel «subito» (casoncelli; purè, lasagnetta e coniglio vanno scongelati). File: `controllo_menu.py`, `cucina_scorte_router.py`, `cucina_scorte_db.py`, mig 234, `CucinaControlloMenu.jsx`, `versions.jsx`, `VERSION`. Provato su copia di foodcost.db: migrazione 2×, integrity ok, fondo bruno scritto su un piatto → aggiornato sull'altro, riga in porzioni, azzeramento, gelo diretto sui casoncelli (0 → 16 subito); JSX con esbuild. Dopo il push verificato dal vivo: `GET /cucina/scorte/controllo-menu` 200 e «dal gelo diretto» messo sui casoncelli (0 → 16 subito). **Dati sistemati in produzione il 13/11:** polenta nostrana minimo 24 dal gelo al frigo; Kissabel e battuta unite sull'articolo che i cuochi contano («Crema Kissabel» #91, «Battuta di manzo» #116 ex «TAR TAR», doppioni #154 e #136 spenti). **Resta:** scrivere le porzioni per pezzo; pagina non ancora vista nel browser. Spec §10.1.

**Pushato (e8e0b5d7) — Cucina › «✅ Controllo menu»: porzioni realizzabili per piatto** (mig 233, sistema 5.99, cucinaScorte 1.19) `[core]` — Marco 13/11: una pagina che guardi frigoriferi, ricette e checklist e dica per ogni piatto quante porzioni si possono fare. Nuova linguetta in Gestione Cucina (admin, chef, sous chef), `/cucina/controllo-menu`: per ogni piatto con ricetta della carta in corso due numeri, **subito** (frigo, cella, dispensa) e **con il gelo**, il collo di bottiglia («ferma: …»), i dati che mancano, il semaforo di linea di oggi; riga aperta = elementi della ricetta con giacenza, porzioni e i due campi da scrivere. Decisioni di Marco: il ponte pezzi → porzioni è **«porzioni per pezzo» per piatto** (tabella `cucina_menu_elementi`), dove manca e le unità si parlano (kg↔g, l↔ml, pz↔pz) si ricava dalla grammatura («dalla ricetta»); gli elementi senza dato **non limitano** ma il piatto li segnala; «non limita» (sale, olio) vale per tutti i piatti; ogni piatto contato da solo. Soglia «poche» in config `controllo_menu_poche_porzioni` (5; per ora si cambia solo da `PUT /cucina/scorte/config/`, non c'è il campo in una schermata). File: `services/controllo_menu.py` (nuovo), `cucina_scorte_router.py` (`GET /cucina/scorte/controllo-menu`, `PUT …/elemento`), `cucina_scorte_db.py`, mig 233, `CucinaControlloMenu.jsx` (nuovo), `RicetteNav`, `App.jsx`, `modulesMenu.js`, `versions.jsx`, `VERSION`. Provato su copia di foodcost.db: migrazione 2×, integrity ok, 38 piatti (oggi 9 con un numero, 29 senza conto: mancano le porzioni per pezzo), scrittura/azzeramento porzioni e «non limita», errori 422; JSX controllati con esbuild. **Non provato:** il router dal vivo e il browser. **Dopo il push:** Ctrl+Shift+R → Gestione Cucina › ✅ Controllo menu → aprire un piatto e scrivere «1 pz = N porz.» sugli elementi; spuntare «non limita» su sale e olio. Spec: `spec_linea_cucina.md` §10.

**Pushato (entro 18b406f0) — TheFork: sul descrittivo vince TRGB** (prenotazioni 2.35, connettore 1.15, nessuna migrazione) `[core]` — Marco 13/11, guardando il 31/12 (6 prenotazioni tutte TheFork, 4 col menu San Silvestro inviato e in attesa): «salvo le modifiche importanti, le cose descrittive sul nostro programma devono avere la priorità». `thefork_service._priorita_trgb` prima di ogni salvataggio da TheFork (webhook e recupero periodico): passano giorno, ora, coperti, canale, conto, garanzia, menù/offerta e gli stati veri (CANCELED/NO_SHOW/REFUSED/ARRIVED…LEFT); restano quelli di TRGB, se c'è un valore, `nota_ristorante`, `occasione`, `tavolo`, `allergie_segnalate`, `seggioloni`, e lo stato OPTION/WAITLIST/venuti quando TheFork dice RECORDED/REQUESTED. `nota_cliente` resta di TheFork. Tolto il blocco 400 su OPTION/WAITLIST per le prenotazioni TheFork; `allinea_prenotazione` vale anche per loro; PUT in OPTION senza data → proposta di config; connettore `prenotazione_aggiorna` con `tenuto_fino_al`. Provato su copia (Cavenago 34456 → OPTION, sync simulata RECORDED: tenuti nota/occasione/stato; CANCELED e coperti da TheFork passano). **Dopo il push:** mettere «In opzione» Ritchie 34452, Siikanen 34454, Cavenago 34456, Menichetti 34453 (31/12) — l'ha già approvato Marco.

**Pushato (2d317212) — Stati delle prenotazioni: «⏳ In opzione» e «🕰️ Lista d'attesa»** (mig 232, sistema 5.98, prenotazioni 2.34, clienti 3.32, connettore 1.14) `[core]` — Marco 13/11 (Q #342): stati per le pre-prenotazioni. **OPTION «In opzione»** = tocca al cliente, tavolo tenuto fino a `tenuto_fino_al` (proposta oggi + `opzione_giorni_default`=7, mai oltre il giorno; con un preventivo collegato vale la sua scadenza), coperti A PARTE («+12 in opzione» in Planning, Home/TurnoCard, Lavagna, Settimana, connettore), alla scadenza NIENTE di automatico: avviso nel campanello una volta per data (thread orario `prenotazioni_attese_service`). **WAITLIST «Lista d'attesa»** = non occupa (fuori da disponibilità, motore, fasce, sito, mappa), sezione propria nel Planning, avviso «posto liberato» quando nello stesso turno una prenotazione smette di tenere il tavolo (cambio stato, PUT, DELETE, libera tavolo, annullamento dal sito; NON dalla sync TheFork). Entrambi solo TRGB (400 su prenotazioni TheFork). **Preventivo → prenotazione** (`evento_confermato_service.allinea_prenotazione`): inviato/collegato già inviato → In opzione; confermato → Confermata; rifiutato/scaduto → Cancellata se in opzione; storico del preventivo. **Stati in tabella** `prenotazioni_stati` + `prenotazioni_stati_transizioni` (servizio `prenotazioni_stati.py`, `GET /prenotazioni/stati/`), le liste «non occupano» copiate in router/servizi ora leggono da lì (restano a mano le liste «venuti» delle statistiche, §9 del modulo). Planning: pulsanti dai passaggi permessi (sparito «Seduto» su «Da confermare», che dava 400), proroga nella riga aperta, riga ambra tratteggiata; form: stato di partenza; mappa: tavolo in opzione tratteggiato; Archivio: filtro dalla tabella; Impostazioni: giorni e ruoli avvisi. Provato su copia di clienti.sqlite3 (migrazione 2×, crea/transizioni/400, contatori, avviso lista d'attesa, opzione scaduta una volta sola, proroga, flusso preventivo inviato→opzione→rifiutato→cancellata e →confermata, lavagna/dashboard/motore/fasce); JSX controllati con esbuild. **Non provato:** browser. **Dopo il push:** Ctrl+Shift+R → Planning: «+ Nuova» con «⏳ In opzione», badge e «+N in opzione» nell'intestazione del turno; riga aperta → pulsanti di stato e «Proroga al»; Impostazioni › Capienza & Turni › «In opzione e Lista d'attesa».

**Pushato (404101e3) — Menu template dei preventivi su iPratico** (mig 231, sistema 5.97, clienti 3.31, vini 4.17) `[core]` — Marco 13/11: i prezzi in cassa devono essere quelli dei preventivi. Decisioni (Q #343): un articolo per template con «Va su iPratico» acceso (default); doppio prezzo = DUE articoli separati (`M0012` e `M0012V` «… con vino»), non una variante; categoria «Degustazioni» (clienti_impostazioni.ipratico_categoria_menu, modificabile in Clienti › Impostazioni › Menu Template). Nuovo `app/services/ipratico_menu_service.py`, chiamato da `POST /vini/ipratico/export` dopo le bevande (header `X-Menu-Sync`, esposto in CORS); riconoscimento solo da SKU; template spento/cancellato → Hidden=Si; nuovi senza Id coi default di export. `GET/PUT /menu-templates/ipratico`, `ipratico` in `PUT /menu-templates/{id}`. Provato su copia di clienti.sqlite3: migrazione idempotente, i 5 menù gruppi → 10 articoli (Quadri 50/55, Picche 55/60, Fiori 60/65, Cuori 65/70, Jolly 60/65), aggiornamento/nascosto/aggiunta su foglio finto. **Non provato:** i due .jsx (niente build qui) e il browser. **Dopo il push:** Ctrl+Shift+R → Clienti › Impostazioni › Menu Template (interruttore e categoria) → Vini › iPratico Sync › Genera Export con l'export iPratico fresco: chip «Menu preventivi: Aggiunti 10» → importare il file intero in iPratico.

**Pushato (1e3e71d6) — Pagina «📥 Posta»** (clienti 3.29, nessuna migrazione) `[core]` — Marco 13/11: la PEC di prova a trgb@ era arrivata (giro ok) ma non si vedeva da nessuna parte, perché le mail non collegate a un preventivo le vedeva solo Q. Ora Clienti › 📥 Posta (solo admin, tab col numero da gestire): elenco con filtri (da gestire/gestite/tutte, con preventivo/non collegate, periodo, ricerca), mail aperta (solo testo), preventivo collegato, «Segna gestita»/Riapri, «Leggi adesso». Fix: lettere accentate storte («Ã¨», «ï¿½» nella PEC Aruba) riparate in lettura, anche per le mail già salvate (`ripara_codifica`, 24 test ok). File: `ClientiPosta.jsx` (nuovo), `ClientiNav.jsx`, `App.jsx`, `modulesMenu.js`, `versions.jsx`, `email_in_service.py`, `tests/test_email_in.py`, `docs/modulo_preventivi.md`. **Dopo il push:** Ctrl+Shift+R → Clienti › Posta: la PEC «Test» di Marco tra le «Non collegate», la risposta di Lovejoy con PRE-2026-017; nella PEC «è stato inviato» (o al peggio «�», se Aruba la manda già rotta).

**Pushato (1dc72c9b) — Posta in arrivo: TRGB legge la casella del gestionale** (mig 230, sistema 5.96, clienti 3.28, connettore 1.13) `[core]` — le risposte dei clienti ai preventivi (che premono «Rispondi» e finiscono in trgb@) nessuno le leggeva. Ora: job ogni 5 minuti, IMAP in **sola lettura** (EXAMINE + BODY.PEEK, UID/UIDVALIDITY, niente cancella/sposta/flag) con le **stesse credenziali dell'SMTP** (server IMAP ricavato: smtps.aruba.it → imaps.aruba.it:993); primo avvio = ultimi 60 giorni, senza campanello. Archivio `email.sqlite3` › `email_in` (Message-ID unico, testo ripulito dall'HTML, allegati solo elencati, oltre 15 MB solo l'intestazione). Abbinamento al preventivo (a) In-Reply-To/References vs `clienti_preventivi_invii.message_id`, (b) PRE-AAAA-NNN nell'oggetto, (c) mittente/cc vs cliente di un preventivo aperto → storico «Risposta del cliente via email, gg/mm hh:mm», campanello ai `preventivi_avviso_ruoli`, cc nuovi segnalati (cliente non toccato). API `GET /email/in` (giorni, dal, stato, preventivo_id, abbinamento, q, anche_nuove), `GET /email/in/{id}`, `POST /email/in/{id}/stato`, `GET/PUT /email/lettura/`, `POST /email/lettura/giro` (admin); `GET /preventivi/{id}/risposte`, `GET /preventivi/senza-risposta`, stats con `risposte_da_gestire`. MCP: `posta_trgb_elenco` / `posta_trgb_leggi` / `posta_trgb_segna_gestita` (solo col sì di Marco) + `preventivi_senza_risposta`; nessuno manda mail; il testo delle mail è marcato «dato di terzi». UI: scheda preventivo «📨 Invii di questo preventivo» + «📥 Risposte ricevute» (Segna gestita), lista Preventivi KPI «📥 Risposte da gestire» + badge, Impostazioni Sistema › Email › «📥 Posta in arrivo» (stato, Leggi adesso, spegni). Test: `python3 tests/test_email_in.py` (23 ok, anche sul Mac); abbinamento provato su una copia di clienti.sqlite3 vera (PRE-2026-017 Lovejoy per In-Reply-To col collega nuovo segnalato, PRE-2026-016 Rossetti per mittente, PRE-2026-011 per numero). **Non provato:** la casella vera (rete), il browser. File nuovi: `app/models/email_db.py`, `app/services/email_in_service.py`, `app/services/preventivi_email_risposte.py`, `app/migrations/230_email_in.py`, `frontend/src/pages/clienti/PreventivoRisposte.jsx`, `tests/test_email_in.py`. **Dopo il push:** (1) Impostazioni Sistema › Email › Posta in arrivo → «Leggi adesso»: primo import 60 giorni, deve dire «Letta: N nuove (primo import…)»; se dà errore di login, Aruba vuole IMAP attivo sulla casella; (2) PRE-2026-017 (Lovejoy) e gli altri inviati il 12-13/11: se hanno risposto, «Risposte ricevute» nella scheda e riga nello storico; (3) riagganciare il connettore TRGB in claude.ai/Q → «che mail sono arrivate su trgb@?»; (4) se va, il giro mail del mattino usa `posta_trgb_elenco(dal=…, anche_nuove=true)` e `preventivi_senza_risposta`. Note: le mail del primo import restano «nuova» (nessuno le ha segnate): il contatore partirà alto.

**Pushato (30072fe9), da verificare — Connettore 1.12: Q modifica le prenotazioni** (nessuna migrazione) `[core]` — strumento `prenotazione_aggiorna`: cambia una prenotazione che c'è già (ora, coperti, tavolo anche unito «1+2+0», nota staff che sostituisce o `aggiungi_nota` datata, richiesta del cliente, occasione, allergie, seggioloni, canale, data, stato) chiamando lo stesso `PUT /prenotazioni/{id}` del «✏️ Modifica» del Planning: niente logica parallela, turno ricalcolato, avviso del motore per tavoli se i coperti non entrano (avvisa, non blocca) e avviso TheFork. Non manda niente al cliente. Nato dalla prenotazione 34363 (Irina du Bois, 15/11) che si è dovuta correggere dal browser. Prove su una copia dei dati veri poi cancellata (13 casi, compresi tavolo unito, coperti che non entrano, TheFork, id inesistente). File: `app/connettore/server.py`, `docs/connettore_mcp.md`, `docs/modulo_prenotazioni.md`, `docs/changelog.md`. **Dopo il push:** riagganciare il connettore TRGB in claude.ai (e in Q); prova: «sposta alle 19:00 la prenotazione di sabato di … e portala a 35 coperti» → Q riepiloga, aspetta il sì, poi dice cosa è cambiato.


## INTESTAZIONE ARCHIVIATA — 2026-11-13 (voci già pushate, tolte dalla testa)

Al 13/11 l'albero era pulito (`git status` senza modifiche) e ogni voce «DA PUSHARE» rimasta nell'intestazione risultava già committata e già scritta in `changelog.md`: alcune erano lì da fine ottobre. Qui sotto stanno com'erano, nell'ordine in cui erano scritte, comprese le note «dopo il push» che non sono state spuntate una per una. Nell'intestazione sono rimasti solo l'ultimo push, i residui di VMF.3 e le tre liste aperte (DA FARE DOPO IL PUSH, Da verificare dopo gli ultimi push, Aperto).

**DA PUSHARE — Connettore 1.11: Q legge tutto + conferma i preventivi** (nessuna migrazione) `[core]` — decisione di Marco 12/11 «Q deve poter sapere tutto». Strumenti `preventivi_elenco`, `preventivo_leggi`, `preventivo_conferma`, `preventivo_testo_cliente` + lettore generale `trgb_mappa` / `trgb_leggi` (tutte le GET, permessi della pagina). File: `app/connettore/server.py`, `main.py` (passa `app=app`). **Dopo il push:** riagganciare il connettore TRGB in claude.ai (e in Q); prova: «che menù ha il preventivo di Ferraro?» → 5 menù; «quante bottiglie di X ho in cantina?» → Q passa da trgb_mappa/trgb_leggi.

**DA PUSHARE — Connettore 1.10: Q collega pratica e uscita** (nessuna migrazione) `[core]` — strumenti `pratica_collega` / `pratica_scollega` (solo col sì di Marco, Q #324) e `spesa_fissa_id` nelle voci dello `scadenziario`. Prove 13/13 (in locale installato `mcp==2.3.0` ed `email-validator` nel venv per provarlo). **Dopo il push:** da claude.ai il connettore TRGB va riaperto (gli strumenti nuovi compaiono dopo il riaggancio); prova: «collega la pratica 7 Metro alla sua uscita» → Q propone l'uscita e aspetta il sì.

**DA PUSHARE — Dipendenti 2.44: il paese dell'indirizzo non si cancella più** (nessuna migrazione) `[core]` — bug 1 del 16/10 (inventario tappa 0). La pagina Anagrafica non leggeva né mandava `indirizzo_paese` e il PUT lo scriveva NULL: ora c'è il campo «Paese» e il PUT tiene il valore salvato se il campo non arriva. Nessun dato perso (0 paesi anche nel backup del 30/10). **Dopo il push:** Dipendenti › Anagrafica › un dipendente → scrivi un Paese → Salva → riapri: c'è; salva di nuovo cambiando solo il telefono: c'è ancora.

**DA PUSHARE — Pratiche 1.3: il pagamento chiude la pratica** (nessuna migrazione numerata: `pratiche_pagamenti_visti` e `controllo_pagamenti_minuti` al primo giro) `[core]` — controllo ogni 10 minuti delle uscite e rate collegate (decisioni Q #321). Prove 24/24; giro di prova su copia dei dati veri: nessuna modifica (solo pratica 12, 8/10 rate). **Dopo il push:** (1) Pratiche › Sezioni e atti › «Pagamenti collegati» mostra 10; (2) `GET /pratiche/controllo-pagamenti` dopo ~1 minuto ha `ultimo` valorizzato e `guardate: 1`; (3) alla prossima uscita collegata pagata la pratica si chiude da sola.

**DA PUSHARE — «Vedi come» del superadmin** (sistema 5.94, nessuna migrazione numerata: `accessi.sqlite3` al primo uso) `[core]` — 👁 in alto (solo superadmin vero): scegli una persona o un ruolo vuoto; striscia «Stai vedendo come…» con «Torna a me»; salvataggi a nome «marco (come X)»; durata in Impostazioni › Utenti (default 60); registro sotto. Prove backend 29/29, browser non provato. **Dopo il push:** (1) 👁 → una persona di sala → Home e menu di sala, striscia in alto; (2) salva una chiusura di oggi e controlla l'autore «marco (come …)»; (3) Torna a me → riga nel registro; (4) entrando in Dipendenti il PIN chiesto è il tuo. Limiti noti: notifiche personali e to-do sono quelli dell'etichetta, non quelli della persona (non tocca il suo «letto»).

**DA PUSHARE — Chiusure turno: storico chiuso, sala e sommelier solo sugli ultimi giorni** (corrispettivi 4.14, nessuna migrazione numerata: tabella `shift_impostazioni` al boot) `[core]` — bug del 16/10 (Q, tappa 0 dell'integrazione Q↔TRGB). Elenco, statistiche e giorni vecchi solo ad admin, contabile e capo sala; sala e sommelier aprono e salvano solo gli ultimi N giorni (Impostazioni Vendite › 🔒 Chiusura turno, default 1); mance da `/mance/` senza incassi; pre-conti e spese restano superadmin. File: `app/routers/chiusure_turno.py`, `ChiusuraTurno.jsx`, `CorrispettiviImport.jsx`, `MancePage.jsx`, `FlussiCassaMance.jsx`, `versions.jsx`, `docs/modulo_vendite.md`. **Dopo il push:** da un utente sala: Fine turno di oggi si apre e si salva, la data di 3 giorni fa no (messaggio); Flussi di Cassa › Mance si vede; da admin: Impostazioni Vendite › 🔒 Chiusura turno mostra 1.

**DA PUSHARE — Calendario turni, uno per reparto** (dipendenti 2.43, nessuna migrazione) `[core]` — **dopo il push:** Marco da iPhone, I miei turni › 📅 Calendario: abbonarsi a «Turni Cucina» e «Turni Sala», togliere il vecchio «Turni · Osteria Tre Gobbi», verificare i due colori. File da committare: `app/services/turni_calendario_service.py`, `app/routers/turni_router.py`, `frontend/src/pages/dipendenti/CalendarioTelefono.jsx`, `versions.jsx` (riga dipendenti), `docs/modulo_dipendenti.md`.

**DA PUSHARE — Home 4.3: «I miei turni» in tutte le Home** (nessuna migrazione) `[core]` — dopo il push: da un utente collegato a un dipendente il riquadro c'è in Home, sala, sommelier e cucina; dall'account admin non collegato non compare.

**Pushato (02a7626d), da verificare — Home sommelier + «Vendi o apri»** (vini 4.10, home 4.2, nessuna migrazione) `[core]` — **dopo il push:** (1) Impostazioni › Home per ruolo › sommelier → «Ripristina» per avere i tasti nuovi; (2) da un utente sommelier: la Home è quella nuova; (3) **Vini › Vendite va riprovata** (vendita bottiglia, calici, da Matrice con celle, QR, «decidi prezzo calice»): la logica è stata spostata in un hook condiviso; (4) Vendi o apri dalla Home: una vendita compare in «Ultime» e in Vendite.

**Pushato (7d36893c + d10f25db) — Home 4.1: numeri di cassa solo ad admin e capo sala + pulizia** (clienti 3.26) `[core]` — da verificare: Incasso/Coperti spariti a sommelier/contabile; Preventivi ⏳/🔓 con conferma nella card; Impostazioni › Home per ruolo si salva.

**Pushato (941622d5) — Home 4.0: card unica «Il turno»** `[core]` — verificato in produzione il 05/11: card aperta sul turno in corso, selezioni/staff/task dalla Lavagna, Preventivi e To-do, `/dashboard/home?lieve=1` risponde 200. Da vedere: Home su iPad in orizzontale e utente sala. Lo stesso commit contiene anche Vini 4.9 Listini (mig 228) dell'altra sessione.

**Pushato (45edcf98, messaggio di commit sbagliato «Statistiche 1.5»: contiene anche Vini › Fatture mig 226, Pratiche 1.2 e questo) — Preventivi: scadenza della conferma + staff in CC** (mig 227, sistema 5.93, clienti 3.24, prenotazioni 2.30) `[core]` — verificato in produzione il 03/11 su un preventivo di prova poi eliminato: scadenza proposta +10 gg, proroga e storico, Libera tavolo, email con prenotazioni@ in CC e nessuna copia separata. Planning: PRE-2026-011 (Montagnosi, 18/12) mostra ⏳ «scade il 13/11». Da vedere: il primo avviso vero (PRE-2026-011, 11/11 e 13/11).

**DA PUSHARE — VMF.4 Vini › Listini** (mig 228, vini 4.9) `[core]` — dopo il push: Vini › Listini → caricare `06-Fornitori/075/2026-10-listino-075.pdf` (fornitore 0,75) e `Marenzi/2026-11-listino.pdf` (Marenzi), guardare le spuntate e confermare; i prezzi compaiono nella scheda vino › Prezzi › Fornitori come «listino».

**DA PUSHARE — Pratiche 1.2: sezioni, debiti, «in attesa di mezzi»** (sistema 5.91, connettore 1.9, nessuna migrazione numerata: schema `pratiche.sqlite3` al boot con backup) `[core]` — il backend è GIÀ in produzione dentro d7530b53 (push di un'altra sessione, `git add -A`), verificato via MCP: colonne nuove, dati intatti. Restano da pushare: `PraticaScheda.jsx` v1.1 (campi del debito, Rivista, rate), fix residuo iniziale, doc, versioni. **Dopo il push:** (1) Ctrl+Shift+R → /pratiche: chip delle sezioni, «Sezioni» apre il modale; (2) Claude applica le sezioni alle 15 pratiche con `pratica_correggi` (proposta approvata da Marco) e collega la 12 alla spesa fissa 32 (Fondo Est 572) → nella scheda le rate 8 e 9 «in distinta 06/10, non in banca»; (3) crea con il sì di Marco la pratica AE CO275462467 (€ 5.008,07, in attesa di mezzi); (4) riconnettere il connettore TRGB in claude.ai per vedere gli strumenti nuovi. Doc `modulo_pratiche.md` §8.


**DA PUSHARE — Varianti delle righe di cassa** (corrispettivi 4.13, colonne nuove al boot) `[core]`
- Dopo il push: Impostazioni Vendite › iPratico Cloud → «Scarica» dal 2026-10-01 a ieri; poi «Controlla i conti di un giorno» su un pranzo: accanto a «Piatto Pranzo» deve comparire il piatto in verde. Se non compare, la variante sta in un campo con un altro nome: guardare `/cassa/ipratico/grezzo/` e adeguare `_varianti`. Se va, riscaricare lo storico dal 2024-09-01.

**DA PUSHARE — Servizio: arrivi prenotati accanto alla cassa** (statistiche 1.6, nessuna migrazione) `[core]`
- Dopo il push: Statistiche › Servizio → grafici Arrivi con due colori (Prenotati / In cassa) e la frase sui minuti fra ora prenotata e conto.

**Pushato (d7530b53), da verificare — Statistiche › Servizio** (statistiche 1.5, nessuna migrazione) `[core]` — IP.1 parte 2
- Dopo il push, da admin: Statistiche › 🕐 Servizio → 3 mesi e 12 mesi: numeri con le frecce, tabella giorni/turni colorata, arrivi per mezz'ora, sale, tavoli, mese per mese.

**DA PUSHARE — WhatsApp del locale in sola lettura per il giro** (mig 224, sistema 5.89, clienti 3.23, connettore 1.8) `[core]` — webhook Meta `/clienti/whatsapp/webhook`, archivio `clienti_wa_*` (90 giorni), pagina Clienti › Impostazioni › WhatsApp, strumenti MCP `whatsapp_conversazioni`, `whatsapp_cerca`, `preventivi_inviati`. Nessun invio ai clienti. **Dopo il push:** seguire `docs/guida_whatsapp_meta.md` (app Meta → `.env` con `WA_*` + restart → webhook nel pannello Meta → «Collega WhatsApp»). La prova vera è se Meta offre «collega account WhatsApp Business esistente» senza essere partner. Senza `.env` il webhook risponde 503 (spento).

**DA PUSHARE — Note di credito collegate alla fattura** (roadmap A.1 fase 3, mig 223, sistema 5.88, Gestione Acquisti 3.4) `[core]` — nuovo `services/note_credito_service.py` (collega/scollega/elenco), tabella `fe_nc_collegamenti`; `fe_import.py` (GET/POST `/contabilita/fe/fatture/{id}/note-credito`, DELETE `/contabilita/fe/note-credito/collegamenti/{id}`); `banca_router.py` (staccando un bonifico la quota NC resta pagata); `fatture_stato_service.recompute_all_states` non riporta a PAGATO_MANUALE una fattura chiusa da NC; `NoteCreditoPanel.jsx` nel Riepilogo di `FattureDettaglio.jsx`. La NC si somma al pagato dell'uscita come un secondo bonifico; NC che copre tutta la fattura senza bonifico → PAGATO (niente da pagare). Collegamento automatico da `DatiFattureCollegate` NON fatto (il dato non viene salvato). Testato su copia del DB (Orobica 206649 + NC 101745/NCV in tutti e due gli ordini, stacca banca, stacca NC, doppio collegamento, altro fornitore). **Dopo il push:** Claude collega la NC 101745/NCV (4,81) alla fattura Orobica 206649/FTM → PAGATO; aprire una fattura Orobica e vedere il pannello. Da guardare: Orobica ha anche la NC 100114/NCM (31/01, 67,76 €) mai collegata.

**Riconciliazione banca 2026-11-02 (dati, via API):** 54 movimenti collegati o registrati fino al 2/11; Eka gennaio chiuso con la tranche (mig 211); RiBa Risto Team 854 su 911/V (1/3, resta parziale); Orobica RiBa 7.621,12 su 206649 (parziale per la NC, sopra); parcheggiati Insieme Associazione 250 e Bagai 439,07 (attendono fattura); 140 € da Tre Gobbi BS = POS Sella di riserva → incasso POS.

**DA PUSHARE — FIX ruoli moduli sul VPS** (mig 222, sistema 5.87) `[core]` — il push 035a4403 (capo_sala + sommelier su tutto Vini) aveva toccato `app/data/modules.json`, che NON è letto: seed e runtime veri sono in `locali/<id>/data/`. Sintomo: Paolo cliccando Anagrafiche tornava alla Home. La mig 222 patcha seed (se c'è) e runtime sul VPS. Dopo il push: Paolo ricarica (Ctrl+Shift+R) → Vini › Anagrafiche si apre. ⚠️ `app/data/modules.json` è un file morto tracciato in git: i ruoli si cambiano da Impostazioni › Moduli o con una migrazione sul runtime.

**DA PUSHARE — Ruolo «Capo Sala»** (mig 221, sistema 5.86) `[core]` — Marco 2026-10-30: «il livello attuale di Sommelier in realtà è il Capo Sala». Nuovo ruolo `capo_sala` con ESATTAMENTE i permessi di oggi del sommelier: aggiunto accanto a `sommelier` in tutti i `richiede_ruoli`/`verifica_ruoli`, `VALID_ROLES`, `is_vini_manager`, `modules.json` (27 liste) + `DEFAULT_MODULES`, check FE (`=== "sommelier"`, liste roles), etichette/colori (🎩, indigo), destinatari comunicazioni/notifiche, Home (defaults + mig 221 copia le azioni del sommelier). Il sommelier resta com'è: Marco lo ridefinisce dopo. Dopo il push: Gestione Utenti → Paolo Sola e Iryna a «Capo Sala»; login con uno dei due → stessi moduli di prima. NB: il seed modules.json cambia → le modifiche ai ruoli fatte da Impostazioni › Moduli vengono riscritte dal seed. Notifiche/alert già destinati a «sommelier» non arrivano a capo_sala.

**DA PUSHARE (stesso giro) — Sommelier: tutto il modulo Vini** (vini 4.2) `[core]` — `modules.json` + `DEFAULT_MODULES`: sommelier su vini/anagrafiche, ipratico, settings; `ipratico_products_router` aperto a sommelier; ViniImpostazioni nasconde ai non-admin Import/Export, Markup, Locazioni, Manutenzione (endpoint admin-only); ViniNav: Anagrafiche/Impostazioni solo admin+sommelier (non capo_sala). Dopo il push: login sommelier → Vini › Anagrafiche e Impostazioni visibili.

**DA PUSHARE — Prenotazioni 2.30–2.31: tavolate per lungo, tavoli trascinabili per il turno (mig 219, sistema 5.84).** Dopo il push: Mappa › cena › ✋ Sposta › trascina un tavolo → ricarica: resta lì; ↺ Sala com'era. Assegnazione Manenti di stasera tolta su richiesta di Marco (la rifà lui); doppione Manenti 34108/34126 ancora da unire. Poi misure vere della sala. In claude/_to_delete/ la bozza scartata degli assetti: da cancellare.

**PUSHATO (4aa7f48e) — Prenotazioni 2.27: motore per tavoli nel Planning/form/sito + online automatico + metà tavoli (mig 216, sistema 5.81)** `[core]`. Dopo il push: Impostazioni › Capienza › «🤖 Online automatico» resta «In prova»; Editor Tavoli › 4 › nomi delle metà «4, 4C»; Planning di stasera: il doppione Manenti in rosso «non entra»; Fasce di sabato: righe «il motore chiuderebbe». Quando i numeri convincono → «Attivo» (controllare il primo cambio nel registro delle fasce e su TheFork Manager).

**Pushato (d28dfef9, messaggio di commit sbagliato: è quello della chiusura turno), da verificare — Statistiche dai conti + Cucina › Piatti che vanno** (ricette 3.37, statistiche 1.4, nessuna migrazione) `[core]` — IP.1 parte 1
- Dopo il push: Cucina › «📈 Piatti che vanno» (da admin e da uno chef): 7 giorni, poi Cena; tocco su un piatto = barre giorno per giorno. Da un utente sala la voce non c'è.
- Dal 1/11: Statistiche › Import deve mostrare novembre come «conti iPratico Cloud · fino al …» senza caricare il .xls; ottobre va ancora importato a mano (o si sposta `statistiche_conti_config.dal_mese` a 2026-10).

**DA PUSHARE — Gift card: «📷 Scansiona» al banco** (clienti 3.20) `[core]`. Dopo il push: dall'app (anche icona Home) Gift Card › Scansiona → QR di una card vera → card nel riquadro con Scarica; lo stesso QR dalla fotocamera di un telefono → solo vista cliente. Da fare: preset «Etichetta gift card» (Brother, 29x90mm).

**DA PUSHARE — Voci «qb» nella modifica ricetta** (ricette 3.36, nessuna migrazione) `[core]` — `VoceQuantita.jsx` (nuovo: tendina con «qb», quantità disattivata, `rigaDaVoce`/`vociDaSalvare`), `RicetteModifica.jsx`, `RicetteNuova.jsx`, `app/services/ricette_qb.py` (nuovo: `is_qb` unico), `foodcost_recipes_router.py` (`_calc_item_cost`/`_enrich_items_with_costs`: qb fuori dal costo), `foodcost_history_service.py`, `versions.jsx`, docs. **Dopo il push:** aprire e salvare senza modifiche R229, R230, R231 (Ctrl+Shift+R prima); poi Claude sostituisce in R231 «Burro unigrana» con «Burro nostrano latini novita'» (45 g), dopo l'ok di Marco.

**Pushato (f4d774ba) — Food cost pranzo (mig 212, sistema 5.77) + connettore MCP ricette.** Da verificare: Impostazioni → Menu Pranzo «Valore vendita piatto» = 10; un piatto del pranzo in archivio mostra «10,00 € PRANZO»; connettore TRGB riconnesso da claude.ai (strumenti ricette). Da fare: Claude toglie i 10 € a mano da R225 e R227 (con l'ok di Marco); una volta «Ricalcola allergeni» di tutte le ricette (es. Caponata bianca R49 ha la cache vuota, il sedano compare solo al primo salvataggio). **Aperto:** piatti con composizione vuota → food cost 0% (pesa sul FC medio della dashboard): da decidere se una ricetta vuota dia FC n/d.

**Pushato (ecddc43c), da verificare — Menu pranzo pubblico per il sito** (pranzo 1.9, nessuna migrazione) `[core]` — `pranzo_router.py` (`GET /pranzo/public/settimana/`, `_menu_pubblico_settimana`), `versions.jsx`, `modulo_pranzo.md` (C-P-014), `changelog.md`. Dopo il push: aprire `https://trgb.tregobbi.it/pranzo/public/settimana/` → JSON con i piatti della settimana (se il menu è salvato). Poi la sezione Pranzo la fa l'agente del sito in `sites/tregobbi.it` (prompt preparato in chat). Il QR non punta più a `/privata/pranzo.pdf`.

**Pushato (e101541a) — Riconciliazione: uscite dirette in più bonifici** (mig 211, sistema 5.76, flussiCassa 1.23) `[core]` — `banca_router.py` (`create_link` ramo uscita, `get_cross_ref` link `t<id>`, `_totale_gia_allocato`, `delete_link` + `_ricalcola_tranche`, `chiudi`, suggerimenti e ricerca con lo scoperto delle PARZIALI, merge duplicati), `controllo_gestione_router.py` (scollega / contanti / carta cancellano le tranche), mig 211, `versions.jsx`, `modulo_banca.md` §6.5, changelog. Testato su copia del DB (link, doppio link 409, stacca tranche → torna PARZIALE, stacca primo con tranche 409, uscita libera invariata). **Dopo il push:** Claude collega il bonifico Eka del 22/10 (mov 2334, 1.669,73) allo stipendio di gennaio (uscita 1664) → deve diventare PAGATO e il mov 2334 «Collegato».

**Riconciliazione banca 2026-10-23 (dati, via API):** ~80 movimenti collegati o registrati fino al 23/10 (fatture e uscite con importo identico e beneficiario nel testo; distinte stipendi settembre del 15/10; distinta pagamenti del 22/10; commissioni, bolli, incassi POS). Lasciati a Marco: MAV Fondo Est del 7/10 (agosto o settembre?), Lis Neris 136 contro rata 200, Cartimpronta 1.540,90, SDD TheFork 839,47, Aruba 27,90, PayPal 91,93, Amazon con centesimi di scarto. Nota: l'import del 23/10 mattina aveva solo le entrate; Marco ha reimportato le uscite dal 16/10.

> **Verifica git 2026-10-23 (sessione Visite del sito):** `HEAD = origin/main = 4e6431c8`. Tutte le voci «DA PUSHARE» di questa intestazione scritte prima del 23/10 sono già committate e pushate (Q nel browser 1845bade, Sommelier tolta, Preventivi PDF, tastierino PIN b382a519, Cambia PIN f84ec002, Lista clienti d30b6753, Registro attività 31c4ee2e, dotazione con «+» b694d1a0, barrare il piatto ab22c8ae, fornitore preferito 4e6431c8): vanno tolte dall'intestazione. Fuori da git oggi ci sono solo: Visite del sito (sotto) e «Prezzi a pezzo dalle fatture» (`foodcost_recipes_router.py`, altra sessione).

**Pushato (b036e11a), verificato 2026-10-23 — Visite del sito** (mig 210, sistema 5.75, statistiche 1.3, modulo nuovo `sito`) `[core]` — `sito_pubblico_router.py`, `sito_visite_service.py`, `models/sito_db.py`, mig 210, `core/moduli/sito/module.json`, `statistiche_router.py` (endpoint 13 `/statistiche/sito`), `StatisticheSito.jsx` + linguetta, `connettore/server.py` (`visite_sito_riepilogo`), `locale.json` › `sito`. Verifica fatta: /system/info 5.75; curl vista + clic → 204 e righe registrate (oggi 1 vista e 1 clic Prenota di prova su `/prova-trgb/`, restano nei totali del 23/10); Googlebot → 204 senza riga; `visite_sito_riepilogo` da Q ok. Resta: Statistiche › Sito nel browser e lo snippet `docs/snippet/sito_visite.js` alla sessione Underline Studio.

**DA PUSHARE — Q nel browser** (login 2.3, nessuna migrazione) `[core]` — link usa-e-getta dal connettore (`accesso_browser`) → `/accesso-q` → sessione «Q» superadmin senza PIN. Dopo il push: provare da Cowork (chiedere il link, aprirlo nel browser, entrare in Dipendenti).

**DA PUSHARE — Vini: tolta la pagina «Sommelier»** (vini 4.1, nessuna migrazione) `[core]` — `ViniNav.jsx`, `modulesMenu.js`, `CartaVini.jsx`, `App.jsx` (redirect `/vini/carta-staff` → Carta), `versions.jsx`. Dopo il push: la tab Sommelier non c'è più, il vecchio link apre la Carta.

**Dati 2026-10-23 — fornitori collegati agli ingredienti** (via API, matching fatture): 36 ingredienti, 108 collegamenti, ~1.130 prezzi storici dall'auto-match; fattori controllati (riso San Massimo cartone 15 kg, zafferano 50×0,12 g = 6 g, Cazzaniga €/kg) e prezzi confrontati col mercato. Poi matching fatture in autonomia (Marco 2026-10-23): 61 fornitori non-cucina esclusi (vini/bevande, servizi, attrezzature), ~240 descrizioni ignorate (spese, trasporto, consumo, bevande da sala), 1.091 ingredienti creati dallo smart-suggest con unità/fattore calcolati e 35 fattori corretti dopo controllo prezzi; righe pending 7.735 → 1.914. Coniglio: resa (ricetta base 222, STIMA 60%). Battuta: monoporzioni Cazzaniga → ingrediente 116 a 2,15 €/porzione. Pulizia: 105 doppioni uniti (patate, grana grattato, pecorino, porcini, vongole, gamberi rossi, oli…), ~880 nomi ripuliti (abbreviazioni sciolte, maiuscole), 20 articoli non-cibo disattivati; fusilli Mancini → Fusilloni (117), ossobuchi Cazzaniga/Orobica → Vitello ossobuco (5); coniglio alla bergamasca su coniglio intero (a pezzi con l'osso). Aperti: insalatine (Marco verifica), salame e casoncelli di produzione propria (da fare ricette base), nocciole Schiaccianoci senza fattura elettronica, righe pending: 1.914 → 190 dopo esclusione di Esselunga/Metro/DAC/Woerndle/Valori Agricoli/Orobica Food (non in uso, Marco), formaggi Latini/Real Group/Ol Formager collegati anche alla Selezione formaggi, cartoni Orobica dedotti dal prezzo, unità a pezzo nel codice (pushato) + auto. Aperti: Chardonnay bag&box Orobica (cucina o sala?), insalatine Milesi. — **Ultimo giro (Longino, Magri, Rier, Monte Verde, Valtorta, Zanini, pasticceria Gioia/MGM/Arte Bianca)**: 30 ingredienti nuovi (cinghiale valli bergamasche pezzi/polpa, pollo di montagna, cappone di Morozzo, suino in mezzena Zanini 2,5 €/kg, Salame Rier (poi unito a «Salame del Roberto»: è la scorta quando manca il suo, ne dà il costo), pancette Rier, burro panotto/formagella/stracchino Valtorta, glucosio/destrosio/maltodestrine, mycryo, mirin…) + 15 collegamenti su ingredienti esistenti (ossobuco, petto faraona, Comté, anatra, fiorentina, trippe, lingua); righe di servizio ignorate; esclusi Leone Iiriti e A.L.I. (vino) e Draco (tappi). Pendenti 19 (da Marco): insalatine Milesi, mele cotogne, orci Muraglia (rivendita?), Chiari «Selezione formaggi», Orsini erbe a forfait, Agrì Valtorta (peso pezzo), zafferano Armu 1 g (unità vuota, fattore 1 non salva il prezzo).

**Pushato (549bf97f), ACCESO 2026-10-29 sera — Linea cucina tutta dal menu** (mig 220, sistema 5.85, cucinaScorte 1.13) `[core]` — accese le generate 15-22 (antipasti NEW, primi, secondi, contorni · pranzo/sera); spente TUTTE le vecchie a mano 7-14 (antipasti compresi, Marco: «chiudi le vecchie»); istanze di stasera non toccate delle vecchie chiuse SALTATE. Voce SCORTA_DISPENSA (riso/fusilloni/pasta mista/pipe), filetto non più spezzato. Ubicazioni nuove: Banco frigo 1 (id 9), Banco frigo 2 (id 10), Dispensa (id 11, 1 ripiano). Da guardare domani: primo servizio con le nuove, prima conta dispensa (scelta ripiano), esiti rossi → task/spesa.

**Pushato (42ef23ea) — Linea cucina L3: dagli esiti al lavoro** (mig 209, sistema 5.74, cucinaScorte 1.12); **DA PUSHARE: fornitore preferito** (sotto) `[core]` — nuovo `services/linea_esiti.py`; hook in `tasks_router.check_item`, `cucina_scorte_router` (conferma scorta, movimenti), `dashboard_router`; `lista_spesa_router.py` (`SELECT *`, `POST /items/{id}/conferma`, niente spunta prima della conferma); `CucinaMobile.jsx` (Spesa: proposta/conferma/scarta; Oggi: motivo e 📖 sui task di linea); fornitore preferito: `foodcost_matching_router.py` (`POST /preferito`), ☆ in `RicetteIngredientiPrezzi.jsx`. Dopo il push: provare un rosso su una preparazione → task ALTA e campanello; una scorta sotto il minimo su un componente → Spesa «da confermare». Avviso: 29 componenti senza fornitore → finiscono in «Senza fornitore».

**Pushato, in prova — Linea cucina L2: checklist di linea dal menu** (mig 207, sistema 5.72) `[core]` — accese solo «Linea antipasti NEW · Pranzo/Sera» (template 15-16, nome deciso da Marco), insieme alle vecchie a mano (7-8). Primi, secondi, contorni «dal menu» (17-22) spente. Rinominate «(dal menu)»: al passaggio definitivo spegnere le vecchie a mano una per una (`attiva()` le abbina per nome). Mancano nella composizione degli antipasti: uova (battuta), giardiniera (salame), salumi del tagliere. **Pushato (f419d107) — semaforo come lo usa la cucina + numero in linea** (mig 208, sistema 5.73, tasks 1.9, cucinaScorte 1.11). **DA PUSHARE — dotazione con «+» spezzata in più voci** (tasks 1.10): `linea_checklist.py`, `tasks_router.py` (gemelle LINEA anche per titolo), `cucina_scorte_db.numero_dotazione`, `LineaTab.jsx`. Prima:: giallo = voce aperta «da riprendere», rosso = FAIL «manca merce»; verde = dotazione piena, giallo/rosso chiedono quante ce ne sono — `tasks_router.py`, `linea_checklist.py`, `cucina_scorte_db.py`, `cucina_scorte_router.py`, mig 208, `CucinaMobile.jsx` (`QuanteSheet`), `InstanceDetail.jsx`, `LineaTab.jsx` («dotazione n°»). Dotazione con «+» spezzata in una voce per pezzo; secondo livello pushato. **DA PUSHARE — barrare il piatto = tutto verde** (`spuntaGruppo` in `CucinaMobile.jsx`, `handleGruppo` in `InstanceDetail.jsx`): linea VERDE, scorte confermate col numero proposto se affidabile. Dopo il push: dotazione n° sulle voci rimaste senza numero (es. taragna 6). Dolci e pranzo rinviati da Marco.

**DA PUSHARE — Preventivi: PDF nello stile del menù gruppi** (clienti 3.10, nessuna migrazione) `[mixed]`
- Dopo il push: PRE-2026-006 (Locatelli) › Scarica PDF → A5 con copertina, 5 pagine menù, Dolci (i 6 della carta Autunno 2026), Menù bambini, Note, retro (niente riepilogo né totale; anche il messaggio WA senza totale). Controllare i font (Bodoni/Courier, non Times). Ricontrollare anche il PDF del pranzo: ora trova Courier Prime vero.

**Pushato (db6e0a4d), da verificare — Preventivi «📨 Invia al cliente»** (mig 200, sistema 5.65): da iPhone «Condividi PDF + testo» → arrivano PDF e testo? Prova email verso la propria casella.

**DA PUSHARE — Login: tastierino con la lunghezza vera del PIN + fix verifica PIN attuale** (auth, nessuna migrazione) `[core]`
- Dopo il push: il dipendente col PIN a 6 cifre digita le 6 cifre e preme il tasto verde (la prima volta niente invio automatico); dal login dopo vede 6 pallini. Provare Cambio PIN da non-admin con PIN attuale sbagliato → deve dare errore.

**DA PUSHARE — Header: «🔑 Cambia PIN» nel menu** (nessuna migrazione) `[core]` — `Header.jsx`. Su telefono la 🔑 dell'intestazione è nascosta (sm:): ora c'è la voce nel menu ☰ sopra «Esci». Dopo il push: da iPhone aprire il menu → «Cambia PIN».

**Pushato (208a49ed), da verificare — I miei turni: «📅 Calendario» sul telefono** (mig 203, dipendenti 2.41, sistema 5.68) `[core]` — `turni_router.py`, nuovo `services/turni_calendario_service.py`, `utils/locale_data.py` (`locale_info`/`locale_timezone`), `CalendarioTelefono.jsx`, `MieiTurni.jsx`.
- Dopo il push: da iPhone «I miei turni» › 📅 Calendario › iPhone → «Abbonati», controllare orari e che un cambio turno arrivi; da Android lo stesso con Google; «Scarica file .ics». Verificare che `https://trgb.tregobbi.it/turni/calendario/xxx.ics` dia 404.

**DA PUSHARE — Dipendenti: «Le mie buste paga» nella nav** (dipendenti 2.39, nessuna migrazione) `[core]`
- Dopo il push: entrare con un dipendente → Dipendenti → PIN → tab «📄 Le mie buste paga» e «🗓️ I miei turni» accanto a «Turni».

**DA PUSHARE — Lista clienti rifatta + scontrino per tipo + archivio in Prenotazioni** (clienti 3.8, prenotazioni 2.16, nessuna migrazione) `[core]` — redesign passi 2 e 4 (`redesign_clienti_prenotazioni.md`)
- Dopo il push, da iPad/Mac: Clienti si apre sulla lista; pillole Gold/Silver/Bronze e Abituale/In calo…; tocco su Cliente/Visite/Ultima ordina; tocco su un cliente = scheda a destra; «Esporta e contatta». Da iPhone il tocco apre la scheda.
- Scheda Hotel Petronilla › Visite: scontrino Mangiato/Bevuto per tipo con i prezzi; «Prende di solito» per tipo.
- Prenotazioni › Archivio (nuova linguetta): filtri e ricerca; in Clienti la linguetta Prenotazioni non c'è più, `/clienti/prenotazioni` rimanda.

**Pushato (419c6b43), da verificare — Conti iPratico Cloud + abbinamento alla Chiusura turno** (corrispettivi 4.10, sistema 5.64) `[core]`
- Verificato il 18/10: «Prova l'accesso» ok; 17/10 = 23 conti, 4.297 € (= Z iPratico); 18/10 pranzo 10/10 e cena 4/4 abbinati da soli. Storico 2024-09-01 → 2026-10-16 lanciato alle 21:59 (≈20 min).
- Da verificare: riga «notte» negli ultimi scarichi lunedì mattina; card «🧾 Conti del servizio» alla prima Chiusura turno.
- I conti chiusi in «modalità test» di iPratico NON vengono scaricati (`training=0`) e non si scaricheranno: decisione 2026-10-18.

**DA PUSHARE — Task Manager: Registro attività** (tasks 1.6, nessuna migrazione) `[core]` — l'endpoint `GET /tasks/registro/` e la prima versione della pagina sono già entrati in 58666449 (push del PIN Dipendenti); restano route, menu, Nav, pagina rifinita e docs.
- Dopo il push: Task Manager › 👥 Registro (su iPhone dal menu «⋯») → «Oggi» e «7 giorni»: schede per persona, blocchi per checklist che si aprono, «Apri la checklist ›». Da un utente sala/commis la voce non c'è e `/tasks/registro` è bloccata.

**Pushato (58666449), da verificare — Dipendenti protetta dal PIN** (mig 199, sistema 5.63, dipendenti 2.38) `[core]`
- Dopo il push: dall'iPad aprire Dipendenti → chiede il PIN; navigare fra Turni/Buste paga senza richiesta; tornare alla Home e rientrare → lo richiede; PIN sbagliato → «PIN errato» senza logout. Provare anche il login (tastierino ora condiviso, `PinPad.jsx`). Impostazioni › 🔒 Blocco PIN: default 5 minuti.

**Pushato (33feff13), da verificare — Le mie buste paga** (mig 198, sistema 5.62, dipendenti 2.37) `[core]`
- Dopo il push: entrare con l'utente di un dipendente collegato → «I miei turni» › «📄 Le mie buste paga» → Scarica. Poi da admin, Dipendenti › Buste Paga: quel cedolino ha «✓ letta» con data e ora nel tooltip. Verificare che un utente NON collegato veda «Utente non collegato».

**Pushato, da verificare — Spalmatura anche sulle spese fisse non mensili** (controlloGestione 2.29, nessuna migrazione; la spalmatura per fatture è live da 2bfc275a, regole VINO 3 / ALCOLICI 6 / SPESE CONDOMINIALI 12 dal 2026-01 verificate in produzione)
- Dopo il push: Conto Economico aprile e settembre 2026 → SPESE CONDOMINIALI in «(quota k/12)». Da fare a mano: «Spese condominiali rata 2» (395 €) non ha sottocategoria → assegnare SPESE CONDOMINIALI in Spese Fisse.

**Pushato, da verificare — Connettore MCP 1.3: scadenze dipendenti, scadenziario, prenotazioni** (nessuna migrazione). Dopo il push, da claude.ai o da Q: «che scadenze dei dipendenti ho nei prossimi 90 giorni?», «cosa devo pagare questo mese?», «chi c'è a cena sabato?».

**Pushato, da verificare — Spalmatura di default per categoria** (mig 191, sistema 5.55, fatture 3.3, controlloGestione 2.28)
- Dopo il push: Acquisti › Impostazioni › Categorie › BEVANDE › VINO › chip 📆 → 3 mesi, dal 2026-01 (decisione Marco). Poi Conto Economico: le fatture col vino mostrano «(quota k/3)»; nel dettaglio di una fattura Sogegross il gruppo VINO ha il badge «📆 3 mesi».

**TheFork webhook** (live: b29003e4 + 4fa71e02; URL già mandato a Régis il 16/10)
- Fix orario pushato (e1791c48): rilanciare Recupera 09/10→16/10 «pasto», poi oggi→31/12 «pasto».
- Pushato 26257fbc: doppioni, bollino, timeline, collegamento clienti (mig 192, 5.56). Da verificare nel Planning.
- Pushato 94285ba3: recupero automatico (ogni ora). Pushato 7b47ec2e: default 15 minuti, scheda inline, ricerca per parole.
- Pushato dea8dbd6: piantina come TheFork (mig 193, sistema 5.57, prenotazioni 2.7). Dopo il push: Editor Tavoli → «Importa piantina» → `locali/tregobbi/seeds/piantina_tavoli.json` (conferma: disattiva i 3 tavoli di prova) → controllare Mappa Tavoli del 17/10 (tavoli occupati come in TheFork). Dopo il push: dopo 5 minuti, Impostazioni → TheFork → «Recupero automatico: ultimo … controllate».
- DA PUSHARE: affidabilità cliente (badge no-show) + riconferma WhatsApp dal Planning (prenotazioni 2.8).
- Da fare SUBITO: `THEFORK_WEBHOOK_TOKEN` nel `.env` del VPS + riavvio (oggi risponde 503 = spento). Verifica: `POST /prenotazioni/thefork/webhook?token=sbagliato` → 401.
- All'arrivo delle credenziali: `THEFORK_CLIENT_ID`/`THEFORK_CLIENT_SECRET` (+ `THEFORK_RESTAURANT_UUID`) → riavvio → Impostazioni Prenotazioni › 🍴 TheFork: «Prova connessione», «Rielabora in sospeso», «Recupera un periodo».

**F24 paghe nello Scadenzario** — pushato (4fa71e02, sistema 5.54, mig 190). Caricati mag–set 2026: 6 rate (set € 6.638,12 al 16/10), PDF ok, categoria TASSE E IMPOSTE messa. Rata 209,77 collegata al movimento I24 1868 (PAGATO); stime nov 2026–gen 2027 a 6.638,12 presenti. Resta: F24 gen–apr (OneDrive «solo online»). Copie dei PDF in `claude/f24_da_caricare/` (si possono cancellare).


## SESSIONE 2026-11-09 — Capo Sala chiude le fasce orarie `[core]`

`RUOLI_FASCE` in `prenotazioni_router.py` ora `admin, sala, capo_sala`: il Capo Sala apre/chiude le fasce, cambia i limiti e la vendita online (`PUT /prenotazioni/fasce/{data}/{turno}`) e vede «cosa vede il cliente su TheFork». FE senza controlli di ruolo sulle fasce: niente da cambiare. Prenotazioni 2.33, C-P-035 aggiornata. Da pushare.

## SESSIONE 2026-11-08 (8) — 42 articoli collegati in produzione `[locale:tregobbi]`

`scripts/collega_scorte_2026_11_08.py`: i «sicuri» dell'abbinamento guidato rivisti da Claude (tolti 10 dubbi) e da Marco (tolta «pasta gialla»). **Applicato l'08/11 alle 22:26: 42 collegati, 0 saltati**, backup `foodcost.db.pre_collega_20261108_222611`. Restano ~110 scollegati da fare in Scorte › 🔗 Collega.

## SESSIONE 2026-11-08 (7) — Scorte cucina 1.18: abbinamento guidato `[core]`

Chiude P3. `ricette_lookup`: `punteggio_nome()` (parole ritrovate 55% + somiglianza 30% + prima parola 15%), `proponi_collegamenti()` (ricette base +5), `cerca_ricette_ingredienti` ora per parole con ripiego sulla prima. Router: `GET /cucina/scorte/collega/proposte` (fasce SICURO/DUBBIO/NESSUNA da `collega_soglia_sicuri` 85 / `collega_soglia_min` 55 in `cucina_scorte_config`, seed da `CONFIG_DEFAULT` al boot), `POST /collega/conferma` (in blocco; vuoto = NON_FOOD) — entrambi admin/chef. FE `CucinaMobile.jsx` 1.13: vista `/cucina/mobile/scorte/abbina` («Collega i prodotti»), bottone «🔗 Collega N» in Scorte, `CollegaSheet` condiviso con la scheda. Sul DB del 08/11: 152 scollegati → 53 sicuri, 62 dubbi, 37 senza proposta (prova in `claude/abbina_scorte.py`).

## SESSIONE 2026-11-08 (6) — Scorte cucina 1.17: «È: …», Collega, Elimina, Non serve `[core]`

Domande di Marco: «come cancello una cosa da riordinare?» e «la ricetta o l'ingrediente collegato dove lo trovo?». Anticipata una parte di P3:
- `ricette_lookup.nomi_ingredienti()` + `cerca_ricette_ingredienti(q)` (platform, sola lettura); `GET /cucina/scorte/collega/cerca?q=`; `get_articolo` porta `ricetta_nome` / `ingrediente_nome`.
- Scheda (`CucinaMobile.jsx` 1.11): riga «È: …» con link (`/ricette/{id}` o `/ricette/ingredienti/{id}/prezzi`), foglio «Collega» (ricetta → toglie l'ingrediente e viceversa; «Non-food» toglie entrambi) via PATCH articolo; «🗑 Elimina prodotto» admin/chef con doppio tocco → `DELETE /articoli/{id}` (disattiva).
- Spesa iPhone: «🗑 Non serve» su ogni riga non fatta (prima solo sulle proposte della linea).
- Resta di P3: la pagina di abbinamento guidato per i ~150 scollegati.

## SESSIONE 2026-11-08 (5) — Scorte cucina 1.16 + Lista spesa 1.1: 🖨️ Stampa `[core]`

`utils/stampaLista.js` (nuovo, platform UI): finestra A4 + stampa del browser — non è il mattone M.B (PDF brand), è un foglio di lavoro. Bottone nel frigo (`DentroFrigo`: ripiano per ripiano, colonne «In TRGB» e «Contato» a penna, segue «Solo mancanti») e nella Lista spesa mobile (`TabSpesa`) e desktop (`ListaSpesa.jsx` 1.1): solo da fare, per fornitore, urgenti in cima. Tolta la chip «movimenti» dalle righe del frigo (dopo la mig 229 sarebbe su tutte). Provato il rendering dei due fogli in Chromium; JSX compilato. Nessuna migrazione.

## SESSIONE 2026-11-08 (4) — Scorte cucina 1.15: tutto a movimenti (P1) `[core]`

Decisioni di Marco Q #326–#330 (doc `modulo_scorte_cucina.md` «Tutto a movimenti»). P1 di 3:
- **mig 229** (sistema 5.95): `cucina_articoli.da_riordinare` (nullable, riempita a 1); SEMAFORO/CONTA → MOVIMENTI senza inventare numeri (rosso → 0, verde/giallo senza numero restano NULL). Prova su copia DB: 238 articoli, 4 righe rosse a 0, 106 semaforo + 43 conta passati, idempotente.
- `tap_movimenti()`: rosso = RETTIFICA a 0; giallo = al minimo (senza minimo → 409 «Quanti?»); verde = conferma a delta 0 (quantità ignota → solo colore; a 0 → 409). Undo: annulla del movimento; da quantità ignota torna a «non so» col colore di prima (`ref_modulo` `tap_ignoto:<colore>`). `PATCH /semaforo` non dà più 409 fisso; `solo_colore` per l'undo.
- `aggiungi_a_lista_spesa` rispetta `da_riordinare = 0`. Articoli nuovi (form, incolla-testo, Linea) nascono MOVIMENTI; `_normalizza_articolo` forza MOVIMENTI.
- FE `CucinaMobile.jsx` 1.9: giro del frigo sempre col tap (409 → «Quanti?»), scheda senza scelta del regime, con «Da riordinare sì/no» e scorta minima sempre visibile. `LineaTab.jsx` regime MOVIMENTI.
- **Effetto da sapere:** il «fermo da N gg · da verificare» ora vale per tutti gli articoli (prima solo movimenti).
- Restano P2 (riordino a copertura 14/3, linea_esiti col flag) e P3 (collegamenti + abbinamento guidato).

## SESSIONE 2026-11-08 (3) — Scorte cucina 1.14: Sposta per tutti i regimi `[core]`

Logica di Marco: semaforo e conta spostano e lasciano traccia; movimenti fa un movimento che sposta; i movimenti vecchi restano dov'erano. Service `cambia_posto()` + `REF_CAMBIO_POSTO` (undo bloccato), `trasferisci()` ora sposta anche il ripiano di casa quando sposta tutto, endpoint `POST /cucina/scorte/sposta/` (sceglie fra le due), timeline della scheda con «da … a …». FE `CucinaMobile.jsx` v1.8: bottone sotto «Dove si trova» per semaforo/conta, foglio Sposta senza quantità quando non serve. Provato il service su copia del DB (semaforo, conta, movimenti, fusione su ripiano già occupato, undo rifiutato); JSX compilato. **Da verificare dopo il push:** su iPhone, Sposta su un articolo a semaforo.

## SESSIONE 2026-11-08 (2) — Frigo cucina: roba sui posti giusti `[locale:tregobbi]`

Errore di inserimento in Scorte & Frigoriferi: la roba era segnata su posti sbagliati (Banco frigo 1, Frigorifero 2, Frigorifero 3, Banco frigo 2). Script una-tantum `scripts/inverti_contenuto_frigo.py` con la mappa ripiano per ripiano confermata da Marco in chat (17 righe): sposta giacenze, lotti, `ripiano_casa_id` e movimenti; non tocca ubicazioni, soglie HACCP, checklist, manutenzioni, conte. Backup `foodcost.db.pre_fix_frigo_*` e segno `fix_frigo_2026_11_08` in `cucina_scorte_config` contro il doppio giro. **Applicato in produzione l'08/11, Marco: «a posto».** Nessuna migrazione, nessuna versione.

## SESSIONE 2026-11-08 — Pranzo 1.11: via la pubblicazione FTP del menu `[core]`

Marco vedeva in Menu Pranzo il bottone «Pubblica il menu sul sito» grigio con «FTP non configurato». Verificato: il sito legge già il menu da `GET /pranzo/public/settimana/` (risponde, settimana corrente). La strada FTP (PDF in `/privata/`) è superata dal 2026-10-24 e non è mai stata configurata. Tolti i due endpoint pranzo di pubblicazione, il blocco `<PubblicaSulSito>` in `PranzoMenu.jsx`, `menu_pranzo` da `_CHIAVI` e `_NOMI_DEFAULT` di M.J; docs `modulo_pranzo.md` (C-P-013 ❌ obsoleto), `architettura_mattoni.md`, `versions.jsx` pranzo 1.11. M.J e `PubblicaSulSito.jsx` restano: li usa la carta vini. Verificato: `py_compile` sui tre file Python; JSX non compilato (esbuild del Mac non gira nella VM), modifica = sola rimozione di un import e di un blocco.

Dopo il push: aprire Menu Pranzo, il blocco giallo non deve più esserci; PDF, PDF esterno e Storia invariati.

## SESSIONE 2026-11-05 (2) — Home sommelier `[core]`

Revisione Home per reparto (`docs/revisione_home_2026-11-04.md`, mockup capo sala/cucina/sommelier approvati in chat). Marco: «iniziamo dal sommelier, così vedo come lo usano».
- `useRegistraVenditaVino.js` = codice di ViniVendite (vini 3.93) spostato, regole invariate; unica differenza: `alert()` → messaggio del form. `submitVendita(mod)` accetta la modalità (i due tasti della Home). `confermaPrezzoCalice` = ramo «vendita al calice» del modale; il ramo «attivazione da residuo» resta nella pagina.
- `MatriceCelleVendita.jsx` estratta dalla pagina; `VendiOApriCard.jsx`, `CantinaWidgets.jsx`, `HomeSommelier.jsx` nuovi; Home → HomeSommelier per `role === "sommelier"` senza `?full=1`.
- Dati: `/vini/ordini/fornitori/` + `/riepilogo/`, `/vini/multifornitore/fatture/conteggi/` (nuovo), `/vini/multifornitore/listini/`, `/vini/magazzino/dashboard` (esauriti = `alert_carta_senza_giacenza` con QTA 0).
- Verifica: eslint (no-undef) e esbuild su tutti i file; render con dati finti a 1180 e 390 px con ricerca e scelta vino; query di `conteggi()` provata sul DB scaricato (66 righe Sogegross). ViniVendite non renderizzata in prova: va riprovata dopo il push.
- Capo sala e cucina: mockup approvati, da fare dopo aver visto l'uso del sommelier.

## SESSIONE 2026-11-05 — Home 4.1: decisioni C ed E `[core]`

- **C (Marco):** Incasso ieri e Coperti del mese solo ad admin e capo sala. Backend: `ha_ruoli(user, "admin", "capo_sala")` → `mostra_numeri_cassa`, altrimenti campi vuoti; le card moduli (pagina 2) calcolate prima, invariate. FE Home: KPI mostrati solo col flag.
- **E:** PreventiviInAttesaCard v1.2 (azioni inline + `useToast`, chip `bg-brand-cream`); `home_actions_router` con `Depends(solo_admin(...))` su 6 endpoint; 4 widget rinominati `_legacy.jsx` (rename, nessuna cancellazione).
- Verifica: esbuild sui file toccati, render della card preventivi con dati finti (proroga e libera inline), `py_compile` dei due router.

## SESSIONE 2026-11-04 — Home 4.0: card unica «Il turno» `[core]`

Revisione della Home (`docs/revisione_home_2026-11-04.md`), tre proposte disegnate, Marco ha scelto la **B**. Nessuna migrazione, sistema invariato (5.93), home 4.0.

- **TurnoCard.jsx** (nuovo): Prenotazioni + La Lavagna + Selezioni in una card. Tab sul turno in corso (`lavagna.turno`, ripiego 15:00), frase del turno solo sul turno in corso, chip selezioni cliccabili (`/selezioni/<chiave>`).
- **Lavagna.jsx** spezzata in pezzi esportati (`CopiaBriefing`, `LavagnaNota`, `LavagnaServizio`, `LavagnaEventi`, `BachecaLink`, `LavagnaVuota`); la card intera resta per HomeCucina.
- **AzioniRapideStrip.jsx** e **KpiMini.jsx** (nuovi), usati da Home e DashboardSala.
- **useAutoRefresh.js** (nuovo): 3 minuti fissi nel codice (scelta di Marco, come useNotifiche) + ricarica al ritorno in primo piano. Home la accende solo se non c'è la Home propria (sala/cucina) per non raddoppiare le chiamate.
- **Backend:** `/dashboard/home` non calcola più le 4 selezioni (le dà `/dashboard/lavagna`; campi vuoti per compatibilità) e con `?lieve=1` salta alert engine, linea e scheduler. `_selezioni_flat` aggiunge `chiave`.
- `SelezioniCard.jsx` non è più usata (resta il file, come Macellaio/Salumi/Formaggi Card: pulizia decisione E della revisione).
- Verifica: esbuild su tutti i file toccati, render con dati finti a 1180, 1024 e 390 px. Il `vite build` locale non gira nella VM Linux (binari rollup del Mac).
- Restano aperte le decisioni C (incasso/coperti a sommelier e viewer) ed E (pulizia) della revisione.

## SESSIONE 2026-11-03 — Vini › Fatture (VMF.3) `[core]`

Decisioni Marco: «se arrivano con la fattura della cantina sono diretti», «se arrivano con 0,75 arrivano dal loro magazzino», «considera il 2026».
- mig 226: `vini_fe_emittenti`, `vini_fe_righe`, `vini_fe_mappa`, `vini_prezzi_fornitore.confronto_id`, pagati → netti, setting `vmf_fatture_dal`.
- `app/services/fatture_righe_service.py` (platform, sola lettura `fe_righe`), `app/services/vini_fatture_service.py` (emittenti, aggiorna, suggerisci, abbina, ignora, risolvi, conferma_sicuri, stato), endpoint `/vini/multifornitore/fatture/*`.
- `vini_fornitori_service`: costo = ultimo pagato NETTO, EURO_LISTINO = netto ÷ (1 − SCONTO%); `netto_da_listino`; `proposta_carico` dà `prezzo_proposto`/`prezzo_netto`. `vini_ordini_db.ricevi`: pagato netto. SchedaVino: €/bt del carico proposto netto. FornitoriVino: «Ultimo pagato (netto)», costo in uso con listino − sconto.
- FE: `pages/vini/FattureVini.jsx`, ViniNav «🧾 Fatture» (admin, sommelier, capo sala), route `/vini/fatture`.
- Prova su copia DB: v. spec §4-bis. Endpoint non provati via HTTP (niente fastapi nella VM): provarli dopo il push.
- Aperto: sconti di scheda (SCONTO) che la fattura non riporta — decisione di Marco (spec D9).

## SESSIONE 2026-11-02 (3) — Listini fornitori e vini multi-fornitore `[core]`

**Dati (via API, con l'ok di Marco):** listino 0,75 ottobre 2026 applicato a 18 vini il 01/11 (costo + prezzo carta ricalcolato; Scavino escluso: comprato diretto); listino Marenzi novembre 2026: 34 voci Carta Bevande con costo, accisa, formato (+ formato a Cointreau, Capo, Jägermeister, Braulio, Sambuca), vini Cavalleri BdB 20,63, Monte Rossa Coupé 19,41, Bollinger 47,78 (= fatture Marenzi 7IT39). PDF in OneDrive `06-Fornitori/075/2026-10-listino-075.pdf` e `06-Fornitori/Marenzi/2026-11-listino.pdf`; confronti in `claude/confronto_listino_*.md`.

**Codice — VMF.1+VMF.2** (decisioni Marco in spec §1):
- mig 225: `vini_madre_fornitori`, `vini_prezzi_fornitore`, backfill (distributore → primo fornitore; EURO_LISTINO → pagato «storico»), setting `vmf_soglia_fattura_pct` (2).
- `app/services/vini_fornitori_service.py` (fornitori_del_vino, proposta_carico, aggiungi/rimuovi, imposta_preferito, registra_prezzo, scarta_prezzo, riallinea_costo); `app/routers/vini_multifornitore_router.py` (`/vini/multifornitore/*`), montato in `main.py`, in `core/moduli/vini/module.json`.
- `vini_magazzino_router` (MovimentoCreate.fornitore_id, risposta con `movimento_id` e `costo`), `vini_magazzino_db.ultimo_movimento_id`, `vini_ordini_db.ricevi` (prezzo riga → movimento e pagato fonte «ordine»; `movimento_id` per legare un carico già fatto), `vini_ordini_router.RigaRicevuta.movimento_id`.
- FE: `components/vini/FornitoriVino.jsx` (scheda › Prezzi), `components/vini/CaricoFornitore.jsx` (Movimenti › Carico), `SchedaVino.jsx`.
- Provato su copia DB: backfill idempotente, carico Scavino da 0,75 → costo 13 e carta 39,50, pagato più vecchio non cambia il costo, ordine ricevuto → pagato «ordine», carico da scheda + ricevi con movimento_id → giacenza contata una volta, preferito → DISTRIBUTORE riscritto. Endpoint non provati via HTTP (fastapi non c'è nella VM): provarli dopo il push.
- Nota: chi ha il ruolo sala può caricare con fornitore (registra il pagato) ma non chiudere un ordine (ricevi è da manager): il messaggio lo dice.

## SESSIONE 2026-11-02 (2) — WhatsApp del locale in sola lettura `[core]`

Marco: il giro del mattino non vede WhatsApp (gruppi, eventi, proposte menù). Ricerca fonti Meta del 2/11: la strada sicura è la «coexistence» (Cloud API + app Business sullo stesso numero, storico 6 mesi, niente gruppi, app da aprire ogni ~13 giorni); Baileys/whatsmeow scartati (termini WhatsApp, rischio blocco del numero). Decisione (Q #295): provare il fai-da-te con un'app Meta propria; riserve YCloud (gratis, da verificare) e 360dialog (49 €/mese). Modulo scelto da Marco: **clienti**.
- `224_clienti_whatsapp.py`: `clienti_wa_messaggi`, `clienti_wa_contatti`, `clienti_wa_eventi` + `clienti_impostazioni.wa_conservazione_giorni` = 90.
- `clienti_whatsapp_service.py` (nuovo): firma HMAC, elaborazione `messages`/`smb_message_echoes`/`history`/`smb_app_state_sync`/`account_update` (notifica agli admin se scollegato), pulizia oraria, `conversazioni`, `cerca`, `stato`, `collega` (scambio codice → `subscribed_apps` → dati numero → `smb_app_data` rubrica e storico; token non salvato).
- `clienti_whatsapp_router.py` (nuovo): webhook pubblico + `/stato`, `/collega`, `/conversazioni`, `/cerca`, `/conservazione` (solo admin). Montato prima di `clienti_router` in `main.py`; aggiunto a `core/moduli/clienti/module.json`.
- `preventivi_service.preventivi_con_invii` (nuovo, sola lettura) + connettore 1.8: `whatsapp_conversazioni`, `whatsapp_cerca`, `preventivi_inviati` (admin).
- `ClientiWhatsApp.jsx` (nuovo) + sezione «WhatsApp» in `ClientiImpostazioni.jsx` (Embedded Signup con `featureType: whatsapp_business_app_onboarding`).
- Test: webhook con payload finti su DB di prova (firma, doppioni, numero estraneo ignorato, payload rotto registrato, reazioni escluse dal «da rispondere», cliente riconosciuto dal telefono), `collega` con Graph simulato, strumenti MCP registrati e chiamati, JSX compilato con esbuild. `preventivi_con_invii` provato in sola lettura sul DB vero (Milesi: inviato via email il 22/10).
- VERSION era rimasto 5.87 al push 5.88: riallineato a 5.89.
- Doc: `modulo_clienti_crm.md` §17, `connettore_mcp.md`, `guida_whatsapp_meta.md` (nuova), roadmap CL.19, changelog.

## SESSIONE 2026-10-29 — Gift card «in bianco» per le scatoline di Natale `[core]`

Marco: 20 codici «aperti» da stampare per le scatoline di Natale, prezzo da segnare quando si vendono; scadenza 25/12/2027 per tutto il lotto. Fatto: stato `in_bianco`, `POST /in-bianco` e `POST /{id}/vendi`, filtro e stampa lotto, «Vendi» al banco e nel dettaglio, pagina pubblica «non ancora attivato». Nessuna migrazione. Provati: backend con TestClient su DB vuoto (creazione lotto, esclusione da stats, Scarica rifiutato 409, vendita, doppia vendita 409, annulla→riattiva torna in bianco), PDF di 20 pagine col QR leggibile. Non provato in produzione.

Dopo il push: Gift Card › «+ Lotto in bianco» → 20, scadenza 25/12/2027, nota «scatoline Natale 2026» → filtro «In bianco» → «🏷️ Stampa 20 etichette» (carta 29x90mm). Attenzione: una sessione parallela ha modifiche Prenotazioni non committate nello stesso repo (prenotazioni_router.py, prenotazioni_tavoli_service.py).

Commit: `./push.sh "[core] Gift card in bianco: lotto di codici da stampare, prezzo alla vendita (clienti 3.22)"`

## SESSIONE 2026-10-27 — Gift card: lo staff scansiona dall'app `[core]`

Marco: la vista staff su `/regalo` dipendeva dal login di Safari (non vale dall'app sulla schermata Home, scade in 8 ore). Decisione: lo staff legge il QR solo dall'app. «📷 Scansiona» nel banco di `ClientiGiftCard.jsx` (riusa `QrScanner`), `/regalo` solo vista cliente. Provati: sintassi e rendering di `/regalo`. Non provato: scansione reale da iPhone.

Commit: `./push.sh "[core] Gift card: Scansiona QR al banco dall'app, /regalo solo vista cliente (clienti 3.20)"`

## SESSIONE 2026-10-26 — Gift card: etichetta sul rotolo 29×90 `[core]`

Prova di stampa fatta da Claude sul Mac di Marco (Anteprima, Brother QL-820NWB condivisa da «UnderlineBook»). 62×29 orizzontale e 29×62 verticale stampavano solo il QR: il rotolo montato è **29×90,3 mm** (misurato da Marco), non il 29×62. Ora l'etichetta è 90×29 con QR e testo centrati (richiesta di Marco), e il PDF esce in piedi 29×90 nel verso del rotolo (`pdfEtichetta.js` v1.2, `ruota` + `centra`). Marco l'ha stampata scegliendo la carta «29x90mm»: funziona. Il dialogo della Brother propone ancora «Altra 210×297»: serve un preset salvato. Magnet (gestore finestre) blocca i clic di Claude nel dialogo di stampa. Le etichette vini (`/vini/etichette`) hanno ancora i formati 29×62 e 62×40 col vecchio window.print.

Commit: `./push.sh "[core] Gift card: etichetta 90x29 sul rotolo 29x90, QR e testo centrati (clienti 3.18)"`

## SESSIONE 2026-10-25 (5) — Gift card: etichetta in PDF e «Prenota il tavolo» `[mixed]`

Alla prima prova da Safari il dialogo proponeva HP Smart Tank, A4, intestazioni: Safari ignora `@page size` e una pagina web non può scegliere la stampante. Marco vuole stampare anche dagli iPad (la QL-820NWB fa AirPrint; consigliato cavo di rete + IP fisso). Soluzione: PDF 62×29 generato nel browser (`utils/pdfEtichetta.js`, nuovo, platform), aperto in scheda nuova aperta dentro il clic; dopo «Emetti» si apre la card (l'apertura automatica sarebbe bloccata). Pagina `/regalo`: «Prenota il tavolo» col widget TRGB incorporato (nota «Gift card <codice>») o TheFork da `locale.json → prenota_esterno` se il widget è spento (oggi `widget_attivo = 0`). Scelto da Marco: widget TRGB. Provati: PDF 175,7×82,2 pt, 1 pagina, qpdf ok, QR letto con OpenCV; rendering /regalo con widget acceso e spento. Non provato: stampa reale, iPad.

Commit: `./push.sh "[mixed] Gift card: etichetta in PDF 62x29 (Mac e iPad) + Prenota il tavolo su /regalo (clienti 3.17, prenotazioni 2.22)"`

## SESSIONE 2026-10-25 (4) — Gift card: etichetta QR sul buono stampato `[mixed]`

Marco stampa i buoni (bordeaux, riquadro 122×36) e ci incolla un'etichetta della Brother QL-820NWB. Il QR, letto da noi, apre la card per scaricarla; letto dal cliente, dice solo cosa gli hanno regalato (deciso: **mai l'importo**). Fatto: mig 213 `token_pubblico` (chiave casuale nel QR, non il codice sequenziale), `GET /public/regalo/{token}`, `GET /clienti/giftcard/qr/{token}`, `GET /clienti/giftcard/{id}/etichetta`; pagina pubblica `Regalo.jsx` (vista cliente coi colori di `branding.json → giftcard`, vista staff con Scarica a due tocchi); `EtichettaGiftCard.jsx` 62×29; dopo «Emetti» parte l'etichetta invece del PDF; `QrSvg` spostato in `components/` (EtichetteVini lo importa da lì). Provati: migrazione su copia del DB (94 card, chiavi uniche, idempotente), sintassi dei JSX, rendering di etichetta e delle due viste in Chromium. Non provato: build Vite completa (node_modules del Mac), stampa reale.

Dopo il push: emettere una card di prova → etichetta 62×29 nel dialogo (QL-820NWB, carta 29×62, margini nessuno, 100%); inquadrarla con un telefono non loggato (vista cliente, niente importo) e con uno loggato (Scarica); annullare la card di prova.

Commit: `./push.sh "[mixed] Gift card: etichetta QR 62x29 sul buono + pagina /regalo cliente/staff (mig 213, sistema 5.78, clienti 3.16)"`

## SESSIONE 2026-10-25 (3) — Voci «qb» nella modifica ricetta `[core]`

Brief (Marco): la pagina di modifica ricetta non gestiva l'unità «qb»: la riga compariva con un'altra unità e quantità 0, e il salvataggio dava 422 — R229, R230, R231 importate con righe qb non si modificavano più. Design approvato da Marco il 2026-10-25.

- **Server:** la validazione (`RecipeItemIn._qty_o_qb`: qty 0 solo con qb, varianti «q.b.»/«QB» → «qb») era già entrata con f4d774ba. Nuovo `app/services/ricette_qb.py` (`QB_UNITS`, `is_qb`): l'import, la validazione, il costo e lo storico usano lo stesso. Il costo: una voce qb vale 0 e non rende la ricetta «incompleta» anche se l'ingrediente non ha prezzo (`_calc_item_cost`); in scheda la riga costo è «—» (`line_cost` None, prima 0,00 €). Lo storico FC salta le voci qb anche nel conteggio di completezza. Allergeni invariati (non guardano la quantità). Endpoint invariati (PUT `/foodcost/ricette/{id}` già con M.G admin/chef/sous_chef/commis).
- **Pagine:** `VoceQuantita.jsx` (nuovo) in Modifica e Nuova ricetta: tendina con «qb (quanto basta)», con qb la quantità è vuota e disattivata; scegliendo qb la quantità si svuota. Un'unità fuori elenco (es. «porzione» da un import) resta visibile invece di comparire come un'altra. Al salvataggio una riga scelta senza quantità blocca con «Riga N (nome): manca la quantità… oppure scegli qb» — prima spariva in silenzio.
- **Prova** (VM, copia di `foodcost.db` del 25/10 14:50, router HEAD vs nuovo): le 4 ricette con voci qb (R49, R229, R230, R231) hanno costi totali e food cost identici; salvataggio simulato come la pagina (stesse voci, stessi costi) → R229, R230, R231 identiche; R49 Caponata bianca identica nelle voci e nei costi, cambia solo la cache allergeni (era vuota, al salvataggio diventa «sedano»: era vecchia, non c'entra il qb). `RecipeItemIn`: g/0 rifiutato, QB/0 e «q.b.»/5 → 0 qb, kg/1,2 ok. JSX compilati con esbuild.
- **Dato da fare dopo il push:** R231 Salsa Mornay, «Burro unigrana» (185) → «Burro nostrano latini novita'» (424), 45 g: per il burro Marco dà priorità a Latini.

## SESSIONE 2026-10-25 (2) — Food cost dei piatti del pranzo `[core]`

Brief (Marco): un «valore di vendita pranzo» unico e configurabile per il food cost dei piatti del Menu Pranzo (oggi n/d: il cliente paga il Menù Business, non il piatto). Design approvato da Marco il 2026-10-25; punto 2 deciso: **vince il prezzo della ricetta**, il FC pranzo compare in più solo nella scheda.

- **Impostazione:** `pranzo_settings.valore_piatto_fc` (mig 212 ADD COLUMN, default 10; anche in `_ensure_schema`/`update_settings`/`SettingsUpdate` con `ge=0`). UI in Impostazioni → Menu Pranzo sotto i prezzi del Menù Business. 0 = regola spenta. Endpoint invariato (`PUT /pranzo/settings/`, `GESTIONE_PRANZO`).
- **Calcolo:** `app/services/foodcost_prezzo_service.py` (servizio platform, niente import fra router): `prezzo_riferimento` = `selling_price` se > 0, altrimenti il valore del pranzo se il piatto ha il servizio «Pranzo di lavoro» (basi escluse). `_enrich_recipe_with_costs` lo usa (un `contesto_pranzo` per lista: due query in tutto); `selling_price` non viene toccato. Stesso prezzo nello storico FC e nel conteggio «senza prezzo» del widget Home. `PRANZO_SERVICE_NAME` ora è la sola copia del nome del servizio (anche in `pranzo_repository`, 3 query parametrizzate).
- **Pagine:** `PrezzoVendita.jsx` → «10,00 € PRANZO» in archivio (ordinamento sulla colonna Vendita ora sul prezzo di riferimento), dashboard (top 5 + riga «N piatti del pranzo… su 10 €») e scheda; nella scheda di un piatto con prezzo suo che sta anche al pranzo, sotto il FC compare «PRANZO 10 € xx%». Connettore: `food_cost_su` e `food_cost_pct_pranzo` in `ricetta_leggi`/`ricette_cerca`.
- **Prova** (VM, copia di `foodcost.db` del 24/10): mig 212 due volte (idempotente); 112 piatti del pranzo → 111 con fonte pranzo, 1 con prezzo suo (Prosciutto e burratina, 15 €, FC pranzo calcolato); piatti alla carta invariati; basi senza fonte; valore 0 → regola spenta; valore 12 → FC ricalcolato; `-1` rifiutato (422); JSX compilati con esbuild.
- **Trovato:** 111 dei 112 piatti del pranzo nella copia locale hanno la composizione vuota → FC 0% (già oggi lo stesso per 17 piatti alla carta col prezzo): il FC medio della dashboard scende a ~2%. Decisione aperta per Marco. Lo storico FC dà valori strani (~665%) su qualche mese per un piatto del pranzo: calcolo dello storico preesistente, da guardare a parte. Il riquadro Margine di Menu Pranzo ha ancora un calcolo del costo suo (`_compute_recipe_cost_per_unit`): proposto di sostituirlo, non fatto.
- **R225 / R227:** nella copia locale non ci sono ancora; i 10 € a mano si tolgono dopo il push, con l'ok di Marco.

## SESSIONE 2026-10-25 — Connettore MCP: ricette e ingredienti `[core]`

Brief (Marco): esporre la Gestione Cucina al connettore, così Claude inserisce e completa ricette senza il browser (prima: decine di passaggi, abbinamenti da correggere a mano, sessione scaduta). Design approvato da Marco il 2026-10-25 con le scelte A–F.

- **8 strumenti** (modulo `ricette`), tutti sopra le funzioni delle rotte della pagina: `ricette_cerca`, `ricetta_leggi`, `ricetta_aggiorna`, `ricetta_importa` (anteprima/conferma con override, default come `RicetteImport.jsx`), `ingredienti_cerca`, `ingrediente_prezzo_aggiungi` (fornitore per nome o P.IVA, non crea fornitori), `ingrediente_aggiorna` (unità base rifiutata se ci sono già prezzi), `ingrediente_unisci` (F). Ruoli dei router via `_ruoli` (M.G). Doc: `connettore_mcp.md` §4, `modulo_ricette_foodcost.md` §3.3.
- **A — allergeni:** cambiare gli allergeni di un ingrediente non ricalcolava nessuna ricetta, e una base modificata non aggiornava i piatti che la usano. Ora `allergeni_service.ricalcola_risalendo` / `ricalcola_per_ingrediente` (PUT ricetta, PUT ingrediente con allergeni, unione).
- **B — doppioni:** `ricetta_importa` con conferma si ferma (409) se una ricetta col nome uguale esiste già, salvo `forza_doppioni`.
- **C — `n_voci`** in `GET /foodcost/ricette` (una query GROUP BY).
- **Trovato strada facendo:** `RecipeItemIn` aveva `qty > 0`, quindi una ricetta importata con voci «qb» (qty 0) non si salvava più dalla pagina di modifica (422). Ora «qb» → qty 0, il resto qty > 0. `VERSION` era 5.75 contro `sistema.version` 5.76: riallineato.
- **Prova** (container, copia di `foodcost.db`, server MCP costruito con `costruisci` e strumenti chiamati con `call_tool`): anteprima con pari merito (Sale 88% su 5 candidati), override per id e «nuovo», conferma con id restituiti, doppione bloccato, aggiorna con voci «qb» rimandate, servizi per nome, ciclo e qty 0 rifiutati, allergeni su 3 livelli (base → piatto → piatto) e azzerati con `[]`, prezzo «Sogegross» → SOGEGROSS S.P.A., fornitore ambiguo e assente, unità base bloccata con prezzi, unione, ruolo sala respinto sugli ingredienti. Boot di `main.py` ok.
- **Aperto:** completando un placeholder resta la nota «Placeholder da import ricette — da completare» (la pagina fa lo stesso).

## SESSIONE 2026-10-23 — Visite del sito `[core]`

Brief (Underline Studio/Marco): leggere in TRGB le visite del nuovo www.tregobbi.it (statico su Aruba) e capire se porta prenotazioni, senza cookie né banner.

- **Decisione:** modulo a sé `sito` (riceve e scrive dati, tabelle `sito_*` in `sito.sqlite3`), pagina come linguetta di Statistiche (aggregatore read-only che la affianca alle prenotazioni). Marco ok 2026-10-23.
- **Marco, note al piano:** (1) le sue visite non contano: `?nonconto=1` → flag in localStorage, `?nonconto=0` lo toglie; (2) solo percorsi pubblici veri: `/nuovo/` escluso da configurazione, pagine `noindex` escluse dallo snippet; (3) prima del push l'elenco dei file; (4) Recharts solo se già presente → c'è (`^3.6.0`).
- **Privacy:** IP e User-Agent solo in memoria (bot, 120 eventi/10 min per IP, hash del giorno con sale in memoria); hash azzerato a giorno chiuso; grezzi 13 mesi, totali giornalieri per sempre.
- **Prenotazioni dal sito** = `fonte` `widget` (TheFork Booking Module, 65 negli ultimi 30 giorni) + `sito` (widget TRGB), per `data_prenotazione`.
- **Prova locale** (venv di prova, DB `clienti` copiato): 4 eventi buoni registrati; scartati `/nuovo/`, obiettivo fuori elenco, tipo ignoto, URL al posto del percorso, Googlebot, curl, Origin estraneo, senza Origin, JSON rotto, 3 KB; chiusura del giorno e pulizia oltre 13 mesi ok; JSX controllati con esbuild.
- **Aperto:** la voce «Sito» nel menu ☰ di Statistiche si vede anche se il modulo `sito` fosse spento (la linguetta no): da sistemare se un locale lo spegne.

## SESSIONE 2026-10-20 — Q nel browser `[core]`

Marco: «utente Q con psw interna per gestire il browser e fare dei lavori direttamente da Cowork». Scelte sue: accesso «la cosa più sicura, senza passaggi da me» → link usa-e-getta (nessuna password); ruolo superadmin; Q entra in Dipendenti senza PIN.
- `connettore_db` 1.1: tabella `connettore_accesso_q` (sha256, scade, creato_da, usato_il).
- `oauth.py` 1.2: `crea_accesso_q` / `usa_accesso_q` (2 minuti, una volta, solo con `TRGB_CHIAVE_Q`).
- `server.py` 1.5: strumento `accesso_browser` (platform, solo superadmin), riga BROWSER nelle istruzioni; `costruisci(..., url_app)`; `main.py` passa `TRGB_APP_URL` o `dominio_app` (nuovo in `locali/tregobbi/locale.json`).
- `auth_service`: identità «Q» nei token (`q`, `q_fino`) senza stare in users.json, `token_q()`, «Q» riservato in `add_user`. `auth_router`: `POST /auth/accesso-q`, refresh di Q fino a `q_fino`, verifica-pin ok per Q.
- Frontend: `pages/AccessoQ.jsx` (toglie subito il segreto dalla barra), `App.jsx` la apre prima del login, `SezionePinGate` lascia passare Q.
- Prove (copia nel container): 11 casi auth (primo uso, riuso, falso, scaduto, token Q senza claim, sessione finita, senza chiave, «Q» riservato, tiles) e strumento MCP (Q sì, admin no, URL su app.tregobbi.it). JSX compilato con esbuild. Non provato nel browser vero: si prova dopo il push.

Commit: `./push.sh "[core] Q nel browser: link d'accesso usa-e-getta dal connettore (accesso_browser), pagina /accesso-q, Q superadmin senza PIN (login 2.3)"`

## SESSIONE 2026-10-19 — «Le mie buste paga» nella nav di Dipendenti `[core]`

Segnalazione di Marco: entrando con un dipendente, nella sezione Dipendenti si vedeva solo «Turni». `DipendentiNav` filtra i tab per sotto-modulo e i tab self-service non c'erano. Aggiunti «🗓️ I miei turni» (`/miei-turni`) e «📄 Le mie buste paga» (`/mie-buste-paga`) con `sub: null` = ogni ruolo (il backend già risolve l'utente sul proprio dipendente). `MieBustePaga.jsx` ora monta la nav della sezione. Dipendenti 2.39.

## SESSIONE 2026-10-19 (1) — Redesign Clienti e Prenotazioni: bozzetti e scheda cliente `[core]`

- Audit su iPad/iPhone → organizzazione nuova approvata (Prenotazioni = sala, Clienti = CRM che si apre sulla ricerca, colore per modulo). Bozzetti su canvas (3 versioni per schermata): Marco ha scelto A per tutte. Tutto in `docs/redesign_clienti_prenotazioni.md`.
- Scritto il passo 1: `ClientiScheda.jsx` v3.0 (render nuovo; logica, modifica, note, merge invariati, riusati dentro le linguette), `PrenotazioniForm` `defaultCliente`, `get_cliente` prima/ultima visita solo su prenotazioni completate e passate, `consumi_cliente` con `prenotazione_id`. Sintassi verificata con esbuild; non provata nel browser (si guarda dopo il push).
- Prossimo: passo 2, lista clienti iPad con anteprima + Clienti che si apre sulla ricerca + menu senza «Prenotazioni».

## SESSIONE 2026-10-18 (4) — Scheda cliente «Cosa ha mangiato» `[core]`

- Fase 3 di K.15. `abbinamento_conti_service.consumi_cliente` (conti per cliente o per sue prenotazioni, piatti per volte, da bere per spesa) + `sposta_cliente` chiamato dal merge; `GET /clienti/{id}/consumi` in `clienti_router.py`; `ConsumiTab` in `ClientiScheda.jsx`. Provato su DB temporanei: 13 coperti / 800 € → 61,54 € a coperto.
- Pushata la fase 1-2 (419c6b43), credenziali iPratico nel `.env` del VPS (fatte da Marco, controllate: 1 riga). Storico lanciato da Claude via API con la sessione di Marco.
- Marco ha chiesto dei conti in «modalità test» di iPratico (accesso nascosto): restano fuori dallo scarico. Claude ha spiegato che non costruisce strumenti per tenere traccia di vendite senza scontrino; Marco d'accordo.

## SESSIONE 2026-10-18 (3) — Conti iPratico Cloud riga per riga `[core]`

- **Perché:** Marco vuole sapere cosa ha mangiato e speso ogni cliente («Marco, tavolo 10, ha mangiato X, Y, Z e ha speso N €»). L'export `.xls` di iPratico è aggregato. Analizzato insieme il back office `ipraticocloud.com`: le pagine leggono un'API interna con ogni conto chiuso, riga per riga → `analisi_ipratico_cloud.md`. Verificato: basta il token; il token cambia a ogni login → il server fa il login da solo (modulo semplice, niente captcha). Prova su 17/10: i conti si abbinano alle prenotazioni TRGB per tavolo, ora e coperti.
- **Fatto (fase 1 di K.15):** `app/models/cassa_conti_db.py`, `app/services/ipratico_cloud_service.py`, `app/routers/cassa_ipratico_router.py` (montato in `main.py` + scarico notturno), `core/moduli/cassa/module.json`, `IpraticoCloudSezione.jsx` in Impostazioni Vendite. Provato in locale con dati finti (raggruppamento alla romana, orari UTC→Italia, idempotenza, errori nel log, login con server finto, router con TestClient). Non provato contro iPratico vero dal server: va fatto dopo il push con «Prova l'accesso».
- **Fase 2 (idea di Marco: farla alla Chiusura turno, quando chi chiude ha il servizio in testa):** `app/services/abbinamento_conti_service.py` (platform, ponte cassa ↔ prenotazioni/clienti), endpoint servizio/abbina/da-sistemare/tavoli/finestra, `components/cassa/ContiServizio.jsx` nella Chiusura turno e in Impostazioni. Sala vede anche gli importi (decisione Marco). Provato sui dati veri del 17/10 (copia locale del DB clienti): 15/23 da soli, 4 proposte, 3 walk-in, 1 banco. Verificato dal vivo che iPratico ha i conti ~40 s dopo il pagamento, prima della Z.
- **Prossimo:** fase 3 — scheda cliente «Cosa ha mangiato» (visite con piatti, vini, spesa; spesa media/totale, preferiti).

## SESSIONE 2026-10-18 (2) — Connettore MCP: incassi per Q `[core]`

Marco vuole nel brief dell'osteria di Q il fatturato di ieri e del mese in corso con la percentuale. Confronti decisi da lui: ieri contro la media dello stesso giorno della settimana nelle ultime 8 settimane (come la Home), mese dal 1° a ieri contro gli stessi giorni dell'anno prima.
- `app/connettore/server.py` 1.4: `incassi_riepilogo` (modulo cassa, admin e contabile), chiama `dashboard_router._incasso_ieri` e `vendite_aggregator.totali_periodo`. Una riga nelle ISTRUZIONI.
- Provato su copia dei DB (admin_finance copiato dal VPS, poi cancellato): ieri 17/10 4.757 €, 75 coperti, +16,1%; ottobre 1-17 40.122,99 € contro 29.621 € del 2025, +35,5%; il primo del mese dice che non c'è niente da contare.
- Docs: `connettore_mcp.md` §4, changelog.

## SESSIONE 2026-10-18 (1) — Le mie buste paga: archivio self-service e presa visione `[core]`

Richiesta di Marco: nella pagina del dipendente, il dipendente loggato vede il proprio archivio delle buste paga e le scarica; al primo download la busta risulta «letta» anche all'admin.

- **Backend** (`dipendenti.py`): `GET /dipendenti/mie-buste-paga/` e `GET /dipendenti/mie-buste-paga/{id}/pdf`, aperti a tutti i ruoli ma risolti sul `dipendente_id` dell'utente loggato (stesso schema di `/turni/miei-turni`); busta di un altro → 404. Il primo download scrive `letta_il` + `letta_da` (`UPDATE … WHERE letta_il IS NULL`, la data non si sposta più). I download admin da `/buste-paga/{id}/pdf` non segnano nulla.
- **Mig 198**: `buste_paga.letta_il`, `letta_da` (ADD COLUMN idempotente; aggiunte anche alla lista difensiva di `init_dipendenti_db`).
- **Frontend**: nuova `MieBustePaga.jsx` su `/mie-buste-paga` (fuori dal guard modulo, come MieiTurni), bottone in «I miei turni» e link «📄 Buste paga» nel widget turni di Home Cucina. In `DipendentiBustePaga.jsx` chip «✓ letta» / «non letta».
- Versioni: dipendenti 2.37, sistema 5.62. `VERSION` era rimasto a 5.57 contro 5.61 di `versions.jsx`: riallineati a 5.62.
- Docs: `modulo_dipendenti.md` (C-D-310, C-D-311, route, tabella permessi), changelog.
- **Blocco PIN sezione** (seconda richiesta, dopo il push 33feff13; sistema 5.63, dipendenti 2.38): `SezionePinGate.jsx` attorno alle `<Routes>` (un gate unico: dentro la sezione niente PIN a ogni pagina), prefissi `/dipendenti`, `/mie-buste-paga`. Sblocco solo in memoria; si richiude uscendo, ricaricando o dopo `pin_sezione_minuti` (mig 199, default 5, UI in Impostazioni › 🔒 Blocco PIN). Backend `POST /auth/verifica-pin` (`auth_service.verifica_pin`, contatori di lockout condivisi col login, errore 403 e non 401 perché `apiFetch` su 401 fa logout). Tastierino estratto da `LoginForm` in `components/PinPad.jsx` e riusato. È un blocco d'uso sul dispositivo: i permessi degli endpoint restano M.G.

## SESSIONE 2026-10-17 (1) — Spalmatura per categoria anche sulle spese fisse `[core]`

Verifica in produzione (5.57, 2bfc275a): VINO e ALCOLICI spalmati correttamente; SPESE CONDOMINIALI no, perché arrivano da spese fisse. Marco: estendere la regola alle spese fisse, ma solo non mensili.
- `conto_economico._spese_fisse_con_regole`: uscite di spese fisse con frequenza ≠ MENSILE, tipo non PRESTITO/RATEIZZAZIONE/RATEIZZAZIONE_TASSE/STIPENDIO/F24_STIPENDI, senza spalmatura manuale → N quote dal mese di `periodo_riferimento`.
- Test su copia DB: totale 2026–2027 invariato (100.058,25 €), cambiano solo le righe SPESE CONDOMINIALI.
- Discusso con Marco (non fatto): cosa ha senso spalmare (gas bimestrale, detergenza, TARI/IMU/SIAE) e cosa no (attrezzature = ammortamento; cartella ADER e avviso bonario IVA 2025 = pregressi, andrebbero esclusi dal CE come RATEIZZAZIONE_TASSE).
- controlloGestione 2.29, docs modulo_controllo_gestione (C-CG-SP02), changelog.

## SESSIONE 2026-10-16 (10) — Prenotazioni: doppione TheFork/a mano, menu tavolo in mappa `[core]`

- Prenotazioni 2.9 (pushata, b8b6099a): `POST /prenotazioni/{id}/unisci-in/{altra_id}` + bottone «Tieni quella TheFork, elimina questa» nel Planning. Unire i clienti non unisce le prenotazioni (caso Petersen 32514 → 32524). Testato su copia DB.
- Prenotazioni 2.10, mig 194 `tavoli_blocchi`: menu al clic su tavolo libero nella mappa (aggiungi prenotazione / blocca / sblocca). `PrenotazioniForm` accetta `defaultTavolo`, `defaultTurno`. Ruoli blocco: admin, sala, sommelier. Testato su copia DB (blocco, doppio blocco = aggiorna motivo, mappa, disponibili, sblocco, viewer 403).
- Prenotazioni 2.11, mig 195: fasce orarie del servizio (`prenotazioni_fasce_service.py`, `FasceTurno.jsx`, override online su TheFork). ATTENZIONE: il backend (mig 195, router, service, thefork_service `_richiesta`/`api_put`) è finito nel commit c2517dbb della 2.10 perché Marco ha pushato a metà lavoro; il frontend arriva con la 2.11. Testato su copia DB con TheFork finto (gruppi contigui, errore 403 conservato sulla fascia, ritorno al default, viewer 403). Da verificare dal vero: che il token B2B abbia lo scope di scrittura (override).
- Prenotazioni 2.12, mig 196: tavoli dividibili (flag in Editor, «✂️ Dividi in due» / «🔗 Riunisci» dalla mappa, metà A/B virtuali per turno). Testato su copia DB (non dividibile → 400, divisione, metà in mappa e disponibili, riunisci rifiutato con prenotazione su 10A, riunisci ok).
- Prenotazioni 2.13: fix limiti noti §9.1 (giorno_chiusura UI → codifica backend, -1 = nessuno) e §9.2 (solo_admin su PUT /config, CRUD tavoli, layout, combinazioni). Testato su copia DB con TestClient (sala 403, admin/superadmin 200, settimana con 3 → mercoledì chiuso, -1 e vuoto → nessuno).
- Prenotazioni 2.13 è uscita dentro il commit 2bfc275a (spalmatura) di un'altra sessione: già in produzione.
- Prenotazioni 2.14, mig 197: recensioni TheFork (`thefork_recensioni_service.py`, `recensioni_router`, `PrenotazioniRecensioni.jsx`, `RecensioneCard.jsx`, tab in ClientiScheda; merge clienti sposta le recensioni). Testato su copia DB con TheFork finto (collegamento cliente/prenotazione, notifica sotto soglia, giro solo_nuove, risposta, permessi sala/admin/viewer). Da verificare dal vero: scope di lettura recensioni e di scrittura reply.
- Prenotazioni 2.20, mig 205: prenotazioni dal sito (decisioni di Marco: pagina nostra + iframe nel sito, conferma automatica fino a 6 e richiesta oltre, email automatiche, IT/EN). Testato su copia DB con TestClient (calendario, chiusure, orari, conferma, gruppo → REQUESTED, esca, tempo, email errata, limite invii, annullamento, email EN, avvisi) e la pagina con Playwright su dati finti. Da fare da Marco: nginx per l'iframe (deploy.md), SMTP configurato, telefono e accensione in Impostazioni › Dal sito.
- Prenotazioni 2.21: prenota.tregobbi.it attivo sul VPS (DNS Aruba, certbot, verifiche: /api/public/prenota/info ok, /api/auth/login 404, frame-ancestors tregobbi.it). Prompt per l'agente del sito consegnato a Marco. Prossimo proposto: chiudere da solo l'online su TheFork quando una fascia si riempie in TRGB (le prenotazioni dal sito TheFork non le vede).
- Direzione decisa da Marco: TRGB diventa il gestionale delle prenotazioni; su TheFork resteranno 3-4 tavoli. Si copiano e migliorano le funzioni di TheFork Manager; quello che l'API non permette si fa solo in TRGB. Da valutare: POST /v1/restaurants/{id}/reservations, PATCH /v1/reservations/{id}, PATCH …/cancel (scrivere su TheFork le prenotazioni prese in TRGB), recensioni (GET /v1/reviews, PUT reply), riconoscimento chiamante (customers/phone, callRecognitions).

## SESSIONE 2026-10-16 (11) — Connettore MCP: scadenze dipendenti, scadenziario, prenotazioni `[core]`

Richiesta: Q e Claude da claude.ai devono fare via MCP ciò che la skill /sb chiedeva a Marco di fare a mano. Lavoro su un worktree mentre su `main` andavano prenotazioni e preventivi: nessuna rotta toccata.
- `app/connettore/server.py` 1.3: 8 strumenti nuovi. Scadenze dipendenti (admin): `scadenze_dipendenti_elenco`, `scadenza_dipendente_crea`, `scadenza_dipendente_aggiorna`. Scadenziario (admin, contabile): `scadenziario` (sola lettura), `uscita_segna_pagata`. Prenotazioni (admin, sala, sommelier, contabile): `prenotazioni_giorno`, `prenotazioni_periodo`, `prenotazione_crea`. Una riga per famiglia nelle ISTRUZIONI.
- La logica di questi moduli sta ancora negli handler: gli strumenti chiamano la funzione della rotta (`lista_scadenze`, `crea_scadenza`, `modifica_scadenza`, `get_uscite`, `segna_pagate_bulk`, `get_planning`, `search_clienti`, `crea_prenotazione`) con l'utente del token; `_strumento` traduce `HTTPException` in errore leggibile. Nessuna estrazione: rotte identiche.
- `crea_prenotazione` non manda email, WhatsApp né notifiche: non è servito un parametro per spegnerle. `creato_da`/`prenotato_da` = autore (`Q` o `claude (utente)`), fonte `manuale`, canale `Telefono` se non detto.
- Decisioni prese da me: segna pagata con `segna_pagate_bulk` (il bottone «Segna pagate» della pagina, sceglie data e metodo) e non con `stato-pagamento`; scadenziario = stati aperti del filtro di default della pagina, VERIFICARE a parte; prenotazioni solo da oggi in avanti; cliente ritrovato solo dal telefono (per nome → errore con l'elenco); risposte senza telefono/email/preferenze dei clienti e senza IBAN; scadenze: nessun campo autore (la tabella non l'ha), `aggiungi_nota` datata; non si vedono le scadenze dei dipendenti non attivi (come la pagina); niente bump di sistema (nessuna migrazione, come la chiave di Q).
- Prove su copia dei DB locali (locale temporaneo, poi cancellato): 79 controlli in-process, 17 sulle rotte HTTP, giro via HTTP contro il solo connettore con la chiave di Q. Dettagli in `connettore_mcp.md` §8.
- Docs: `connettore_mcp.md` §3, §4, §8; `modulo_dipendenti.md` §5.5 + C-D-309; `modulo_controllo_gestione.md` C-CG-MCP1/2; `modulo_prenotazioni.md` C-P-MCP1/2; roadmap MK.2 (parziale), MK.6, MK.7; changelog.

## SESSIONE 2026-10-16 (9) — Spalmatura di default per categoria `[core]`

Marco: «il vino lo setterei di base a 3 mesi». Prima la spalmatura si metteva solo a mano su fattura/spesa fissa. Dai dati 2026: 72 fatture con righe VINO, solo 37 da fornitori «Vino» → Marco ha scelto la regola **per riga** (opzione 2).
- Mig 191: `fe_categorie`/`fe_sottocategorie` + `spalmatura_mesi_default` (NULL eredita, 1 = non spalmare, N>1) e `spalmatura_valida_dal`.
- `app/services/spalmatura_regole.py` (nuovo): carica regole, priorità manuale > sottocategoria > categoria.
- `conto_economico._aggregate_fatture_con_regole`: usato solo se c'è almeno una regola; quote dal mese di competenza, descrizione «(quota k/N)».
- `fe_categorie_router` v1.3: `PUT /{id}/spalmatura`, `PUT /sotto/{id}/spalmatura` + campi nella lista. `fe_import` dettaglio: `spalmatura_regola_mesi` per gruppo.
- FE: `SpalmaturaDefaultChip.jsx` (nuovo) nel `CategorieManager` di `FattureImpostazioni.jsx` (v2.5; `FattureCategorie.jsx` è morta, /acquisti/categorie fa redirect), `FattureDettaglio.jsx` badge + card «Automatica».
- Test su copia DB (`~/scratch` della VM): senza regole output identico; VINO 3 mesi dal 2026-01 → totale gen26–gen27 invariato 222.991,24 €; regola 1 = identico; endpoint 200/400/404 ok. Permessi: router già admin+contabile.
- Docs: modulo_controllo_gestione (C-CG-SP01, C-A-SP01/02), modulo_acquisti §2.7/§8.2/§9, roadmap G.3.2, changelog.

## SESSIONE 2026-10-16 (8) — F24 paghe nello Scadenzario `[core]`

Richiesta: gli F24 (paghe e no) non comparivano in Scadenzario né nel saldo previsto. Decisioni di Marco (16/10): spesa fissa «F24 paghe» tipo `F24_STIPENDI` con stima per i mesi futuri; **una rata per ogni pagina con SALDO FINALE > 0** (le deleghe si pagano separatamente: la pag. 1 di luglio, 209,77, è uscita da sola con I24 su BPM il 20/08); F24 tutto a zero → rata 0 € chiusa; F24 non paghe a mano dalle Spese Fisse; caricare tutto da gennaio. Le pagine grosse (DM10/1001) degli F24 2026 **non sono pagate** (Marco): restano SCADUTO.
- `f24_parser.py` v1.1: debito/credito decisi dalla **colonna** (posizione x della parola), non più dal codice. Prima 1631, 1701 a credito finivano a debito (set: righe 7.699,84 vs 6.638,12 vero). Aggiunti 3796/3797 (rimborsi addizionali, mese facoltativo). Saldo finale letto accanto a «EURO» («000» = 0). Controllo righe = saldo stampato, altrimenti warning. Nuovi `tipo_f24` (PAGHE se DM10 o 1001) e `saldo_da_pagare`. Verificato su mag-set 2026: tutte le pagine quadrano al centesimo.
- Mig 190: `f24_deleghe` (una riga per pagina: saldo finale, file, rata collegata) + `cg_uscite.allegato_url`.
- `app/services/f24_scadenzario_service.py` (nuovo, platform): crea la spesa fissa se manca, rata nel piano (`cg_piano_rate`, periodo = mese della scadenza, `-r2` per la seconda delega dello stesso mese, data specifica = quella stampata) + uscita SPESA_FISSA con nota «Paghe <mese> · pag. x/y» e link al PDF. Re-import stesso hash = aggiorna; rate già chiuse non toccate (avviso). Importo della spesa fissa = saldo dell'ultimo F24 (stima che il generatore proietta dopo l'ultima rata).
- `dipendenti.py`: l'import F24 salva il PDF in `uploads/f24/<anno>/` e chiama il servizio; `GET /dipendenti/buste-paga/f24/{hash}/pdf` (admin, contabile).
- `conto_economico.py`: in **cassa** l'F24_STIPENDI conta solo se pagato, nel mese di `data_pagamento` (prima: nel mese di scadenza anche se non pagato). Competenza invariata (escluso: già nell'ELAB).
- FE: Scadenzario mostra nota delega + «📄 PDF» (fetch autenticato); risultato import F24 elenca le rate create.
- Test su copia del DB (giu-ott): 6 rate (agosto 2: 209,77 + 5.642,40 su `2026-08-r2`), re-import idempotente, rata pagata non toccata, CE cassa agosto = 209,77 solo dopo il pagamento simulato. Generatore spese fisse non eseguito (manca fastapi nella VM): verificare dopo il push che Nov/Dic compaiano come stima 6.638,12.

## SESSIONE 2026-10-16 (7) — Prenotazioni TheFork in tempo reale (webhook B2B API) `[core]`

Richiesta di Marco: TheFork (Régis Pezous, 12/10) dà l'accesso B2B API, incluso nel piano Enterprise; vuole l'indirizzo del webhook. Modulo: prenotazioni (+ servizio clienti).
- Mig 189: `prenotazioni_thefork_eventi` in clienti.sqlite3 (registro avvisi, stati ricevuto/fatto/ignorato/in_attesa/errore).
- `app/services/clienti_thefork_service.py` (modulo clienti): `upsert_cliente`, `upsert_prenotazione`, `trova_cliente_id`, `aggiorna_tag_vip`, `pulisci_telefono` — spostati dall'import XLSX di `clienti_router` (nessun cambio di comportamento: import provato identico, hash delle tabelle uguali fra vecchio e nuovo codice).
- `app/services/thefork_service.py`: client OAuth2 (urllib, token in cache), mappature API → TRGB, registro eventi, elaborazione con lock, recupero periodo, stato. `app/routers/prenotazioni_thefork_router.py`: webhook pubblico (token in query, 401/503/400) + 6 endpoint admin. Montato prima di `prenotazioni_router`. module.json aggiornato.
- Frontend: `PrenotazioniImpostazioni.jsx` v2.2, sezione 🍴 TheFork. Sintassi verificata con esbuild, non provato nel browser.
- Schema API letto dall'OpenAPI di docs.thefork.io (base `https://api.thefork.io/manager`, token `https://auth.thefork.io/oauth/token`). TheFork NON firma i webhook: niente verifica HMAC possibile, solo token nell'URL.
- Provato su copia del DB con un finto server TheFork (vedi `modulo_prenotazioni.md` §12).
- Incidente: il push b29003e4 dell'altra sessione ha preso dentro i file TheFork a metà (push.sh aggiunge tutto). Effetto in produzione: mig 189 applicata, webhook spento (503), import XLSX sul servizio nuovo (provato identico). Nessun danno.
- Bozza risposta a Régis preparata, non inviata.

## SESSIONE 2026-10-16 (6) — /uploads pubblico solo per menu_carta `[core]`

Emerso coi Candidati: `app.mount("/uploads", StaticFiles(UPLOADS_DIR))` serviva senza login tutta `/home/marco/trgb_uploads` (sul VPS: `admin_finance/` vuota, `documenti_dipendenti/` 9 file con nomi `<id>/<AAAAMMGG>_<nome>`, `ipratico_uploads/` 6 export; in arrivo `candidati_cv/`, `pratiche/`, eventualmente `backups/vini/`). `locali/tregobbi/data/uploads` (intermittenti, utenze) non era servita. Elencate solo le cartelle, nessun file aperto, nessuna richiesta HTTP sui nomi reali.
- Frontend: nessun link diretto a `/uploads` tranne `foto_path` della carta (`CartaMenuPubblica.jsx`, `MenuCartaDettaglio.jsx`). Documenti, CV e pratiche hanno già endpoint di download autenticati (documenti e CV solo admin).
- Scelta di Marco: pubblico solo `/uploads/menu_carta/`. `main.py`: mount su `UPLOADS_DIR/menu_carta`, creata al boot (senza, StaticFiles dà 500 invece di 404). Path nel DB invariati.
- Prove su copia (locale temporaneo `prova_uploads` + cartella upload finta, poi cancellati; `email-validator` installato solo in scratch perché manca nel venv locale): foto carta 200; documenti/iPratico/CV/`/uploads/`/`..`/`%2e%2e` 404; upload + download documento da superadmin 200, senza login 401, da sala 403; link diretto al documento appena caricato 404; foto creata dopo l'avvio 200.
- Docs: `deploy.md` (mount + probe), changelog.

## SESSIONE 2026-10-16 (5) — Candidati `[core]`

Marco: le candidature del second brain diventano la sezione «Candidati» dentro Dipendenti, come da mockup approvato. Lavoro su un worktree (ramo `worktree-agent-a2ffdc8033a58e5e8`) mentre su `main` andavano i preventivi: migrazione 188 (la 187 è dei preventivi).
- Mig 188: tabella `dipendenti_candidati` in `dipendenti.sqlite3` (solo CREATE IF NOT EXISTS).
- `app/services/candidati_service.py` (tutta la logica: elenco/contatori/doppioni, crea, aggiorna, cambia_stato, scarta, CV, elimina; CV di 12 mesi calcolato), `app/routers/candidati_router.py` (prefix `/dipendenti/candidati`, `solo_admin` su tutto; «assumi» riusa `create_dipendente` e copia il CV negli allegati), montato in `main.py` prima di `dipendenti`; manifesto `core/moduli/dipendenti/module.json`.
- Permessi: sub `candidati` (admin) in `modules.json` e `DEFAULT_MODULES`; nuovo `modules_router.SUB_DA_AGGIUNGERE` che la scrive nel runtime del VPS (il seed di produzione non è in git); route con `roles={["admin"]}`, tab nascosto ai non-admin.
- Connettore MCP 1.2: `candidati_elenco`, `candidato_crea`, `candidato_aggiorna` (autore Q / claude (utente)), una riga nelle istruzioni.
- Frontend: `DipendentiCandidati.jsx` v1.0, tab 📝 Candidati con badge dei nuovi (`DipendentiNav` 1.3), route in `App.jsx`.
- `scripts/importa_candidati_sb.py`: import di `candidature.md` (prova a vuoto di default, `--scrivi`, `--db`).
- Decisioni prese da me (le più semplici): l'elenco di default nasconde scartati E assunti (casella «Scartati e assunti»); assumere copia il CV (non lo sposta); un'email non valida non blocca l'assunzione; reparto e stato dell'import dedotti dal testo; il CV `.md` del second brain resta come riferimento nelle note.
- Prove su copia dei dati locali (locale temporaneo, poi cancellato): migrazione applicata e rieseguita; import a vuoto, `--scrivi`, secondo giro con 5 doppioni saltati; API con TestClient (63 controlli, compreso «assumi» con CV e con email rotta, 403 per sala/chef/sommelier/contabile/viewer, sub nel runtime); strumenti MCP (19 controlli); build Vite ok; pagina vista nel browser in locale (computer e telefono, cambio stato riuscito).
- Docs: `modulo_dipendenti.md` (§2, §3, §4.2, §5.9 con C-D-301…308, §9), `connettore_mcp.md` §4, roadmap D.13, changelog.

## SESSIONE 2026-10-16 (4) — Lista preventivi: filtri visibili, default «Prossimi» `[core]`

- Causa: sidebar filtri `hidden lg:block` (invisibile sotto 1024 px) + anno corrente fisso → eventi 2027 fuori elenco.
- `lista_preventivi(periodo='prossimi')`: `data_evento` vuota o `>= date('now','localtime')`; `GET /preventivi?periodo=prossimi`. Senza parametro invariato.
- `ClientiPreventivi.jsx` v1.2: «Periodo» (Prossimi / Tutti / anno corrente ±1 / −2), mese solo con anno, barra compatta + «Altri filtri» sotto lg, vuoto con «Mostra tutti». Clienti 3.3. Build Vite ok, non provato nel browser.
- Trovato: PRE-2026-003 «Prima Comunione Calvi — pranzo 4/4/2027» era `is_bozza_auto=1` (mai premuto «Crea preventivo») → invisibile in lista. Nel frattempo risalvato come PRE-2026-005. Scelta di Marco: in lista si vedono le bozze automatiche con titolo vero (non `BOZZA_AUTO_TITOLO`), badge «non salvata»; in scheda avviso arancio, «Salva modifiche» le promuove. Stats invariate (le escludono). Provato su copia DB: titolo vero visibile, placeholder nascosto.

## SESSIONE 2026-10-16 (3) — Preventivi: menu «a corpo» e menu gruppi di stagione `[core]`

Richiesta di Marco: per i menu gruppi dell'osteria serve il prezzo a corpo, indipendente dai piatti. Piano approvato (sconto menu resta a persona, `menu_scelto_id` sulla testata, testo WA/copia, MK.3 rinviato).
- Mig 187 (solo ADD COLUMN, default neutri): `clienti_preventivi_menu.pricing_mode/prezzo_corpo/prezzo_corpo_vino/doppio_prezzo/prezzo_corpo_scelta`, gli stessi (meno la scelta) + `stagione` su `clienti_menu_template`, `clienti_preventivi.menu_scelto_id`.
- `preventivi_service`: a corpo il subtotale è il prezzo a corpo scelto; con ≥ 2 menu totale del menu scelto, altrimenti 0 + forbice `totale_min/totale_max`; `etichetta_prezzo`, `testo_cliente`. `menu_templates_service`: stagione, campi a corpo, `crea_menu_da_templates`. Nuovi endpoint `GET /preventivi/{id}/testo`, `GET /menu-templates/stagioni`, `POST /preventivi/{id}/menu/da-template`.
- Fix libreria template: 403 a tutti (`is_admin(dict)` → M.G) e 500 su ogni lettura (`service_types.code` non esiste).
- Fix composer: dopo ogni ricarica sconto (e ora prezzi a corpo) si riallineavano al primo menu invece del tab attivo.
- Frontend: composer v2.3 (Somma piatti / A corpo, doppio prezzo, portata al posto del prezzo, ✓ scelto dal cliente, stagione, multi-carica), scheda v1.5 (totale «da X a Y», 💬 WhatsApp, 📋 Copia testo), Impostazioni Menu Template v1.2. Build Vite ok.
- Provato su copia del DB: migrazione idempotente, PRE-2026-001/002 invariati; preventivo con 2 menu a corpo doppio prezzo + extra «Menù bambini 2 × 25» → forbice 1.400–1.610, scelta Picche (vino incluso) 1.610; template con stagione, caricamento di 2 template come alternative, duplica; PDF alternative e menu scelto controllati. Non provato nel browser.
- Docs: `modulo_preventivi.md` (C-P-032…036, §4.1, §5, §8, §10, §12.1), changelog, roadmap (CL.15, CL.4 parziale, MK.3).
- Pushato: commit 680eb06c (deploy ok, backend UP, nessun errore nei log nei primi 30 s).

## SESSIONE 2026-10-16 (2) — Il second brain dell'osteria entra in TRGB `[locale:tregobbi]`

Decisione di Marco: il second brain (OneDrive `12-SecondBrain`) si sposta in TRGB e si gestisce da Q; candidature → sezione «Candidati» in Dipendenti (da progettare); diario e storia della casa → Q.
- Già in TRGB: le 14 pratiche, scadenze Mirla e Spuri, prenotazioni Petersen/Osterhaus/Siikanen, rate (spese fisse).
- Scritte nel DB di produzione (backup `dipendenti.sqlite3.pre-q-20261016_140614`): 5 scadenze in `dipendenti_scadenze` — Nicoli fine contratto 31/12/2026; fine proroga intermittenti 31/01/2027 per Lentini, Albuquerque, Gamuvka, Vasilevskaya.
- `docs/operativo/rete.md` e `rete-questioni-aperte.md` copiati dal second brain (niente password), in `index.md`.
- Scam SRL (assistenza Pacojet) non entra: Acquisti elenca solo fornitori con fatture → sta in Q.
- Aperto: Tenaris 15/10 e Poli 19/10 (in attesa di conferma nel SB, non in TRGB); sezione Candidati (5 CV) → fatta nella sessione (5), da pushare.

## SESSIONE 2026-10-16 — La chiave di Q nel connettore MCP `[core]`

Marco (progetto Q, la sua memoria personale su q.carminati.org): Q deve poter leggere e scrivere in TRGB con le regole di TRGB. Scelta sua: «direi Q così ci rendiamo conto, lo teniamo come superadmin, non c'è un utente visualizzabile ma si connette direttamente».
- `app/connettore/oauth.py` 1.1: `chiave_q()` da `TRGB_CHIAVE_Q` (≥ 32 caratteri), `load_access_token` la riconosce prima dei token OAuth (soggetto `q:servizio`), `utente_attivo` la traduce in `{"username": "Q", "role": "superadmin"}` solo se la chiave è configurata.
- `app/connettore/server.py` 1.1: i passi scritti da Q hanno autore `Q` (gli altri restano `claude (<utente>)`).
- Doc: `docs/connettore_mcp.md` §3, §7.5, prove.
- Prove su copia dei dati locali (cancellata): 8 unitarie + giro completo da Q verso il solo connettore. La chiave sul VPS è già nel `.env` (non in git); serve solo il push.
- Nota a margine: `requirements.txt` non elenca `email-validator`, che il backend richiede (sul VPS c'è, 2.3.0): un'installazione nuova da zero si fermerebbe.

## SESSIONE 2026-10-10 (7) — Vini iPratico: codice anche nello SKU `[core]`

Marco: «per i vini lascialo anche nel nome (aiuta i ragazzi a riconoscerlo) però direi di metterlo anche in SKU».
- `ipratico_products_router` 2.2: `_wine_id_da_sku` (accetta «0123» e 123 numerico), `_wine_id_da_riga` (SKU poi nome) usato da upload ed export; export scrive SKU sui vini abbinati e sui nuovi, header `X-Updated-Sku` (esposto in `main.py`). `iPraticoSync.jsx`: chip «SKU agg.».
- Prove su copia DB con l'export delle 14:53 (`claude/export_ipratico_20261010_1453.xlsx`): 1.391 SKU scritti e nient'altro; secondo giro con un nome ritoccato a mano e SKU numerico → riconosciuto, nome rimesso, SKU riscritto come testo; upload 1.391 abbinati.

Commit: `./push.sh "[core] iPratico: codice dei vini anche nella colonna SKU, riconoscimento SKU poi nome (vini 4.0)"`

---

## SESSIONE 2026-10-10 (7) — Push lento: override systemd backend `[locale:tregobbi]`

Marco: «Push → VPS» fermo quasi un minuto. Causa: `systemctl restart trgb-backend` nel post-receive aspettava che uvicorn chiudesse il flusso `/mcp` aperto da claude.ai (journal: 14:47:02 «Waiting for connections to close» → 14:48:28 shutdown). Fix applicato da Marco sul VPS: `/etc/systemd/system/trgb-backend.service.d/override.conf` con `--timeout-graceful-shutdown 5` + `TimeoutStopSec=15`. Docs: `deploy.md` §5 (canonico), `installazione_nuovo_server.md` §5.1 (template), `connettore_mcp.md` §2, `problemi.md` INFRA-1, `changelog.md`. Solo docs da pushare.

## SESSIONE 2026-10-10 (6) — Bevande iPratico: codice nello SKU `[core]`

Marco ha importato in iPratico il file della 3.98 (98 bevande con «B0123 …» nel nome) e chiede «togliamo il codice nel nome».
- `ipratico_bevande_service` 1.1: codice nella colonna SKU (vuota su tutto l'export), nome solo «produttore nome». Riconoscimento SKU → codice nel nome (legacy, ripulito) → nome identico nelle categorie bevande. Contatori nuovi `per_nome`, `doppi`; errore chiaro se manca la colonna SKU.
- `iPraticoSync.jsx`: colonna SKU nell'anteprima, chip «Riconosciute dal nome» / «Doppioni».
- Prove su copia DB: export originale (98 aggiunte con SKU, 0 nomi con codice), seconda passata, file 3.98, export iPratico reale delle 14:44 (`claude/export_ipratico_20261010_1444.xlsx`: cambiano solo Name e SKU sulle 98, stessi Id), SKU persi (98 riconosciute dal nome).
- Verificato sull'export iPratico delle 14:53: SKU conservato su tutte le 98 bevande, nessun nome con codice, nessun Id nuovo o sparito.

Commit: `./push.sh "[core] Bevande su iPratico: codice B nella colonna SKU, nome senza codice (vini 3.99)"`

---

## SESSIONE 2026-10-10 (5) — Carta Bevande su iPratico `[core]`

Marco: «sistemerei tutte le sezioni, e le dividerei; lascia alcolici con i generici, e costruiamo le altre categorie per quelle nuove» + «faremo passare tutto da iPraticoSync». G&T non deciso: un prodotto per gin (liscio), G&T sul generico.

- Mig 186: `bevande_sezioni.ipratico` (JSON), seed categorie (Distillati per tipologia).
- `app/services/ipratico_bevande_service.py`: codice `B` + id, nome, categoria, `sincronizza_foglio` (passo 5 dell'export), `anteprima`, `salva_config` (rifiuta «Alcolici»/«Bottiglie»).
- `ipratico_products_router` 2.1: passo 5 nell'export (errori bevande non bloccano i vini), header `X-Bevande-Sync`, `GET /vini/ipratico/bevande/`, `PUT /vini/ipratico/bevande/{key}`. `main.py`: header esposto in CORS.
- `iPraticoSync.jsx`: riquadro «🥃 Carta Bevande su iPratico» (categorie, eccezioni per tipologia, anteprima nomi) + esito bevande nell'export.
- Prove su copia dei DB con l'export reale (`claude/export_ipratico_20261010.xlsx`): 98 aggiunte con reparto 10% e Family beverage, seconda passata 98 abbinate / 0 aggiunte, 18 Alcolici intatti, «Alcolici» rifiutata come categoria. JSX esbuild ok, UI non provata nel browser.
- Nomi accorciati su richiesta di Marco («abbrevia, metti solo produttore-nome»): niente formato, produttore senza località tra parentesi e senza «Birrificio».

Commit: `./push.sh "[core] Carta Bevande su iPratico: voci con codice B, categorie per sezione, stesso export dei vini (mig 186, vini 3.98, sistema 5.50)"`

---

## SESSIONE 2026-10-10 (4) — IVA calcolo prezzo + analisi iPratico bevande

- Errore della sessione (1): IVA di default 22%, ma la somministrazione al tavolo è al 10% (export iPratico: tutto «Rep. 1 (10%)»). Default → 10 in `bevande_prezzi_service` 1.2 e nel modale parametri. Sezioni già attive da correggere da UI. Vini 3.97.
- Analisi export prodotti iPratico (10/10, 2.652 righe) per collegare le bevande come i vini: proposta inviata a Marco, decisioni aperte.

Commit: `./push.sh "[core] Carta Bevande: IVA di default 10% nel calcolo prezzo (vini 3.97)"`

---

## SESSIONE 2026-10-10 (3) — Calcolo prezzo su Amari & Liquori `[core]`

Marco: «mettimi la gestione del prezzo anche per la sezione amari e liquori».

- Mig 185: `calcolo_prezzo` attivo su `amari_liquori` con i default dei distillati, senza miscelati (la sezione non ha tipologia). Solo se vuoto.
- `CartaSezioneEditor` 1.6: «🧮 Parametri prezzo» visibile ad admin/sommelier in ogni sezione editabile, così le prossime si accendono da UI.
- Prove su copia del DB: mig 183→185, calcolo e costo su una voce amari, 185 rieseguita senza effetti; JSX esbuild ok.

Commit: `./push.sh "[core] Carta Bevande: calcolo prezzo anche su Amari & Liquori, parametri prezzo su tutte le sezioni (mig 185, vini 3.96, sistema 5.49)"`

---

## SESSIONE 2026-10-10 (2) — Carta Bevande: campo accisa `[core]`

Marco (dopo il push di b7596aa8 e due grappe inserite, bolla Marolo con l'accisa su riga a parte): «mettimi il campo accisa, così non sto a sommare a mano, me la danno sempre staccata».

- Mig 184: `bevande_voci.accisa_bottiglia REAL` (solo ADD COLUMN). Seed `bevande_db.py` 1.5.
- `bevande_prezzi_service` 1.1: costo = costo_bottiglia + accisa; `calcolo` espone `accisa` e `costo_bottiglia_totale`; l'accisa è tolta ai ruoli fuori da `RUOLI_COSTI` come il costo.
- Router 1.5 (campo su create/update/anteprima), `CalcoloPrezzoBox` 1.1 (campo «Accisa €»), `CartaSezioneEditor` 1.5 (normalizza e duplica il campo).
- Prove su copia del DB: migrazioni 183+184 (184 due volte), somma (40,86 + 3,67 → 44,53, 2,54 a dose), chef non vede accisa né costo, anteprima sala; JSX esbuild ok.

Commit: `./push.sh "[core] Carta Bevande: campo accisa nel calcolo prezzo, sommato al costo bottiglia (mig 184, vini 3.95, sistema 5.48)"`

---

## SESSIONE 2026-10-10 — Carta Bevande: calcolo prezzo distillati `[core]`

Marco: «sezione carta, distillati, mettimi la possibilità di inserire il prezzo della bottiglia, così riusciamo a calcolare meglio il prezzo». Decisioni: formula a incidenza obiettivo (proposta Claude), costo IVA esclusa, costi visibili anche alla sala, modifica da sommelier in su.

- **DB (mig 183, solo ADD COLUMN):** `bevande_voci.costo_bottiglia/bottiglia_cl/dose_cl`, `bevande_sezioni.calcolo_prezzo` (JSON). Distillati attivati con 25% / IVA 22 / 0,50 / 70 cl / 4 cl, G&T sul Gin 5 cl + costo extra 0 (da impostare). Seed `bevande_db.py` v1.4 allineato.
- **Service:** `app/services/bevande_prezzi_service.py` — parametri, validazione, `calcola`, `arricchisci_voci` (toglie costo e calcolo ai ruoli fuori da `RUOLI_COSTI` = admin/sommelier/sala, via M.G `ha_ruoli`).
- **Router `bevande_router` v1.4:** campi nuovi su create/update, `calcolo` nelle letture, `PUT /bevande/sezioni/{key}/calcolo-prezzo` (admin/sommelier), `POST /bevande/calcolo-prezzo/anteprima` (RUOLI_COSTI).
- **FE:** riquadro «🧮 Calcolo prezzo» nel form voce (anteprima dal backend con debounce, «Usa questo prezzo»), colonna «Costo dose», filtro «Sopra obiettivo», modale «🧮 Parametri prezzo».
- **Prove:** su copia del DB (migrazione due volte, calcolo, miscelato, permessi admin/sommelier/superadmin/sala/chef/contabile, validazione parametri); sintassi JSX con esbuild. UI non provata nel browser.
- **Nota:** `docs/roadmap.md` era già modificato da un'altra sessione (sezione ML — Posta nel connettore MCP), non toccato da questa.

Commit: `./push.sh "[core] Carta Bevande: calcolo prezzo distillati dal costo bottiglia (mig 183, vini 3.94, sistema 5.47)"`

---

## SESSIONE 2026-10-08 (2) — Connettore MCP di claude.ai, mattone M.K `[core]`

Marco: «partirei dal 4.. creiamo il connettore, testiamo il passaggio da te a pratiche». Documento `docs/connettore_mcp.md` scritto sul modello del connettore del brain (`~/brain/app/connettore.py`, `oauth.py`), poi decisioni: `[core]` platform M.K (sistema 5.46), autorizzano solo admin/superadmin, autore dei passi `claude (<utente>)`, conferma prima di creare/chiudere e passo semplice senza chiedere.

- **Codice:** `app/connettore/server.py` (4 strumenti sopra `pratiche_service`, istruzioni, `Smista`, `sicurezza`), `app/connettore/oauth.py` (fornitore OAuth adattato dal brain: utente+PIN con `auth_service.authenticate_user`, utente riletto a ogni chiamata), `app/models/connettore_db.py` (`connettore.sqlite3`), `scripts/connettore.py` (elenca/revoca), `main.py` (`lifespan=_vita`, connettore costruito in fondo, mai bloccante), `requirements.txt` (`mcp==2.3.0`), manifesto platform.
- **Pratiche 1.1:** «Per chiudere serve l'esito» invece di «Esito (obbligatorio per chiudere) obbligatorio».
- **Prove** (pacchetti `mcp` copiati dalla venv del brain nel scratchpad, niente rete, locale temporaneo): OAuth completo (19 controlli, compresi riuso del codice e del rinnovo e utente declassato), strumenti (8 controlli), avvio di `main.py` su copia dei DB con e senza `mcp`; prove di service e router di Pratiche ancora verdi. Non provato il giro da claude.ai vero.
- **Nota:** la venv locale non ha `email_validator` (già prima): per far partire `main.py` in locale serve un finto pacchetto, solo per le prove.
- **Push dal worktree:** questa volta prima `git merge --ff-only main` nel worktree, poi a fine lavoro `merge --ff-only` su `main` e `push.sh` dalla cartella principale.

Commit: `./push.sh "[core] Connettore MCP di claude.ai: /mcp con OAuth utente+PIN, strumenti pratiche (mattone M.K, sistema 5.46)"`

---

## SESSIONE 2026-10-08 — Modulo Pratiche `[core]`

Marco: implementare il modulo `pratiche` seguendo `docs/modulo_pratiche.md` (modello deciso il 2026-10-08). Punti aperti del §7 confermati: «vai coi default» (termine solo da passo, preavviso 3 giorni, riapertura possibile, un allegato per passo max 20 MB PDF/immagini).

- **Backend:** `app/models/pratiche_db.py` (`pratiche.sqlite3`, schema al boot), `app/services/pratiche_service.py` (tutta la logica, senza Request: `crea_pratica`, `aggiungi_passo`, `chiudi`, `riapri`, `sposta_termine`, `collega`, `scollega`, `elenco`, `leggi`, più `aggiorna_testata`, `percorso_allegato`, `contatori`, `termini_da_avvisare`), `app/routers/pratiche_router.py` (prefix `/pratiche`, `solo_admin` su tutto il router, manifesto in testa), montato in `main.py` con `_mount`.
- **Avviso:** checker `pratiche_termini` in `alert_engine.py`; riga `alert_config` (3 giorni, 24 ore) creata da `init_notifiche_db` con INSERT OR IGNORE; etichetta in `alerts_router.CHECKER_LABELS` e in `NotificheImpostazioni.jsx`.
- **Home:** `dashboard_router._pratiche_summary` aggiunto a `moduli[]` solo per admin.
- **Permessi FE:** `pratiche` in `DEFAULT_MODULES` e nel seed `app/data/modules.json`; `modules_router._aggiungi_moduli_nuovi` lo aggiunge al runtime del VPS se manca (il seed sul VPS non è in git). Route con `roles={["admin"]}`.
- **Frontend:** `pages/pratiche/PraticheElenco.jsx`, `PraticaScheda.jsx`, `praticheUtils.js`; voce 📂 in `modulesMenu.js`; fallback card in `Home.jsx`.
- **Versioni:** `VERSION` e `sistema.version` 5.45, voce `pratiche` 1.0. Manifesto `core/moduli/pratiche/module.json`. Docs: Capability C-P-001…012 in `modulo_pratiche.md`, `index.md`, `roadmap.md` (sezione PRT), `changelog.md`, `CLAUDE.md` (14 moduli), `refactor_monorepo.md` (tabella R8).
- **Prove:** service su DB temporaneo (31 casi: scaduta/ferma calcolate, tre gruppi del checker, errori, chiusura/riapertura, backfill, collegamenti); router con TestClient (multipart, download, 400/404, 403 per contabile/viewer/sala, superadmin ok); checker in dry-run; build Vite ok. UI non provata nel browser.
- **Nessun dato inserito:** le 6 pratiche aperte le mette Marco dalla UI.

Commit: `d5db69d6` — in produzione il 2026-10-08 22:15. NB: il primo `push.sh` lanciato dal worktree aveva committato sul ramo del worktree e non su `main` («Già aggiornato»); risolto con `merge --ff-only` su `main` e nuovo push dalla cartella principale.

---

## SESSIONE 2026-10-06 (2) — Scarico da fotocamera in Vendite `[core]`

Marco: «aggiungi la possibilità di usare la fotocamera per scaricare nella sezione vendite». Bottone «📷 Scansiona QR» nel box Registra vendita: legge l'etichetta (`…/vini/cantina-mobile/{id}` o solo il numero), carica il vino con `GET /vini/magazzino/{id}`, lo seleziona e preimposta la locazione se è unica. Non registra da solo: la conferma resta su «Registra» (scelta celle Matrice e calici invariati). Scanner riusabile `components/QrScanner.jsx` + jsQR 1.4.0 (Apache-2.0) in `utils/vendor/`, perché Safari non ha BarcodeDetector. Prova end-to-end in Chromium con fotocamera finta che inquadra un'etichetta: lettura ok via jsQR.

Commit: `./push.sh "[core] Vini: Vendite, scansione QR etichetta con la fotocamera (vini 3.93)"`

---

## SESSIONE 2026-10-06 — Etichette QR per le bottiglie `[core]`

Marco ha collegato la Brother QL-820NWB (rotoli in prova: DK-11209 29×62 e DK-22205 62 continuo) e vuole partire dal QR per le bottiglie. Il QR punta alla scheda mobile esistente (`/vini/cantina-mobile/{id}`), così la scansione porta dritta a vendita/carico/conta: è la prima parte di V.13. Pagina `/vini/etichette`, stampa da browser con `@page` alla misura dell'etichetta (provata in Chromium: PDF 62×29 e 62×40 mm, una etichetta per pagina). QR in locale con qrcode-generator 1.4.4 copiato in `frontend/src/utils/vendor/` (niente npm install, niente api.qrserver.com). Da fare dopo: conta a tappeto da scansione; eventuali altre etichette (preparazioni cucina) quando Marco le chiede.

Commit: `./push.sh "[core] Vini: etichette QR bottiglie per Brother QL-820NWB (vini 3.92)"`

---

## SESSIONE 2026-10-03 — Home della cucina `[core]`

Marco: «lavoriamo sulla sezione cucina per cuochi e aiutocuochi.. quando entrano vedono la bacheca va bene, non devono vedere il fatturato del giorno prima né i coperti né le prenotazioni.. facciamo un widget con i turni del dipendente, la lavagna e sotto i tasti che useranno».

- **`frontend/src/pages/HomeCucina.jsx`** (nuovo; il nome `DashboardCucina` è già preso da `/cucina/dashboard`): card «I miei turni» (oggi + 6 giorni da `GET /turni/miei-turni`, 2 settimane ISO; 404 = utente non collegato a un dipendente → messaggio), `Lavagna` sola lettura, griglia tasti da `useHomeActions(role)`.
- **`Home.jsx` v9.4**: chef/sous_chef/commis → `<HomeCucina/>` sempre (niente `?full=1`, a differenza della sala).
- **`dashboard_router.py`**: `GET /dashboard/home` legge l'utente; per `RUOLI_CUCINA` prenotazioni/incasso/coperti/fatture tornano vuoti.
- **Tasti default**: `CUCINA_ACTIONS_DEFAULTS` (Cucina iPhone, Frigo e congelatori, Lista spesa, Ricette, I miei turni) per sous_chef/commis, `CHEF_ACTIONS_DEFAULTS` + Selezioni del giorno (solo lo chef ha il modulo). Specchio in `homeActionsFallback.js`.
- **Lasciato com'è, apposta:** la Lavagna mostra i coperti del turno e i tavoli con allergie — Marco ha detto «la bacheca va bene» e in cucina servono.
- Babel ok su HomeCucina/Home/fallback; ast ok sui due .py.
- **Tasti Home cucina rivisti** (Marco: «per cuochi e aiutocuochi metti i pulsanti: cucina (iphone), lista spesa, ricette, menu carta, selezioni»). Dati già applicati via API il 03/10 per chef/sous_chef/commis (DELETE + POST `/settings/home-actions/`). Codice allineato: `CUCINA_ACTIONS_DEFAULTS` unica per i 3 ruoli (tolto `CHEF_ACTIONS_DEFAULTS`), fallback FE specchio. **Selezioni a sous_chef/commis**: router-level `richiede_ruoli` dei 4 `scelta_*_router.py` + `modules_router.DEFAULT_MODULES` + seed `app/data/modules.json`; runtime modules già aggiornato via `PUT /settings/modules/` (03/10). Scrittura selezioni resta admin/chef. Finché non si pusha, il tasto Selezioni per sous/commis apre la pagina ma il backend risponde 403.
- **«Cucina iPhone» → «Gestione Frigoriferi e scorte»** (Marco: «oggi lo separiamo e anche spesa»). `CucinaMobile.jsx` v1.6: `TABS` = frigo, scorte; `PAGINE_A_SE` = oggi, spesa (stesse route, senza `Modi`/`TabBar`, classe `a-se`); route senza tab → frigo. `modulesMenu.js` e `RicetteNav.jsx`: «Oggi» + «Frigoriferi e scorte». Tasti Home cucina via API (03/10): Oggi, Gestione Frigoriferi e scorte, Lista spesa, Ricette, Menu Carta, Selezioni; defaults BE/FE allineati. cucinaScorte 1.8.
- **Commis senza Selezioni / Menu Pranzo / Menu Carta** (Marco: «mettigli solo due link alla visualizzazione dei menu»). Backend: `scelta_*_router` senza commis; `menu_carta_router` router-level senza commis (public_router `/menu-carta/public/today` intatto); `pranzo_router` resta leggibile ai commis ma scritture/pubblica/margine/settings con `GESTIONE_PRANZO` (admin, chef, sous_chef). Seed `modules.json` + `DEFAULT_MODULES` + runtime (PUT 03/10): selezioni e `ricette/pranzo` senza commis. Frontend: `ProtectedRoute` accetta `roles` (usato su `/menu-carta*`), `modulesMenu` voci con `roles` (Header le filtra), `RicetteNav` «Menu» solo admin/chef/sous_chef, nuova pagina **`/pranzo/vista`** (`PranzoVista.jsx`, sola lettura da `/pranzo/menu/oggi/`), HomeCucina apre `/carta/*` con caricamento pieno. Tasti commis via API: Oggi, Frigoriferi e scorte, Lista spesa, Ricette, Menu del pranzo, Menu alla carta (`COMMIS_ACTIONS_DEFAULTS` + fallback).
- **Dati demo tolti** (Marco: «togli tutti i dati demo») via API il 03/10: 18 articoli [DEMO] disattivati, «[DEMO] Dispensa secco» disattivata, 4 righe spesa [DEMO] cancellate. Sono soft-delete (attivo=0); per sparire anche dal DB: `python3 scripts/seed_cucina_demo.py --rimuovi` sul VPS.
- **Lista spesa scrivibile** (Marco: «aggiungi in spesa la possibilità di scrivere»): `CucinaMobile.jsx` v1.7, form in testa a TabSpesa → `POST /lista-spesa/items/` (titolo, quantità libera, urgente).
- **Lista personale «cose da fare»** (Marco: «una lista di cose da fare personale … io come superadmin una board, loro vedono solo la propria, widget in Home per ciascun dipendente»; poi «non sono veri task, puoi usare lo schema» e «possono metterle come vogliono, una nota organizzata personale»). Tabella `todo_personali` in tasks.sqlite3 (init `tasks_db.py`, nessuna migrazione: tabella nuova), **separata da `task_singolo`**. `app/routers/todo_router.py` (montato in main.py, classificato in `core/moduli/task_manager/module.json`): `GET/POST /todo/`, `PATCH/DELETE /todo/{id}`, `POST /todo/riordina/`, proprietà = username del token (404 su righe altrui); `GET /todo/board/` con `solo_superadmin`. Fatte visibili 7 gg (costante `GIORNI_FATTE_VISIBILI` nel router: è una regola di vista, non operativa). Frontend: `components/widgets/TodoPersonale.jsx` (aggiungi in cima, spunta, ×, tocco = modifica testo, ▲▼ = riordina) in HomeCucina, DashboardSala, Home; `pages/TodoBoard.jsx` su `/todo/board` (solo superadmin). Provato SQL d'ordine su copia del DB.
- **Lavagna** (Marco: «togli la notifica Prenotazioni e Fatture da registrare, mostra le selezioni complete senza tagliarle»): `lavagna_service._eventi` senza il blocco «prenotazioni entrate oggi» (disdette restano); `_selezioni_flat` senza `[:2]`; `GET /dashboard/lavagna` filtra gli alert `tipo == "fatture"`. Vale per tutti i ruoli. Verificato `_selezioni_flat` e `build_lavagna` in locale.
- **Logout irraggiungibile su iPhone** (Marco): `Header.jsx` v6.1 — griglia `auto | minmax(0,1fr) | auto` (prima `1fr` cresceva col titolo e spingeva fuori la colonna destra), titolo modulo `truncate`, colonna destra `flex-shrink-0`; voce «Esci (logout)» in fondo al dropdown moduli (nascosta durante la ricerca).

## SESSIONE 2026-10-02 — Docs e versioni rimessi in pari `[core]`

Marco: «ci stiamo dimenticando della regola di aggiornare i documenti leggimi, versioni etc.. mi sembra tutto fermo». Controllo su git: changelog, sessione, versioni dei moduli e `modulo_*.md` toccati venivano aggiornati; fermi davvero erano `VERSION` (5.41 dal 01/09, mig 170→179 passate senza bump), `roadmap.md` (19/05), `readme.md` §13 (tabella versioni ricopiata, Vini 3.8 / Sistema 5.3) e l'intestazione di questo file (decine di «DA PUSHARE» già in produzione).

**Fatto (solo docs + numero di versione):**
- `VERSION` e `sistema.version` → 5.42, con commento di cosa è entrato.
- `roadmap.md`: voci chiuse/aggiunte giugno–ottobre in M, V, K, B, G, D, C, MC; B-DEBT1 e C-DEBT1 chiusi; M.J doppio → Housekeeping rinominato **HK**.
- `readme.md`: §13 diventa un rimando a `VERSION`/`versions.jsx`, §1 Ubuntu 24.04, §9 con Scorte cucina, Ordini vini, Intermittenti, Gift Card, multilingua.
- `modulo_cucina.md`: rimando a `modulo_scorte_cucina.md`.
- Intestazione di questo file riscritta; la vecchia è conservata in `archive/sessione_archivio_2026-06.md`. Sessioni e rilasci fino al 2026-06-30 archiviati (`archive/sessione_archivio_2026-06.md`, `archive/changelog_archivio_2026-06.md`), link in `## Storico` e `index.md`.
- `index.md`: aggiunta `pec_archivio_spec.md` (unico warning del lint, ora a zero).
- `CLAUDE.md`: regola del bump di sistema (migrazione/mattone/modulo nuovo = minor), roadmap da aggiornare a ogni voce chiusa, intestazione di sessione da ripulire a inizio sessione, archiviazione log.

In parallelo un'altra sessione lavorava alle note di credito FIC (fatture 3.2): i suoi file non sono stati toccati, le sue righe in testa a changelog/sessione/versions sono state preservate.

## SESSIONE 2026-10-02 (notte) — Fatture mancanti da FIC e note di credito `[core]`

**Fatture mancanti:** non era un bug di TRGB. 71 documenti erano fermi in FIC «Da registrare» (il sync legge solo le spese registrate). Marco ha forzato la registrazione (43 ok + 28 sistemate a mano), poi sync. Confronto con l'esportazione FIC 2026 (446 XML in `~/Downloads/Fatture in Cloud`): **tutte le 438 fatture presenti**, differenze solo di centesimi (Amazon), 28 righe TRGB non nell'esportazione = registrate dopo l'export. **Mancavano tutte le 8 note di credito** (1.126,30 €, imponibile 929,70): mai importate, zero TD04 nel DB.

**Fase 1 fatta (da pushare):** vedi riga in testa. Punti toccati: `fattureincloud_router` (loop su 2 tipi, TD04 su insert/update, dedup XML per genere di documento in fase 1 e 2, `note_credito` nel risultato), `fatture_filtri.py` nuovo, `escludi_nc` in dashboard_router (3), controllo_gestione_router (5, KPI dashboard), alert_engine (2), banca_router (4 candidati link), foodcost_matching_router (4, nel JOIN), fe_categorie_router (fornitori: NC nel gruppo ma fuori da conteggio e spesa; stats), fe_import (where list, `_EXCL_WHERE`, top righe, totale elenco), `fatture_stato_service` (nessuna cg_uscite per TD04, errore leggibile su set_stato). Provato su copia DB: filtri, CASE, dedup per genere, guardia cg_uscite. py_compile + babel ok.

**Decisioni Marco:** NC non collegata a una fattura = nessun effetto in CG («quando comparirà il collegamento la gestiamo»). Fase 2 **confermata**: NC in negativo nel CE alla data della NC (`competenza_anno_mese` per spostarla), categoria del fornitore/righe, su imponibile, anche per le NC non collegate. Da fare dopo la verifica del sync.

**Fase 1 verificata:** dopo il push il sync ha importato le note di credito («sono entrate», Marco). **Fase 2 fatta** (v. riga in testa).

**Da verificare dopo il push:** il nome del tipo FIC `passive_credit_note` (non verificabile senza rete): se sbagliato il sync segna «Fase1 API errore» e le spese restano ok. `GET /fic/sync/count` conta ancora solo le spese (non usato dalla pagina nuova).

## SESSIONE 2026-10-02 — Carta di credito, rate Abaco, Riconciliazione completa `[core]`

Tutto PUSHATO da Marco in giornata (parser carta + commissioni + mig 178, generatore spese fisse, cross-ref senza limit). Dati sistemati via API dal browser, sempre ricontrollando lo stato live prima di ogni scrittura (Marco lavorava in parallelo sulla Riconciliazione).

**Codice**
- `carta_pdf_parser.py`: righe senza MCC (QUOTA ANNUA) e storni «16,44-» (importo negativo); router salva `-mov.importo`, dettaglio/riepilogo con segno, automatch esclude storni (cartaCredito 1.9).
- `carta_match_service.py`: ricerca manuale nel «Cerca» senza vincolo CARTA/tolleranze (fornitore, n. documento, importo per prefisso); candidati automatici anche uscite `metodo NULL` non pagate e scadute; `tolerance_commissione_eur` (mig 178, default 2 €) con nota «Pagata con carta X € (commissione +Y €)» al link; `apply_link` accetta uscite non CARTA non pagate e le marca CARTA (1.10, 1.11). Fix `CercaUscitaModal`: `TextInput.onChange` riceve il valore → la ricerca non aveva mai funzionato.
- `controllo_gestione_router.import_uscite`: dentro l'intervallo del piano rate i mesi senza rata non generano uscite (residui mai toccati eliminati) e le righe `YYYY-MM-rN` generano la loro uscita; CE competenza su `substr(periodo,1,7)` (controlloGestione 2.23). Testato su copia DB: cambia solo Abaco.
- `banca_router.get_cross_ref`: niente più `limit=500` di default — la Riconciliazione nascondeva 1.212 movimenti su 1.712 (227 da riconciliare) (flussiCassa 1.22).

**Dati**
- Caricati estratti carta giu–set 2026 (tutti quadrano), match B coi 4 addebiti CARTIMPRONTA.
- Abaco 5155/rateizzazione: rate 1–6 collegate (5 carta + CC 08/01 241,16), rate 7–10 + piano 5155 r1 segnate «paga con carta» 02/10 (ricevute salvate in OneDrive `01-Amministrazione/06-Tasse-Fiscale/rateizzazioni/abaco/`). Da chiudere con l'estratto di ottobre.
- Riconciliazione: 7 Amazon/Leroy/Aruba collegati, 3 Bugan/Coffee Lab, Sector Alarm 473,36 in 3 tranche carta, Aruba 1,22 riordinati (addebito inizio mese ↔ fattura fine mese), scollegato Amazon 24/03 → fattura 2025 (rimessa PAGATO_MANUALE), Risto Team 1391/A scambio RiBa 02/03 ↔ 31/03, piani Risto 463/V-1383/A-1391/A-896/V rinumerati (rata di febbraio mancante). Il Post 2024-25: data pagamento = 12 del mese.

- Mig 179 (DA PUSHARE): PAGATO_MANUALE senza movimento con data documento < primo movimento CC → PAGATO + nota «[Chiusa: storico anteriore agli estratti bancari in TRGB]». Nessuna colonna (Marco: «chiuse come la banca, senza un altro flag»). Copia DB: 1.236 chiuse, restano 73. Metro fuori rateizzazione (18) → PAGATO_MANUALE prima, quindi chiuse anche loro; BLC/FZ/Lara → VERIFICARE (non toccate dalla 179).

**Aperto**
- Pregis: mail mastrino inviata 02/10 da marco@tregobbi.it a info@pregis.it (85 fatture aperte 2024-25, 17.321 €).
- Risto Team: RiBa 30/04 1.266,56 non collegata (ipotesi acconto 911/V) — Marco chiede il mastrino; uscita doppia 896/V marzo 2026 (378,20, PAGATO_MANUALE) da eliminare a mano (non esiste endpoint delete uscita).
- Fatture mancanti: Amazon 20,48 (marzo ×2), Il Post mar–ago 2026, Aruba settembre.
- `create_link`/`riconcilia_uscita` non annotano la commissione sui pagamenti dal conto (solo il match carta lo fa).

## SESSIONE 2026-10-02 (sera) — Scheda articolo su una pagina sola `[core]`

Marco: «senza cliccare su Modifica quei dati mostriamoli tutti su un'unica pagina a scorrimento verticale: prima la quantità, i pulsanti per i movimenti, i dettagli dell'articolo, e sotto i movimenti». Fatto in `CucinaMobile.jsx` v1.5: lo sheet `mod` diventa una card «Dettagli» inline (stessi campi), bozza re-inizializzata dall'articolo a ogni load, `modCambiato` mostra Salva/Annulla. «Dove si trova» e «Lotti» restano subito sotto i gesti (sono la quantità spezzata per posto), prima dei dettagli. Bottone ✏️ Modifica rimosso. Babel ok. Da guardare dall'iPhone dopo il push.

## SESSIONE 2026-10-02 (pomeriggio) — «Failed to fetch» salvando le temperature `[core]`

Marco: «al momento di salvare mi da Failed to fetch». Riprodotto dal browser con una scrittura reale (`POST /tasks/execution/item/38/check` stato SKIPPED → «Failed to fetch», cioè 500 senza header CORS; con stato invalido invece 400 regolare). Causa: `_check_instance_visibility` (tasks_router, Phase A.3) legge `COALESCE(i.reparto, t.reparto)` ma `checklist_instance` in produzione NON ha la colonna `reparto` (mig 085): il `tasks.sqlite3` vivo è quello ricreato da `init_tasks_db()` a maggio (S60-INC1), stesso drift già visto per `livello_cucina` (mig 155). Quindi **ogni** check/completa/salta checklist andava in 500, non solo il gate. Le istanze si creavano perché lo scheduler controlla la colonna prima di usarla.

Fix in `app/models/tasks_db.py` v1.4: `HEAL_COLUMNS` + `checklist_instance.reparto`, `task_singolo.reparto` (TEXT nullable, non NOT NULL DEFAULT: v. feedback SQLite) e `checklist_item.ubicazione_id`; CREATE allineati; backfill `reparto` dal template (istanze) / 'cucina' (task). Gira all'import di `tasks_router` (= a ogni restart). Provato sulla copia locale: colonne aggiunte, 62 istanze → 'cucina', query della guardia ok, integrity_check ok. Nessuna migrazione nuova (init difensivo = pattern v1.3).

Da verificare dopo il push: salvataggio temperature dal gate; la spunta nel tab Oggi.

## SESSIONE 2026-10-02 — Il pallino segue la quantità; ripiani dei frigoriferi `[core]`

Marco: «Frigo 1 ha 6 ripiani, Frigo 2 ha 4, Frigo 3 ha 6» → i Frigorifero 1/2/3 (id 6/7/8, creati da lui il 28/09, 4 ripiani, soglie 0,5–6 °C) esistevano già: aggiunti via app i ripiani 5 e 6 a id 6 e 8. I posti `[DEMO] Frigo carne/latticini` non risultano più attivi; resta `[DEMO] Dispensa secco`.

Poi: «come funziona il semaforo negli articoli movimentati?» → era scollegato dalla quantità (difetto). Deciso: su MOVIMENTI il colore lo decide il numero.
- `services/cucina_scorte_service.py`: nuova `riallinea_semaforo()` (regole in `modulo_scorte_cucina.md` §3.0-bis); chiamata a fine `chiudi_ripiano`.
- `routers/cucina_scorte_router.py`: riallinea dopo `post_movimento` (TRASFERIMENTO a gambe finite), `delete_movimento`, `update_articolo`; `patch_semaforo` → 409 su MOVIMENTI.
- `CucinaMobile.jsx` v1.3: `CorreggiSheet` estratto e condiviso (scheda + giro, tasto «finito»); nel giro il tocco sul pallino di un articolo MOVIMENTI apre la correzione; ✏️ Modifica ha la scorta minima.
- Provato su copia DB: 4→2 con minima 3 = giallo, →0 = rosso + riga spesa, carico 5 = verde.
- `versions.jsx` 1.4 → **1.5**, changelog, doc §3.0-bis.

**Temperature («la temperatura com'è la segnalo?»).** Non c'era modo: 0 voci TEMPERATURA in `tasks.sqlite3` (v. TASKS-1) e nessun aggancio item→frigo. Marco: «il primo che apre quel tab deve inserire la temperatura, solo admin super admin e chef hanno tastino ignora». Fatto (interpretato: il gate copre tutta la Cucina iPhone, qualunque tab si apra per primo):
- `schemas/tasks_schema.py` + `routers/tasks_router.py`: `ubicazione_id` in `ChecklistItemIn/Out` e in `_insert_items`; `TemplateEditor.jsx` lo conserva in load/save.
- `services/haccp_letture.py`: `temperature_oggi()` (sola lettura), `salta_temperature()` (scrive SALTATA con nome e motivo).
- `routers/cucina_ubicazioni_router.py`: `GET /temperature/oggi` e `POST /temperature/oggi/ignora` (verifica_ruoli admin/chef), dichiarati prima di `/{ubicazione_id}`.
- `CucinaMobile.jsx` v1.4: `TemperatureGate` a tutto schermo, segno «−» precompilato dove soglia max ≤ 0, FAIL se fuori soglia + banner, completa l'istanza; «Ignora per oggi» solo se `puo_ignorare`.
- Dopo il push (dati, dall'app): template GIORNALIERA cucina «Temperature frigo e congelatori», voci Frigorifero 1-3 (0,5/6) e Congelatore 1-2 (−25/−18) con `ubicazione_id` 6,7,8,4,5; `POST /tasks/agenda/genera` per oggi.

## SESSIONE 2026-10-01 — Formaggi del giorno: francesi + orobici, ordine di servizio, alternative, link ingrediente `[core]` + `[locale:tregobbi]`

Marco ha mandato 18 formaggi (7 francesi Real Group, listino set. 2026; 11 orobici comprati di persona) con racconto, gusto, ruolo base/alternativa e ordine di servizio, più 4 composizioni di tagliere. Decisioni: **gusto** in coda a `descrizione`; **tipologia → categoria** (nuove Crosta fiorita / Crosta lavata / Semistagionati, create via API); **ruolo/posizione** con migrazione; **costi** non sul formaggio ma tramite **link a un ingrediente** Food cost, da creare all'arrivo della fattura; **taglieri** solo come nota (`docs/modulo_selezioni_giorno.md` §5-bis).

### Codice `[core]`
- `app/migrations/177_formaggi_posizione_ruolo_ingrediente.py`: `posizione`, `ruolo`, `alternativa_di_id`, `ingredient_id` su `formaggi_tagli` (nullable, backfill `ruolo='base'`, indici con check su sqlite_master).
- `app/routers/scelta_formaggi_router.py` v1.2: nuovi campi in In/Out; INSERT/UPDATE costruiti sulle colonne presenti (`_colonne()`, rimosso `_has_paese_column` ormai inutilizzato); validazioni alternativa (422) e delete di un base con alternative (409); `PUT` tocca i campi mig 177 solo se inviati; lista ordinata per posizione → base → nome; `costo_corrente` da `services/prezzi_ingredienti` solo per admin/chef.
- `frontend/src/pages/selezioni/zonaConfig.js` + `ZonaPanel.jsx`: flag `ordineServizio` / `linkIngrediente`; form con posizione, ruolo, «Sostituisce», IngredientPicker (riusato da Ricette) + Scollega; tabella con numero di posizione, alternative rientrate, «🔗 ingrediente · €/kg». Errori del backend mostrati nel toast.
- `versions.jsx` selezioni 1.1 → **1.2**.

### Dati `[locale:tregobbi]`
- `locali/tregobbi/seeds/formaggi_set_2026.json` (i dati di Marco, tali e quali) + `tools/import_formaggi_set2026.py` (solo API, idempotente, match per nome senza accenti/DOP/AOP: Taleggio→Taleggio DOP, Strachitunt→Strachitunt DOP). Base in carta, alternative in archivio. Bagoss/Fontina/Formagella/Pecorino di Pienza **eliminati** (decisione Marco «i vecchi puoi toglierli»), via `DELETE /formaggi/{id}` con elenco esplicito per nome (`DA_TOGLIERE`).

### Verifica
Su copia del DB (non committata, `claude/`): mig 177 applicata due volte, integrity ok; backend vero (router formaggi via TestClient): prova → esecuzione → rilancio a 0 modifiche; 13 in carta (7 FR + 6 IT), 5 alternative in archivio, 4 vecchi eliminati (18 righe totali); validazioni 422/409 ok, sala non vede costi e riceve 403 su POST, link ingrediente restituisce €/kg. JSX: babel parse ok.

### Esito
Pushato e import applicato in produzione il 2026-10-01 (prova → `--vai` → rilancio a «invariati 18»). La migrazione 177 era già live (in prova `ruolo` del Taleggio risultava già `base`).

### Da fare (storico)
1. Ok di Marco sull'elenco → /guardiano → `./push.sh "[mixed] Formaggi: ordine di servizio, alternative e link ingrediente (selezioni 1.2, mig 177) + import formaggi set. 2026"`.
2. Dopo il push: `python3 tools/import_formaggi_set2026.py --url https://trgb.tregobbi.it --utente <admin>` (prova), poi con `--vai`. Aprire /selezioni/formaggi.
3. All'arrivo della fattura Real Group: creare/abbinare gli ingredienti e collegarli dal form. Orobici: prezzo e fornitore da Marco.

## SESSIONE 2026-10-01 — Congelatori: sposta, date e scadenze, aggiungi dal telefono `[core]`

Marco ha scelto 1 (sposta), 2 (date e scadenze), 4 (aggiungi dal telefono). Decisioni: scadenza proposta **180 gg**; i 59 articoli dei congelatori passano a **MOVIMENTI** (lo fa Claude via app dopo il push, perché `famiglia_freschezza=CONGELATO` è valida solo col nuovo backend).

### Backend
- `models/cucina_scorte_db.py`: `CONFIG_DEFAULT` + `scadenza_congelato_gg`=180, `freschezza_congelato_gg`=60, `scadenza_avviso_gg`=5; `FAMIGLIE_FRESCHEZZA` + `CONGELATO`.
- `services/cucina_scorte_service.py`: `soglia_freschezza` gestisce CONGELATO; nuove `crea_lotto`, `consuma_lotti` (FIFO per scadenza, poi arrivo), `trasferisci` (due TRASFERIMENTO legati via ref_id, controllo disponibilità, lotti spostati/divisi); `annulla_movimento` annulla anche la gamba gemella; `alert_scorte` legge la soglia da config ed esclude lotti a residuo 0.
- `routers/cucina_scorte_router.py`: `MovimentoIn` + `data_lotto`, `data_scadenza`; `post_movimento` gestisce TRASFERIMENTO, crea lotto sul CARICO con date, consuma lotti sui delta negativi; `POST /articoli/` e `POST /dotazione/` aperti alla brigata.
- `routers/cucina_ubicazioni_router.py`: `_dotazione_ripiano` aggiunge `prossima_scadenza` e `giorni_scadenza` per riga.
- Provato su copia del DB (non committata): carico+lotti, consumo FIFO, trasferimento con split del lotto, undo a due gambe, rifiuto oltre disponibilità, alert.

### Frontend — `CucinaMobile.jsx` v1.2
Helper date (`oggiIso`, `piuGiorni`, `fmtData`), `useScorteConfig` (una chiamata per sessione), `CampiData`. Scheda: bottone ↔ Sposta + sheet (da / quanti / posto → ripiano), carico con date, lotti «dentro dal · scade». Giro: «＋ Aggiungi» per ripiano → `AggiungiSheet` (ricerca debounce sugli esistenti, esclude [DEMO], «＋ Nuovo», UM/confezione, quantità, date). Righe con scadenza più vicina. Verifica: babel parse + traverse ok.

`versions.jsx` cucinaScorte 1.3 → **1.4** · `docs/modulo_scorte_cucina.md` §9-quinquies.

### Dopo il push (`88b18905`, 01/10)
1. ✅ FATTO 01/10 da Claude via app (sessione di Marco): 59/59 articoli dei congelatori 4 e 5 → regime MOVIMENTI + famiglia CONGELATO. Config live verificata (scadenza_congelato_gg 180, freschezza_congelato_gg 60, scadenza_avviso_gg 5). Visto da mobile: giro con «＋ Aggiungi» per ripiano, scheda con Scarico/Carico/Scarto/Sposta, Carico con «congelato il 01/10/2026 · scade il 30/03/2027»
2. Marco dall'iPhone: Congelatore 1 → ＋ Aggiungi su un ripiano con quantità; scheda di un articolo → Carico (date proposte), Sposta su Congelatore 2, Scarico.

## SESSIONE 2026-09-28 — Scorte cucina: i congelatori veri e le correzioni dal telefono `[core]`

Marco: «come siamo messi sulla gestione dei frigo della cucina?» → stato: S1+S2 live, solo dati `[DEMO]`, nessun item HACCP agganciato a un frigo. Poi: «ti carico due freezer» (PDF inventario cartaceo, 2 congelatori × 6 livelli) → «mettimeli dentro».

### Dati caricati in produzione (dall'app, non da codice)
Dal browser integrato con la sessione di Marco, via gli stessi endpoint del pannello Frigoriferi: `POST /cucina/ubicazioni/` × 2 (**Congelatore 1** id 4, **Congelatore 2** id 5, tipo FREEZER, −25/−18, 6 ripiani: 10-15 e 16-21) + `POST /cucina/scorte/dotazione/testo` per ripiano, prima anteprima (tutto NUOVO, zero SIMILE) poi conferma. 59 articoli creati (granita al limone condivisa tra i due), tutti a regime SEMAFORO, UM PZ salvo dove il foglio diceva kg/confezioni. Da sistemare a mano: «Verdure per risotto 200» e «Acqua di vongole 156» (unità incerta), «Paglia», «Ruby», «Cocco» (nomi da precisare).

### Decisioni di Marco
- Prima le **quantità**, poi le date (lotti/FIFO = S4).
- «Le quantità e le modifiche le fanno **tutti**».
- Preparazioni a **pezzi + confezione**, non a peso.

### Cosa è cambiato nel codice
- **`app/routers/cucina_scorte_router.py`** — `update_articolo`: tolto `verifica_ruoli(GESTIONE)`, basta la guardia di router (admin/chef/sous_chef/commis). Se il payload tocca `attivo` torna la verifica GESTIONE.
- **`frontend/src/pages/cucina/CucinaMobile.jsx` v1.1** — `SchedaArticolo`: bottone ✏️ Modifica → sheet (nome, UM a pill dalla lista chiusa, confezione, regime con spiegazione, natura); righe di «Dove si trova» toccabili → sheet «Quanti ce ne sono?» → `POST /movimenti/` `RETTIFICA` con `qta` = delta e `qta_precedente` esplicita. `apriArticolo(aid, da)` passa `{path,label}` in `location.state`: dal frigo si torna al frigo.
- `versions.jsx` cucinaScorte 1.2 → **1.3** · `docs/modulo_scorte_cucina.md` (§7 permessi, nuovo §9-quater) · `docs/changelog.md`.

Nessuna migrazione, nessun build. Verifica: `@babel/parser` + `@babel/traverse` su CucinaMobile.jsx (0 identificatori irrisolti), `ast.parse` sul router.

### Fix menu moduli su iPhone (`frontend/src/components/Header.jsx`) `[core]`
Marco: «sull'iPhone il menu sopra, quello a discesa verticale, è inutilizzabile perché non si vede». Causa: l'autofocus sulla ricerca partiva anche su touch → tastiera iOS sopra la lista + zoom automatico di Safari (input a 14px, sotto la soglia dei 16px). Fix: autofocus solo con `(hover: hover) and (pointer: fine)`; input `text-base sm:text-sm`; su mobile il dropdown si ancora all'header sticky (`left-3 right-3`, niente translate), da `sm` in su resta centrato sul pulsante a 380px; `overscroll-contain` sulla lista. Non riprodotto nel browser (sessione scaduta): verificare dall'iPhone dopo il push, anche su una pagina diversa da Cucina.

### Menu di sezione su iPhone — mattone `<ModuleNav>` (M.I) `[core]`
Marco: «anche alcuni menu orizzontali non funzionano molto bene… far vedere solo alcune cose sull'iPhone?». Deciso: (1) un solo componente al posto di 11 copie, (2) poi etichetta telefono sì/no per voce. Fatto il punto 1.
- **Nuovo** `frontend/src/components/ui/ModuleNav.jsx` (+ export in `index.js`): desktop = markup identico alle vecchie Nav + `overflow-x-auto` sulla fila; `<sm` = titolo + pulsante «icona voce attuale ▾» (44pt) → bottom sheet z-[110] con tutte le voci, pallino ambra se un badge sta su un'altra voce, gruppo «Meglio dal computer» per `mobile:false` (nessuna voce marcata ancora), Home TRGB, Chiudi. Stile sheet ripreso da `tasks/Nav.jsx`.
- **Convertite** (solo il `return`, TABS/filtri ruolo/isActive invariati): FattureNav, VenditeNav, BancaNav, FlussiCassaNav, ClientiNav (badge diff import passato come `badge`), ControlloGestioneNav, DipendentiNav, PrenotazioniNav, RicetteNav, StatisticheNav (voci `soon`), ViniNav. `tasks/Nav.jsx` NON toccata. Copia pre-modifica fuori repo.
- `docs/architettura_mattoni.md` §M.I aggiornato.
- Verifica: `@babel/parser`+`@babel/traverse` su tutte le 12 Nav + ModuleNav, 0 identificatori irrisolti. Non visto nel browser (login scaduto): dopo il push aprire da iPhone Vini, Dipendenti, Clienti (badge) e Statistiche (voci «prossimamente»); da computer controllare che la fila sia uguale a prima.
- **Punto 2 aperto:** compilare con Marco la lista voce per voce `mobile: false` (proposta: CG, fatture, banca, anagrafiche, impostazioni, statistiche → computer).

### Voce «📱 Cucina iPhone» nel menu di Gestione Cucina
Marco (dopo il push `3a0f8279`): «nel menu da iPhone "gestione cucina" non vedo la cucina iphone». La sotto-app era raggiungibile solo dal menu moduli in alto (`modulesMenu.js`). Aggiunta la tab `cucina-mobile` → `/cucina/mobile` in `RicetteNav.jsx`, subito dopo «Cucina», come «Cantina mobile» in ViniNav.

### Prossimi passi (ordine concordato)
1. Dopo il push: Marco sistema i congelatori dal telefono.
2. Gesto «sposta su un altro ripiano» (`TRASFERIMENTO` c'è già nel backend).
3. Stessa modifica nel pannello al computer (righe del ripiano in `CucinaFrigoriferiPanel`).
4. S4 lotti: data di congelamento + scadenza per le preparazioni di casa.
5. Agganciare le voci temperatura HACCP ai congelatori (`checklist_item.ubicazione_id`).
6. Rimuovere il seed `[DEMO]` quando ci sono anche i frigo veri.

## SESSIONE 2026-09-27 — Ordini fornitori vini: la riga ha le stesse info della dashboard `[core]`

Marco: «ordini ai fornitori vini: mi mancano delle info per farlo funzionare meglio.. la dashboard mi porta all'ordine, ma la dashboard è più completa.. posso flaggare il "Non riordino"; ho miglior visualizzazione sulle vendite (ultima vendita etc), vedo meglio le disponibilità».

Chiarito con Marco: «disponibilità» = giacenza + copertura più in vista; flag sulla riga solo ⛔ Non ricomprare e 🗓️ Annata esaurita (Da ordinare/Ordinato li fa il carrello).

### Cosa è cambiato
- **`frontend/src/pages/vini/RiordinoBadges.jsx`** (nuovo): `GiacenzaChip`, `RitmoVenditaBadge`, `UltimoAcquistoBadge`, estratti dal `VinoRow` della dashboard. Li usano DashboardVini e OrdiniVini — niente doppioni.
- **OrdiniVini v1.2** — `RigaDaOrdinare` a tre righe: vino + giacenza/copertura grande + annata nuova + segnali; produttore + listino inline; ritmo per esteso con «venduto/finito Xgg fa», «comprato X mesi fa» (qualunque annata), flag ⛔/🗓️. Il flag fa PATCH `STATO_RIORDINO` e, se il vino era nel carrello, toglie la riga dalla bozza (id preso da `GET /vini/ordini/{bozza.id}`, la lista non porta le righe). «Messi da parte»: data ultima vendita + ↩︎ ripristina (STATO_RIORDINO → null). Pulsante nuova annata ora 🗓️➕.
- **DashboardVini** — stessi badge via componente; unico cambio visibile: «finito Xgg fa» solo se la giacenza è 0, altrimenti «venduto Xgg fa» (prima diceva «Finito» anche ai vini in esaurimento).

Backend invariato: `da-ordinare` restituiva già `ultima_vendita`, `ultimo_acquisto`, `ritmo_vendita`, `copertura_giorni`.

### File toccati
`frontend/src/pages/vini/RiordinoBadges.jsx` (nuovo) · `frontend/src/pages/vini/OrdiniVini.jsx` · `frontend/src/pages/vini/DashboardVini.jsx` · `frontend/src/config/versions.jsx` (vini 3.90 → **3.91**) · `docs/modulo_vini_ordini.md` (§ 2-quinquies).

Nessuna migrazione, nessun build. Verifica: `@babel/parser` + `@babel/traverse` sui 3 file, nessun identificatore irrisolto.

### Da fare dopo il push
`/vini/ordini` → un fornitore con vini da ordinare: controllare le tre righe, poi ⛔ su un vino nel carrello (deve sparire da lista e carrello, comparire in «Messi da parte») e ↩︎ ripristina. Dashboard Vini → alert espanso: badge identici a prima.

---

## SESSIONE 2026-09-20 — Vendite: rigenerare il tempo di apertura di una bottiglia in mescita `[core]`

Marco: « sezione vini, zona vendite, aggiungi un pulsanino per "rigenerare" il tempo di apertura della bottiglia, visibile solo x Admin/Superadmin ».

### Il problema
`DATA_APERTURA` (mig 121) si scrive da sola quando `BOTTIGLIA_APERTA` va a 1 e torna NULL alla chiusura — e nient'altro la tocca. Se la data non corrisponde alla realtà (bottiglia finita e sostituita con una nuova dello stesso vino, apertura registrata il giorno dopo, mescita riattivata su un residuo vecchio) la riga resta rossa «aperta da 4g» con dentro un vino stappato ieri, e l'unico modo di rimetterla a posto era spegnere e riaccendere la mescita — che però sporca lo storico con una coppia di eventi finti.

### La feature
Backend, `vini_magazzino_router.py`: `POST /{vino_id}/bottiglia-aperta/rigenera`, guardia `richiede_ruoli("admin")` (superadmin implicito). 404 se il vino non esiste, **409 se la bottiglia non è in mescita** (non c'è nessun timer da rigenerare). Scrive solo `DATA_APERTURA = adesso` via `db.update_vino(..., origine="CALICI-RESET")` — giacenze, prezzi e `BOTTIGLIA_APERTA` non si toccano — e registra un MODIFICA `[CALICI-RESET]` con l'età che la bottiglia aveva prima («era aperta da 52h»), così il reset resta leggibile nei movimenti del vino.

Frontend, `CaliciDisponibiliCard.jsx` (v1.2): pulsante **↻** accanto alla ✕, con `window.confirm` che ricorda l'età attuale. Doppio cancello: prop `showResetTimer` (la passa **solo** `ViniVendite`, quindi in Dashboard Sala non compare) **e** ruolo admin/superadmin via il nuovo helper `isViniTimerAdminRole` in `utils/authHelpers.js`.

### Perché admin e non `is_vini_manager`
Aprire e chiudere una bottiglia è un'azione di servizio e la fa anche la sala; riscrivere la data di apertura è un'altra cosa — è il dato su cui si basa l'alert «aperta da troppo», quindi rigenerarlo significa silenziare un allarme. Lato FE serviva un helper nuovo: `isViniManagerRole` include il sommelier, che il backend qui esclude → bottone visibile e 403 al click (l'anti-pattern già documentato in `authHelpers.js`).

### File toccati
`app/routers/vini_magazzino_router.py` · `frontend/src/components/widgets/CaliciDisponibiliCard.jsx` · `frontend/src/pages/vini/ViniVendite.jsx` · `frontend/src/utils/authHelpers.js` · `frontend/src/config/versions.jsx` (vini 3.89 → **3.90**) · `docs/modulo_vini.md` (§ endpoint, § permessi, § toggle mescita).

Nessuna migrazione. Nessun build (il frontend lo serve Vite). Verifica: `py_compile` sul router OK, `@babel/parser` sui 4 file frontend OK.

### Da fare dopo il push
`/vini/vendite` → card «Calici disponibili» → ↻ su una bottiglia in zona rossa: deve tornare verde «aperta da <1h». Poi aprire la scheda di quel vino → Movimenti e verificare la riga `[CALICI-RESET]`. Con un utente sala/sommelier il pulsante non deve comparire.

---

## SESSIONE 2026-09-18 — Intermittenti: riepilogo mese «lavorato ↔ comunicato» `[core]`

Marco: « a fine mese quando lo studio mi dirà in quali giorni ho fatto le chiamate? tu riesci a darmi una lista per dipendente? ».

### Contesto (lavoro sui dati, prima del codice)
Assunzione di **Nicoli Paolo** (intermittente 02/09→31/12/2026, liv. 4 cameriere) inserita in anagrafica: CF, indirizzo, flag `intermittente`, codice comunicazione `1000026217805616`, contratto nelle note (il modulo non ha una scheda contratto: `dipendenti_contratti` esiste nel DB ma senza endpoint né UI). Aggiornati i codici comunicazione degli altri 4 intermittenti con gli ultimi UNILAV (proroghe al 30/09/2026, trasmesse il 30/06): Lentini `1000026217067372`, Albuquerque `1000026217067530`, Gamuvka `1000026217068505`, Vasilevskaya `1000026217068610`. I 3 PDF che mancavano sono stati archiviati in OneDrive `03-Dipendenti/06-Dipendenti-Attivi/`.

**Il modulo Intermittenti è stato usato per la prima volta in produzione**: canale email collaudato (email di prova ricevuta) e primo invio reale il 17/09 alle 23:53 — 1 modulo, 8 giornate dal 18 al 27/09, registro riga 1, esito INVIATA, hash allegato `8ee011dc…fd5deffd5`.

### La feature
Backend, `uni_intermittenti_service.py`:
- `_giorni_comunicati()` diventa `_mappa_comunicati()` e ritorna **quale** invio copre ogni giornata (`comunicazione_id`, `inviata_at`) invece di un semplice sì/no; `_giorni_comunicati()` resta come wrapper di una riga, quindi `chiamate_da_comunicare()` non cambia comportamento. Unica fonte di verità per la regola «un ANNULLAMENTO riapre la giornata».
- nuova `riepilogo_mese(anno, mese)`: giornate lavorate degli intermittenti nel mese (solo turni `CONFERMATO`, doppio turno = una giornata) incrociate con la mappa. A differenza della preview d'invio **non** scarta le giornate passate (qui sono il dato, non un'anomalia) e include chi è stato disattivato dopo aver lavorato quel mese.

Router: `GET /intermittenti/riepilogo/?anno=&mese=`, admin via M.G (`_require_admin`), trailing slash come gli altri endpoint root.

Frontend, `Intermittenti.jsx` (terza tab **Riepilogo mese**): selettore mese, tabella per dipendente (giornate / comunicate / scoperte), espansione con i chip giorno per giorno verdi o rossi (tooltip: numero invio e data), banner rosso se ci sono giornate scoperte, export **CSV** con `;` e BOM per Excel italiano — una riga per giornata, da allegare all'email del consulente.

### Verifica
`riepilogo_mese(2026, 9)` lanciato sulla copia locale del DB: 42 giornate, ripartizione per dipendente coerente con quella letta dall'API turni live (Gamuvka 17, Vasilevskaya 15, Lentini 7, Albuquerque 3; Nicoli manca solo perché la copia locale è del 12/09, prima del flag). `comunicate = 0` sulla copia locale è corretto: l'invio è di stanotte, sul VPS saranno 8. JSX compilato con esbuild: nessun errore.

### Da fare dopo il push
Dipendenti → Intermittenti → **Riepilogo mese** su settembre: le 8 giornate comunicate ieri devono risultare verdi, tutte le altre rosse. Scaricare il CSV e verificare che Excel lo apra in colonne.

### Aperto
- Campo **«copia a»** sull'invio (`uni_cc` + Impostazioni + passaggio a `email_service.invia_email(cc=...)`, che già lo supporta): Marco lo ha chiesto, non è stato fatto in questa sessione.
- **Le 4 proroghe scadono il 30/09/2026.**
- Da chiarire con lo studio Zamblera chi manda le chiamate, ora che il gestionale ne manda davvero.

---

## SESSIONE 2026-09-12 — Spese fisse: la data della rata si cambia anche dallo Storico `[core]`

Marco: « spesa fissa (affitto) mi è rimasta indietro una rata di un mese, ma non riesco a cambiare la data ».

### Diagnosi
La scadenza di una singola uscita era riprogrammabile **solo** dal modale «Piano». Per l'affitto Marco apre lo «Storico», che è il modale naturale per le spese ricorrenti senza rateizzazione — e lì la colonna Scadenza era testo in sola lettura. Gli altri due percorsi sono vicoli ciechi per costruzione:
- **«Modifica»** sulla spesa fissa cambia `giorno_scadenza`/`data_inizio`, ma `update_spesa_fissa` propaga alle uscite già generate **solo** per `UNA_TANTUM` (per le ricorrenti la `data_inizio` è l'inizio del piano, non la scadenza della rata). Quindi «non succede niente».
- Dallo **Scadenzario**, una uscita `SPESA_FISSA` non apre il modale scadenza: `apriDettaglio` la rimbalza su `/controllo-gestione/spese-fisse?highlight=...` (caso 3). Il modale data è riservato a STIPENDIO/ALTRO/fatture orfane.

Dati (copia locale del DB, 10/09): `cg_spese_fisse` #1 *Ristorante — Via Broseta 20/C*, mensile giorno 20. Rate 2026-02→2026-06 PAGATO, **2026-01 SCADUTO con `importo_pagato = 0`** — è la rata «indietro di un mese». Aperte anche 2026-07 e 2026-08, su entrambi gli affitti (#1 e #2).

### Fix (controlloGestione 2.21 → 2.22, solo frontend)
`ControlloGestioneSpeseFisse.jsx`:
- Nel modale Storico la colonna **Scadenza è un `input type="date"`** per le rate aperte; il salvataggio parte `onChange` (con guardia sul formato: l'input date emette valori parziali mentre si digita) e chiama `PUT /uscite/{id}/scadenza`, lo **stesso** endpoint del Piano — quindi logica G.7 già rodata: `data_scadenza_originale` tracciata, stato → `SPOSTATO`, ripristino disponibile. `periodo_riferimento` non cambia: la competenza nel Conto Economico resta sul mese originale, si sposta solo la scadenza di cassa.
- Editabile solo se `!isChiuso(stato) && stato !== "PARZIALE"` — stessa regola del Piano. Il backend rifiuta comunque le `PAGATO` («già riconciliata con banca»). Per riaprire una rata chiusa resta il percorso «riapri rata» del Piano.
- Aggiunta colonna **Stato** allo Storico (prima si vedeva solo la riconciliazione bancaria, non lo stato di pagamento: impossibile capire perché una riga non fosse editabile).
- `statoBadge` non conosceva `SPOSTATO`/`VERIFICARE`/`RATEIZZATO` e li mostrava come testo grezzo in grigio, anche nel Piano. Aggiunti, con la palette di `ControlloGestioneUscite.STATO_STYLE` (SPOSTATO = fuchsia).

### Verifica
`@babel/parser` + `@babel/traverse` sul file: parse OK, nessun identificatore non risolto oltre ai global del browser (`Error`, `FileReader`, `URL`, `FormData`). Nessun backend toccato, nessuna migrazione, nessun build (Vite).

### Da fare dopo il push
Controllo Gestione → Spese Fisse → **Storico** sull'affitto Broseta 20/C: cambiare la data della rata 2026-01, verificare che diventi «Spostato» e che compaia con la nuova data nello Scadenzario.

---

## SESSIONE 2026-09-10 (ter) — Bottiglia fantasma in matrice: invariante `QTA_LOC3 ≡ celle` `[core]`

Marco (screenshot #607 Toscana 50 e 50): «questa bottiglia non riesco a toglierla». Posti 0/0/0, «Matrice — 0 bottiglie», totale 1.

### Diagnosi (DB locale, copia del 10/09 11:56)
- #607: `QTA_LOC3=1`, `LOCAZIONE_3='(8,3)'`, **zero righe in `matrice_celle`** (la cella riga 3/colonna 8 è libera; la (3,8) nel senso riga 8/col 3 è del #619). VENDITA del 16/05 21:52 (paolo, 158 €) registrata ma riga mai scalata: `UPDATED_AT` fermo al 14/05, come altre 680 righe.
- Causa storica: **mig 134** (riallineo post-cutover 19/05) salta di proposito i vini con `LOCAZIONE_3` in formato matrice («Marco sistemerà a mano») → mai fatto. Stessa origine: #675, #1237 (totale > posti), #731 (cella ancora occupata, totale 0). Marco li ha sistemati a mano il 10/09.
- Perché era *bloccata*: Modifica giacenze non manda loc3, la griglia non aveva celle da cliccare, RETTIFICA non tocca le locazioni (al primo ricalcolo la bottiglia tornava). Unica via: SCARICO 1 da «Matrice» nei Movimenti.
- Buchi strutturali trovati: movimenti loc3 senza celle (SchedaVino non mandava mai `celle_matrice`; CARICO su loc3 creava orfani), `delete_movimento` ripristinava `QTA_LOC3` per differenza, PATCH accettava `QTA_LOC3`, creazione/import Excel scrivevano `QTA_LOC3` senza celle, ViniVendite decideva la griglia dal testo di `LOCAZIONE_3`.

### Fix (vini 3.89)
- `vini_magazzino_db.py` v1.7: sezione «INVARIANTE MATRICE» — `_valida_celle_movimento_loc3`, `_sync_loc3_da_matrice` (non tocca il totale, non committa), `_prepara_loc3_creazione`, `verifica_coerenza_giacenze`, `riallinea_giacenza_vino`. Toccati `registra_movimento`, `delete_movimento` (entrambi i rami), `update_vino`, `create_vino`. `vini_anagrafiche_db.create_bottiglia` usa lo stesso helper.
- Router magazzino v1.6: `GET /{id}/coerenza-giacenza`, `POST /{id}/riallinea-giacenza` (guardia di router admin/sala/sommelier; il pulsante in UI solo ai manager).
- M.F: checker `vini_giacenze_incoerenti` (alert_engine v1.2) + label in alerts_router + hint in NotificheImpostazioni; **mig 176** seed `alert_config` (attivo, admin, anti-dup 24h).
- Frontend: SchedaVino v2.1 (scelta celle nei Movimenti, banner + Riallinea in Giacenze), MatricePicker v1.1 (`defaultExpanded`), ViniVendite v2.4 (griglia dalle celle vere).
- Non toccati di proposito: RETTIFICA resta assoluta/globale; CARICO senza locazione (arrivo ordini) resta ammesso → ora compare come «N bt senza posizione». Assegna/rimuovi cella da griglia non registra movimenti (comportamento storico). `matrice_recalc_all` itera ancora solo i vini con celle.

### Verifica
Script su copia del DB (`~/scratch/test.sqlite3` nella VM): #607 scarico diretto → 0/0/NULL e coerente; #619 vendita senza celle / celle ≠ qta / cella altrui → 3 errori attesi; vendita con cella giusta ok; carico senza celle / cella occupata / fuori griglia → errori, carico cella libera ok; delete vendita → «1 bt senza posizione», Riallinea → RETTIFICA 7→6 e coerente; PATCH con `QTA_LOC3=50` ignorato; `create_vino` con 2 bt senza celle → errore, con 2 celle libere → loc3=2. `py_compile` ok, 4 JSX parse ok con esbuild (container). Lint docs ok.

---

## SESSIONE 2026-09-10 (bis) — Tasto Cantina mobile in Home `[core]`

Marco: «nella home aggiungi il tasto cantina mobile».

- I tasti rapidi della Home non sono nel codice ma in `home_actions` (foodcost.db, per ruolo, configurabili da Impostazioni → Home per ruolo). Quindi: **mig 175** `175_home_action_cantina_mobile.py` che inserisce `cantina-mobile` → `/vini/cantina-mobile`.
- Ruoli: solo `superadmin/admin/sommelier/sala`, cioè chi ha `vini/magazzino` in `modules.json` (la route è protetta da quel sub). Chef/contabile/commis/viewer esclusi apposta — hanno già un «Cantina Vini» che per loro porta ad accesso negato, non ne ho aggiunto un secondo.
- Posizione dopo `cantina-vini`, shift di +1 sulle successive; in coda se manca; skip se la key esiste già (rispetta le personalizzazioni da UI, anche un tasto spento).
- Allineati `home_actions_defaults.py` (nuovo `VINI_ACTIONS_DEFAULTS` per admin/superadmin/sommelier, sala dopo Carta dei Vini) e `homeActionsFallback.js` (`VINI_FALLBACK`), così «Ripristina default» e il fallback a BE giù danno lo stesso risultato.
- Verifica: migrazione girata su copia del foodcost.db locale — 4 ruoli inseriti (admin/superadmin/sommelier in posizione 3, sala in 4), secondo giro tutto «già presente», `integrity_check` ok, chef invariato. `py_compile` e `@babel/parser` ok.
- Nota: dal 2026-08-02 non esiste build frontend (Vite servito direttamente) — la frase «lanciare npm run build» nelle note vecchie è sbagliata.

---

## SESSIONE 2026-09-10 — Cantina mobile: matrice in ordine (colonna, riga) `[core]`

Marco: nella matrice le etichette non sono in ordine, vanno ordinate per colonna e poi riga (primo numero = colonna, come su Excel).

- Convenzione verificata sul codice: `LOCAZIONE_3` è scritta come `(colonna,riga)` da `vini_magazzino_db` (ricalcolo con `ORDER BY colonna, riga`) e `MatricePicker` mostra `(${colonna},${riga})`. Confermata.
- `CantinaMobile.jsx`, `Finder.shelves`: il gruppo con `cat === "matrice"` ordina per la prima cella del vino (colonna, poi riga, poi descrizione come spareggio); vini senza celle parsabili in fondo, alfabetici. Gli altri gruppi restano alfabetici.
- Nuovi helper `celleMatrice()` (celle ordinate) e `celleLabel()` (max 3 celle a vista, poi «+N»); badge `.cm-sr-cella` davanti al nome nella riga.
- Verifica: parse JSX con `@babel/parser` OK, ordinamento provato su casi misti (multi-cella, colonna a due cifre, senza celle). `esbuild` in `node_modules` è il binario macOS, non gira nella VM.
- vini 3.87 → 3.88. Nessun backend, nessuna migrazione.

---

## SESSIONE 2026-09-08 (notte) — Regressione: i link nati a quota zero `[core]`

Marco, screenshot alla mano, poche ore dopo il deploy dei parziali: *«guarda dove lavare e balan?»*. Due bonifici del 30/06 con «⚡ Parziale: € 0,00 su € 174,22 — residuo € 174,22»: collegati e insieme vuoti.

### Cosa avevo sbagliato
In `create_link` avevo scritto il filtro delle rate da allocare come `stato NOT IN ('PAGATO','PAGATO_MANUALE')`. Letto ad alta voce suona corretto — "prendi quelle non ancora pagate" — ma `PAGATO_MANUALE` **è il caso normale** della riconciliazione: la fattura viene segnata pagata quando la si paga, e il movimento bancario arriva a confermare giorni dopo. Filtrandola via, `_alloca_su_uscite` riceveva una lista vuota, l'allocazione tornava `[]`, e `quota_link = sum([]) = 0` finiva dritto in `importo_applicato`.

Doppio effetto: il documento spariva dal conto del movimento (che restava a residuo pieno) e la fattura non era ricollegabile, perché il link esisteva già → 409 "Collegamento già esistente". Un vicolo cieco.

**La regola che mancava, ora scritta in `modulo_banca.md` §6:** in questo modulo lo *stato* dell'uscita dice cosa ha dichiarato l'utente, `banca_movimento_id` dice cosa ha visto la banca. Per decidere dove allocare vale il secondo.

### Fix
- `create_link`: criterio `banca_movimento_id IS NULL OR stato = 'PARZIALE'`.
- Guardia: se non c'è nulla da allocare, `importo_applicato` resta **NULL** (= vale il totale, come i link storici) invece di essere scritto a 0. Uno zero esplicito è peggio di un'assenza: dice "questo documento non conta".
- **Mig 174**: ripara i link già a zero (quota → NULL) e completa le uscite rimaste a metà — l'hook di stato le aveva portate a `PAGATO` ma senza `banca_movimento_id`, senza `importo_pagato` e senza data.

### Verifica
Bug riprodotto su copia del DB con la fixture esatta del caso di Marco (fattura `PAGATO_MANUALE` + movimento libero): prima → «coll 0,00 / res 1212,17 / non riconciliato», dopo la 174 → «coll 1212,17 / res 0,00 / riconciliato», uscita agganciata con data 30/06. Migrazione idempotente. Aggiunto il **caso 5c** allo smoke test (`claude/smoke_riconciliazione_parziale.py`) così non ci si ricasca: tutti gli altri casi restano verdi.

### Nota di metodo
Lo smoke test della sessione precedente copriva 8 scenari e nessuno partiva da una fattura `PAGATO_MANUALE` — cioè dallo stato in cui si trova la maggioranza delle fatture di Marco quando arriva l'estratto conto. I casi di prova erano tutti "puliti": fattura nuova, mai toccata. È lì che è passato il bug.

---

## SESSIONE 2026-09-08 (sera) — Bonifica dati: 3 riconciliazioni sbagliate + 65 entrate orfane `[core]`

Seguito diretto della sessione precedente: Marco ha pushato i parziali e ha chiesto di andare a fondo sulle due cose lasciate aperte. DB locali aggiornati dal push, quindi analisi sui dati veri.

### A — Le tre riconciliazioni sbagliate
La prova che regge tutto: **535,82 + 887,37 = 1.423,19**, esatto al centesimo. Il bonifico Bugan del 23/05 pagava le due arretrate (fatt. 14 e 20), non la fatt. 40 + una Coffee Lab da 88 € come risultava. La 40 è pagata dalla RiBa del 30/06 (mov 1683, orfano), coerente con tutta la serie Bugan (27→1464, 49→1716, 57→1824). E non esiste nessun altro movimento da 887,37 in archivio.

Effetto: **fattura 20 = debito fantasma di 887,37**, unica Bugan aperta; fattura 40 con data pagamento sbagliata di un mese.

Cercando lo stesso pattern su tutti i 1.278 movimenti (movimento libero il cui importo coincide con una fattura già collegata altrove, stesso fornitore nella descrizione) sono emersi altri due casi e **solo** due: **Tris Moka** con le RiBa sfasate di un mese (1092/020 marcata "pagata a mano", il suo addebito preso dalla 1388/020, l'addebito del 30/06 orfano) e **Amazon 8/04**, dove la fattura da 92,05 è finita sull'addebito da 94,81 (chiuso a mano per i 2,76) mentre accanto c'era quello da 92,04.

Tutto in `scripts/rettifica_riconciliazioni_2026_09_08.py`: dry-run di default, backup, **precondizioni verificate una per una** (se il DB non è nello stato atteso si ferma senza toccare nulla — testato: al secondo lancio si blocca da solo), transazione con `integrity_check` + `foreign_key_check` + residuo zero su ogni movimento toccato prima del commit.

Scelta presa in autonomia: la Coffee Lab da 88 € torna `PAGATO_MANUALE`, come le altre **30** fatture di quel fornitore (si paga al banco). Se salta fuori il movimento vero si ricollega da UI in due clic.

### B — Le 65 entrate POS orfane (mig 173)
Causa trovata: il 31/03/2026 alle **20:40** registrazione in blocco degli incassi POS di feb-mar; alle **21:15** la mig 046 cancella i movimenti duplicati da doppio import CSV, spostando `cg_uscite` e `banca_fatture_link` ma **non `cg_entrate`** — tabella nata il giorno prima (mig 044). La mig 058 imparerà a gestirle tre settimane dopo, troppo tardi.

Il caso era già stato visto il **2026-07-10** (audit FK) e lasciato lì. Quello che mancava era la verifica fatta ora: **tutte e 65 hanno una gemella valida** (stessa data, stesso importo, collegata al movimento sopravvissuto). Sono copie morte, non incassi persi. La migrazione cancella solo quelle con gemella; una senza gemella verrebbe conservata e segnalata a video.

`foreign_key_check` di `foodcost.db`: **65 → 0**. Marzo 2026 passa da 108 entrate POS (104.506 €, quasi doppio degli altri mesi) a 68 (64.653 €).

### Fix di codice collaterale
`banca_router`: il flag `parziale` sul link confrontava con `0.01` invece che con la tolleranza — l'addebito Amazon da 92,04 su fattura 92,05 sarebbe stato mostrato come pagamento parziale per un centesimo. Nessun bump di versione (`versions.jsx` era in mano a una sessione parallela sulla cucina).

### Come si esegue
1. `./push.sh` — la **mig 173 gira da sola** al boot del backend.
2. `ssh trgb` → `cd /home/marco/trgb/trgb/` → `python3 scripts/rettifica_riconciliazioni_2026_09_08.py` (dry-run) e poi `--apply`. Lo script **non** parte da solo ed è l'unico pezzo che va lanciato a mano.

### Terzo cantiere, aperto e non toccato
**36 uscite aperte da oltre 60 giorni dentro il periodo coperto dalla banca, per 30.529,63 €** (Orobica Pesca 8.255,07 · Marenzi 1.130+868+2.368 · Cazzaniga 1.252 · Malowine 1.442 · le rateizzazioni Abaco/Metro/Fondo Est · affitto gennaio 2.416,65). Alcune saranno debiti veri, altre potrebbero essere altri pagamenti mai riconciliati. Serve Marco per separarli: non è deducibile dai dati.

---

## SESSIONE 2026-09-08 — Pagamenti parziali in Riconciliazione `[core]`

Marco, guardando un movimento da −577,56 collegato a una fattura MGM da 417,06: *«è saltato qualcosa in riconciliazione oppure qualcosa hc enon ho capito.. ho riconciliato con una fattura ma doveva fare una parziale»*.

### Cosa c'era davvero sotto
Non era un bug isolato, erano tre cose sovrapposte:

1. **Il parziale non esisteva.** `create_link` scriveva `stato='PAGATO', importo_pagato = totale` senza mai confrontare l'importo del movimento con quello della fattura. Nessun punto del backend scriveva `PARZIALE`: lo stato era **visualizzabile** (badge, filtri CG) ma **non producibile**. Un bonifico più piccolo della fattura la dichiarava saldata, in silenzio.
2. **Il tab «Collegati» mentiva.** `isFullyLinked` includeva `match_uscite_count > 0`: bastava una `cg_uscite` agganciata per dichiarare il movimento riconciliato, importi o non importi. Il contatore in fondo alla pagina usava invece il residuo — per questo la stessa riga era «Collegata» sopra e «1 parziale» sotto.
3. **Lo «0» sotto Scollega** era `{m.riconciliazione_chiusa && (...)}` con lo 0 di SQLite: React stampa lo zero invece di non renderizzare.

### Cosa è stato fatto
- **Allocazione vera** (`_alloca_su_uscite` + `_totale_gia_allocato` in `banca_router`): ogni documento prende `min(quel che resta del movimento, quel che gli manca)`. Scoperto sotto tolleranza → `PAGATO`; sopra → `PARZIALE` con `importo_pagato` reale. L'hook `on_riconciliazione_added` viene **saltato** quando l'esito è parziale (forzava «pagato»).
- **`banca_fatture_link.importo_applicato`** (mig 172): la quota di quel movimento su quella fattura. La chiedeva `spec_riconciliazione.md` da aprile. Senza, due bonifici sulla stessa fattura risultano due pagamenti interi. NULL = link storico = totale pieno, quindi retrocompatibile.
- **Soglia configurabile** `carta_match_settings.tolerance_residuo_eur` (default 1,00 €), UI in Flussi di Cassa → Impostazioni → «Soglie riconciliazione». Prima l'1 € era hardcoded in tre punti diversi, FE e BE.
- **`is_riconciliato` calcolato dal backend** ed esposto in `/banca/cross-ref`: unica fonte di verità per il tab. Il FE tiene solo un fallback per backend più vecchi.
- **UI**: avviso ambra al momento del collegamento parziale, link mostrato come «€ 400 su € 500», nota «pagamento parziale» nel tab Collegati, badge rosso «sovra-collegato» quando i documenti valgono più del movimento (lì si toglie, non si aggiunge), contatore «N con pagamento parziale», `!!` sui due zeri fantasma.
- **`delete_link`** ricalcola invece di azzerare: staccando un bonifico da una fattura pagata in due tranche si torna a `PARZIALE`, non a «da pagare».

### Decisioni di Marco
- Tolleranza: *«avevamo già questo sistema, guarda come avevamo fatto»* → riuso del pattern `carta_match_settings` (singleton + endpoint + UI), non una tabella nuova.
- I 3 movimenti storici che sarebbero riemersi (112 Reepack, 986 MALOWINE — bonifici parziali della mig 110 — e 285 con residuo 112 € accettato): **chiusi dalla migrazione**, con nota e guardia su importo + data oltre che sull'id.

### Verifica
`claude/smoke_riconciliazione_parziale.py` su **copia** del DB (nessun dato reale toccato): bonifico esatto · più piccolo · scarto 40 cent · cumulativo su due fatture · fattura in due tranche + scollegamento · uscita CG con importo diverso · migrazione idempotente · integrity_check e nessuna nuova violazione FK. **Confronto vecchia/nuova regola su tutti i 1.278 movimenti: 0 cambiano tab.**

### Due cose emerse e NON toccate
- **Fattura Bugan 40 (810,09 €)**: risulta pagata perché il 13/06 è stata collegata al movimento **1522** del 23/05 (−1.423,19, insieme alla fattura 14 e a un'uscita da 88 €), mentre il bonifico vero — mov **1683** del 30/06, −810,09 — resta senza match. Non è un bug del codice: è un collegamento sbagliato, fatto probabilmente proprio per far quadrare a mano un cumulativo. Il 1522 ha `riconciliazione_chiusa=1`. Va sistemato a mano da Marco (scollegare la 40 dal 1522, collegarla al 1683, e decidere cosa copre davvero il 1522).
- **65 violazioni FK preesistenti** in `foodcost.db`: `cg_entrate` che puntano a `banca_movimenti` cancellati. Nulla a che vedere con questa sessione, ma vanno guardate prima o poi.

---

## SESSIONE 2026-09-07 — Scorte & Frigoriferi cucina: infrastruttura `[core]`

Marco: *«come stiamo lavorando per una sotto-app per la gestione da iPhone della cantina, dobbiamo fare lo stesso per la cucina. Per gestire i task, le check list, le scorte e i frigoriferi»*.

### Come è andata la sessione (metodo, vale per le prossime)
Ero partito a scrivere backend. Marco mi ha fermato due volte: **«prima di scrivere codice, creiamo le infrastrutture»** e poi **«parti sempre troppo veloce, io partirei con dei mockup per capire come gestirlo nell'operativo»**. Aveva ragione: i mockup hanno cambiato lo schema in un punto che a tavolino non avrei visto (i ripiani). Il codice scritto prima è finito in `claude/scorte_cucina_parcheggio/` ed è stato **buttato e riscritto**, non riciclato.

### Cosa esisteva e cosa mancava
Task, checklist e report HACCP ci sono già (`tasks_router`, `haccp_router`). La Lista Spesa c'è ma è testuale. **Mancava tutto il magazzino**: cosa c'è, dove, quanto vale, quando scade, che storia ha un frigo. Nella sotto-app a 4 tab, due (Oggi, Spesa) girano su endpoint esistenti: il lavoro è sui due centrali.

### Le tre idee che reggono lo schema
1. **Il regime.** Ogni articolo dichiara UN modo di essere gestito — `SEMAFORO` / `CONTA` / `MOVIMENTI` — e la conta periodica vale per tutti e tre. È ciò che permette di avere tutti i metodi (Marco li voleva tutti e quattro) senza che il dato menta.
2. **Il ripiano è l'unità.** La giacenza ha per chiave `(articolo, ripiano)`, non `(articolo, ubicazione)`. **Ogni ubicazione ha almeno un ripiano**, anche la dispensa: ne ha uno, si chiama `1`. Niente campo nullable, niente doppio modo di navigare. Corollario: *la giacenza di un articolo è sempre una somma*.
3. **La dotazione.** `in_dotazione = 1` = «questa roba sta qui di norma», anche a zero. Senza, il giro del frigo nasconderebbe proprio il buco che stai cercando.

### Il prezzo del «tanti, ma va fatto»
Marco ha scelto molti articoli a regime `MOVIMENTI` sapendo che è impegnativo. Il rischio non è ipotetico: prima o poi qualcuno non scarica e il sistema mostra un numero preciso e falso. La risposta non è chiedere disciplina, è che **il sistema ammetta di non sapere più**: oltre la finestra di freschezza (5 gg fresco / 21 gg secco, in `cucina_scorte_config`) la giacenza si mostra come stima. Gli articoli fermi si autodenunciano: o non girano (regime sbagliato), o nessuno li scarica (processo rotto).

### Decisioni prese con Marco
Endpoint `/cucina/scorte` + `/cucina/ubicazioni` · schema multi-reparto, UI cucina-only · UI a 4 tab · gesto principale = il giro del frigo · ripiani con codice **locale** (`1`,`2`,`3`) e destinazione d'uso · un articolo su più ripiani · conta a ripiani · fornitore doppio (tabellato dalle 161 P.IVA in `fe_fornitore_categoria` + libero) · dotazione a incolla-testo · `SCARTO` tipo a sé · UM da lista chiusa + `confezione` libero.

**Preso in autonomia** (Marco era via): crudo su ripiano cotto **si segnala, non si blocca** — chiave `blocca_incompatibilita_ripiano = 0`, si gira senza toccare codice se l'ASL pretende il blocco.

### File
- nuovi: `app/models/cucina_scorte_db.py` (schema = single source of truth, 11 tabelle) · `app/services/cucina_scorte_service.py` (logica) · `app/services/prezzi_ingredienti.py` (servizio platform) · `app/routers/cucina_scorte_router.py` + `app/routers/cucina_ubicazioni_router.py` (40 endpoint) · `app/services/haccp_letture.py` (ponte read-only verso il Task Manager) · `app/migrations/171_cucina_scorte_frigoriferi.py`
- nuovi docs: `docs/modulo_scorte_cucina.md` · `docs/mockups/cucina_mobile_scorte_frigo.html` (9 schermate, il giro del frigo è interattivo)
- modificati: `main.py` (import + `_mount` + init di boot) · `core/moduli/cucina/module.json` (v2.0) · `frontend/src/config/versions.jsx` (nuova chiave `cucinaScorte` 1.0) · `docs/index.md`

### Disciplina modulare rispettata
`# Modulo: cucina` in testa a ogni file, tabelle prefissate `cucina_*`, **nessun import fra router di moduli diversi**. Le temperature NON sono duplicate: restano `checklist_execution` nel Task Manager e si leggono via servizio platform (il ponte è `checklist_item.ubicazione_id`, aggiunta dalla mig 171). Il prezzo ingrediente è stato promosso a `app/services/prezzi_ingredienti.py` invece di importarlo da `foodcost_recipes_router`.

⚠️ **Debito dichiarato:** `foodcost_recipes_router.prezzo_corrente_ingrediente()` è ora un gemello del servizio platform. Non l'ho toccato — è modulo ricette e questa era una sessione cucina. Va collassato in una prossima sessione ricette; fino ad allora **la copia canonica è il servizio**.

### Verifica
- `compileall` sui 7 file + `main.py`.
- **Giro operativo completo su DB di prova** (`/tmp/smoke_scorte.py`, nessun DB reale toccato): schema idempotente e `integrity_check` ok · ripiano `1` che nasce da solo · `UNIQUE(ubicazione,codice)` che tiene mentre `'2'` esiste in due posti diversi · semaforo FINITO → riga spesa, e due volte non fa doppioni · giacenza su 2 ripiani = somma 6,4 · undo che ripristina e lascia il movimento marcato · **rettifica a delta ZERO scritta lo stesso** (il bug vini del 18/7 non si ripete) · freschezza 5/21 e stato `DA_VERIFICARE` a 9 giorni · conta a ripiani con baseline esplicita e valorizzazione · alert completo · `foreign_key_check` pulito.
- Statica: tutti i nomi importati esistono nei moduli sorgente, 40 route enumerate, trailing slash sui root corretti, guardie M.G presenti su entrambi i router (1 di router + 17 `verifica_ruoli` nel corpo).
- ⚠️ **Non testato**: il boot vero di FastAPI. Il venv è del Mac, nel mio ambiente non c'è `fastapi`. Il primo `push.sh` è la prima esecuzione reale — guardare il log post-deploy.

### Cosa resta
- **La UI.** Nessuna schermata scritta: la sotto-app mobile è la prossima sessione, e il mockup è la specifica.
- **Seed Tre Gobbi** `[locale:tregobbi]`: i frigo veri e la loro dotazione. Commit separato, e la dotazione si popola dall'incolla-testo.
- Due decisioni aperte in `docs/modulo_scorte_cucina.md` §10.2: se una conta a 24 ripiani si può spalmare su più giorni, e la taratura vera di 5/21 dopo qualche settimana d'uso.

### Parte 2 — «Cucina da iPhone» (stessa sessione)

`frontend/src/pages/cucina/CucinaMobile.jsx`, 1.250 righe, gemella di `CantinaMobile.jsx`. Rotte `/cucina/mobile/:tab?/:id?` (i deep link servono al tasto Indietro del telefono), voce **«Cucina da iPhone»** nel dropdown sotto Gestione Cucina.

**Quattro tab, due dei quali su endpoint preesistenti:**
- **Oggi** → `/tasks/agenda/`. Checklist con tap-to-complete sui singoli item e task del giorno. Le voci TEMPERATURA/NUMERICO **non** si spuntano al volo: senza valore l'endpoint rifiuta, ed è giusto — una temperatura va letta, non spuntata.
- **Scorte** → `/cucina/scorte/articoli/`. Ricerca con debounce, filtri «da comprare / da verificare / tutti», scheda articolo con azioni rapide precompilate e sheet per la quantità.
- **Frigo** → `/cucina/ubicazioni/`. **Il giro**: card per posto con temperatura, mancanti e guasti; dentro, i ripiani dall'alto in basso con la destinazione d'uso e i pallini.
- **Spesa** → `/lista-spesa/items/`, raggruppata per fornitore.

**Prefisso classi `km-`**, non `cm-`: CantinaMobile convive nella stessa app e le regole si sovrascriverebbero. Palette TRGB-02, safe-area iOS su header e tab bar, touch target 38-44px.

**Il rispetto di `stato_dato` è nel codice, non nelle intenzioni:** `fmtGiacenza()` è l'unico posto che decide come si scrive una quantità — `4,2` se fresca, `≈ 4,2` con chip «fermo da N gg» se stantia, `—` se ignota. Se qualcuno la aggira, il modulo torna a mentire.

**Verifica frontend:** `@babel/parser` su tutti i file toccati; `@babel/traverse` per hook condizionali (nessuno) e identificatori non risolti (nessuno); **cross-check delle 13 chiamate HTTP contro le route reali dei 4 router coinvolti — 13/13 esistono**. ⚠️ `esbuild` e il venv nel repo sono binari macOS: non girano nel mio ambiente, quindi **`npm run build` va lanciato da te prima del push**.

### Suggested commit
`./push.sh "[core] Cucina da iPhone — magazzino a ripiani (mig 171: 11 tabelle cucina_*, 2 router/40 endpoint con guardie M.G, ponte HACCP checklist_item.ubicazione_id) + sotto-app mobile 4 tab su /cucina/mobile. Zero dati: invisibile finche non si configurano i frigo. npm run build prima del push"`

---

## SESSIONE 2026-09-03 — Omaggi: incassato ≠ corrispettivo ≠ imponibile `[core]`

Marco, partendo dalla chiusura RT del 28/08: *«c'è una cosa che sballa l'imponibile, degli omaggi che non avevamo previsto»*.

### La premessa iniziale era sbagliata (di entrambi)
L'ipotesi di partenza — «gli omaggi non alzano l'imponibile, quindi non vanno considerati» — è stata verificata e **smentita**. Il tracciato dei corrispettivi telematici include `<NonRiscossoOmaggio>` nell'ammontare da assoggettare a IVA: la cessione gratuita è operazione imponibile, l'imposta la versa l'esercente. Quindi iPratico e AdE erano corretti, **era il gestionale a sbagliare**. Il primo tentativo di analisi aveva fatto tornare il conto dal lato cassa (2.252,73 × 1,10 = 2.478 incassati) invece che dal lato fiscale: errore riconosciuto e corretto prima di scrivere codice.

### Le 3 grandezze (28/08/2026)
| | € | dove sta |
|---|---:|---|
| incassato | 2.478,00 | `shift_closures.preconto` |
| omaggi | 8,00 | 🆕 `shift_closures.omaggi` |
| corrispettivo fiscale | 2.486,00 | derivata: `preconto − annulli + omaggi` |
| imponibile | 2.260,00 | scorporo del corrispettivo |
| imposta | 226,00 | di cui 0,73 a carico dell'esercente |

**Omaggi e annulli sono opposti:** entrambi fuori dalla cassa, ma gli annulli si **sottraggono** dall'imponibile e gli omaggi si **sommano**. Documentato in `modulo_vendite.md §9.5.1`.

### Scelte di design
- **`preconto` non cambia semantica.** Ha anni di dati dentro: resta l'incassato. Il corrispettivo fiscale è una derivata calcolata, non un campo riscritto. Con `omaggi = 0` (tutto lo storico) il calcolo è bit-identico a prima.
- **Quadratura di cassa non toccata.** `giustificato` ignora gli omaggi: soldi mai entrati, niente da giustificare. `cash_diff` invariato.
- **Due campi distinti nell'aggregazione**: `corrispettivi` (incassato, usato da cassa e dashboard) e `corrispettivi_fiscali` (base dello scorporo, usato dal PDF). Separati apposta per non far regredire nessuna schermata esistente.

### Fix collaterale trovato strada facendo
`corrispettivi_export.py` **non sottraeva `annulli_resi`** dal corrispettivo, mentre `admin_finance.py` lo faceva dalla mig 146: i due percorsi divergevano sul PDF. Allineato. Le SELECT su `annulli_resi`/`omaggi` sono ora difensive (`PRAGMA table_info`): un DB non ancora migrato non fa esplodere l'export.

### Verifica
- Migrazione simulata su copia del DB live: `integrity_check` ok.
- Ricalcolo end-to-end del 28/08 con `omaggi = 8,00` → corrispettivo 2.486,00, imponibile **2.260,00**, imposta **226,00**: allineato ad AdE/iPratico.
- Non-regressione su giorno senza omaggi (29/08): corrispettivo fiscale identico al corrispettivo.
- `ast.parse` sui 4 file Python, `@babel/core` su `ChiusuraTurno.jsx`.

### Cosa resta a Marco
1. Correggere a mano le chiusure passate con omaggi (dato mai registrato, non recuperabile dal gestionale) e ristampare i PDF.
2. Valutare col commercialista se battere gli omaggi come **sconto a pagare** invece che come omaggio: abbatte corrispettivo e imponibile, ma è un trattamento fiscale diverso.
3. `npm run build` prima del push.

## SESSIONE 2026-09-03 — M.G completato (92%) + un 401 sfuggito in produzione `[core]`

⚠️ **Nota sulle date:** i blocchi qui sotto marcati "2026-09-01" e il file `docs/audit_permessi_2026-09-01.md` sono in realta' del **3 settembre**. Ho ereditato la data dall'ultimo blocco di `sessione.md` invece di leggere quella di sistema. Il file andrebbe rinominato `audit_permessi_2026-09-03.md` con i link aggiornati (`index.md`, `modulo_dipendenti.md`, `architettura_mattoni.md`, i commenti nei router): rimandato per non moltiplicare i conflitti con le sessioni parallele.

### 🚨 Il problema urgente
Il commit `ada50c12` (pushato da una sessione parallela, che con `push.sh` ha raccolto anche il mio lavoro in corso) ha portato in produzione la guardia di router su `vini_cantina_tools_router` nella versione **header-only**.

`richiede_ruoli` poggia su `get_current_user` → `OAuth2PasswordBearer`, che legge **solo** l'header `Authorization`. Ma 7 endpoint di quel router si autenticano con `?token=` in query, perche' aperti con `window.open()` o dentro un `<iframe>`: li' l'header non si puo' impostare. Risultato in produzione, adesso:

- PDF inventario, inventario giacenza, inventario locazioni (da Gestione Vino 2) → **401**
- export xlsx cantina e template-v2 (da Impostazioni Vini) → **401**
- iframe carta cantina → **401**

**Per tutti, admin compreso.** Non e' un problema di permessi: sono endpoint che smettono di rispondere.

**Fix pronto in locale, da pushare.** Nuova `richiede_ruoli_con(dipendenza_utente, *ruoli)` in `app/services/permessi.py`: stessa guardia, costruita su un getter di autenticazione diverso. In `vini_cantina_tools_router` si aggancia con `router.dependencies.append(...)` subito dopo `_get_user_flessibile` (header **o** `?token=`) e prima del primo endpoint — ordine verificato da un controllo AST. Stesso trattamento per `/vini/carta/pdf-staff`.

**Regola da ricordare:** prima di mettere una guardia a livello router, cercare `Query(None)` con nome `token` e i `Depends(_get_user_*)` nelle firme. Se ci sono, serve `richiede_ruoli_con`. Verificato: non ce ne sono altri.

**Lezione di metodo:** la verifica incrociata aveva trovato questo bug, ma nel frattempo un `push.sh` di un'altra sessione aveva gia' portato via il lavoro non ancora corretto. Con sessioni parallele attive, `push.sh` non pusha "la mia roba": pusha **tutto quello che trova modificato**. Chi lavora su un fix in due tempi deve mettere in conto che il primo tempo puo' partire da solo.

### Il resto dell'ondata (contenuto gia' in `ada50c12`)
7 router vini (ruoli invariati: admin, sala, sommelier — chiude solo a cucina, contabile, viewer), `pranzo_router`, `menu_templates_router`, `foodcost_matching_router` (admin), `foodcost_recipes_router` (lettura larga per il composer preventivi, 16 scritture chiuse alla cucina), `GET /dashboard/cucina`, `PUT /settings/closures-config/`.

**Copertura finale: 776/836 endpoint con un check di ruolo (92%).** Aperti: 60, tutti voluti — elenco in [audit_permessi_2026-09-01.md §5.4](audit_permessi_2026-09-01.md).

### Contraddizioni PREESISTENTI emerse (decisione PO aperta)
Il router Vini ammette `sala`, ma guardie interne piu' vecchie la escludono lo stesso perche' usano `is_vini_manager` (admin/superadmin/sommelier):
- `vini_magazzino_router` `PATCH /{id}` — usato da `ViniVendite.jsx:407` per il prezzo custom al calice, su una pagina aperta alla sala. **La sala prende gia' 403 li' oggi.**
- `vini_anagrafiche_router`, scritture — `NuovoVinoV2.jsx` (sub `magazzino`, quindi sala) crea produttori/madre/bottiglia.
- `vini_ordini_router`, scritture — stessa forma.

Non sono regressioni: o si toglie `sala` da quelle pagine, o si allarga `is_vini_manager`.

## SESSIONE 2026-09-01 (terza parte) — M.G applicato: 25 router chiusi `[core]`

Marco: *«applica dove serve»*. Non era meccanico.

### Perche' non bastava applicare modules.json alla lettera
La mappatura di cosa il frontend fa **davvero** ha trovato **30 trappole**: punti dove `modules.json` dice "solo admin" ma l'app lascia fare quella cosa alla sala tutti i giorni. Le peggiori: il widget calici nella home della sala, la chiusura di cassa serale, la creazione di vini da Cantina 2, l'editing della carta bevande, le gift card, il merge clienti. Applicare la matrice alla lettera avrebbe rotto il servizio in una trentina di punti, tutti su pagine che il personale apre ogni giorno.

Da qui il criterio adottato: **ruoli del MODULO, non del sotto-modulo.** Se un ruolo non vede il modulo nell'interfaccia, non sta gia' usando quelle pagine — chiudergli l'API non cambia il lavoro di nessuno e toglie il buco. Le restrizioni piu' fini (sotto-modulo) solo dove il codice le reggeva senza ambiguita'.

### Fatto — 25 router, guardia a livello router
Tabella completa in [audit_permessi_2026-09-01.md §5.2](audit_permessi_2026-09-01.md). In sintesi: banca + carta + CG + utenze + admin_finance + fatture (import/categorie/proforme) → admin+contabile; FIC + statistiche + alert + iPratico → admin; clienti + gift card + preventivi → admin/contabile/sala/sommelier; prenotazioni → + contabile (v. sotto); lista spesa + ingredienti → cucina; HACCP → chef; menu carta → cucina; selezioni → lettura a sala/sommelier, scritture a cucina.

**Copertura: da 200/836 endpoint con un check di ruolo (24%) a 613/836 (73%).** Aperti a qualsiasi ruolo autenticato: da 636 a 223, e i 223 sono in larga parte voluti (vini, letture turni, dashboard/notifiche/auth, chiusura di cassa).

### Decisioni di Marco che il codice non poteva dedurre
- **Chiusura di cassa serale: la fa la sala.** Sta in `chiusure_turno.py`, router separato da `admin_finance` nonostante il prefisso quasi identico (`/admin/finance/shift-closures/*`). Non toccato. Era la trappola numero uno: un `solo_admin` su `admin_finance` senza accorgersi della distinzione avrebbe bloccato la cassa ogni sera.
- **Gift card e merge clienti restano alla sala.** Preventivi: la sala legge, non scrive (le scritture erano gia' admin).
- **Modulo Vini: tutto come oggi.** Sala e sommelier scrivono davvero — carta staff, cantina mobile, vendite, creazione vini. Non toccato niente.
- **Selezioni: le prepara la cucina.** Sala e sommelier consultano e segnano venduto/archiviato — azione di servizio, resta loro — ma non creano ne' cancellano. `ZonaPanel.jsx` nasconde i tre bottoni e mostra «👁️ Sola lettura»; nuovo `isCucinaWriterRole()` in authHelpers, specchio delle guardie backend.

### Falso allarme corretto
L'audit dava comunicazioni e nota della Lavagna come scrivibili da chiunque, perche' guardava le chiamate del frontend (la route `/comunicazioni` non ha `ProtectedRoute` e la nota parte dalla Home). In realta' tutte e cinque le scritture avevano gia' `_require_admin` **nel corpo**: erano gia' chiuse. Nessuna modifica funzionale, solo un commento che lo documenta — e la domanda che avevo fatto a Marco era basata su una premessa sbagliata. Se vuole che anche chef e sommelier scrivano la nota di servizio, e' una riga.

### Errore mio, intercettato prima del push
Il primo passaggio ha inserito `from app.services.permessi import richiede_ruoli` **dopo** la riga `router = APIRouter(...)` in 6 file su 11 — lo script prendeva l'ultimo import `app.*` del file. Sarebbe stato un `NameError` all'import del modulo, cioe' **il backend non sarebbe partito**. Trovato con un controllo AST che confronta la riga dell'import con la riga dell'uso, ora parte della verifica standard.

### Verifica
- `compileall` su `app/routers`, `app/services`, `main.py`: pulito. `pyflakes`: nessun nome indefinito introdotto (restano 2 warning preesistenti, `logging` in `fattureincloud_router.py:345` e una ridefinizione in `vini_pricing_router.py:140`).
- Controllo AST su tutti i router toccati: import sempre prima dell'uso, nessun router con doppia `dependencies=`, nessun `Depends(get_current_user)` orfano.
- `menu_carta_router.public_router` verificato come oggetto distinto, montato a parte: **il QR cliente resta pubblico**. Stessa verifica su `pranzo_router`.
- Revisione incrociata (subagent) su tutti i chiamanti frontend: Home, DashboardSala, Header, widget e hook non toccano nessuno dei router chiusi.
- Nomi ruolo validati dal mattone al boot: se ne avessi scritto uno male, il backend non sarebbe partito invece di aprire una porta.

### Due regressioni trovate in verifica e sistemate
1. **Contabile** perdeva la ricerca cliente dentro la scheda preventivo (`GET /prenotazioni/clienti/search`, chiamata da una pagina del modulo clienti che lo include). Risolto ammettendo `contabile` su prenotazioni: non e' un allargamento reale, gli stessi nominativi li vede gia' dal modulo Clienti.
2. **Sala e sommelier** perdono `/vendite/chiusure-old` (`CorrispettiviGestione`), vecchia pagina corrispettivi non linkata da nessuna nav e raggiungibile solo digitando l'URL. Regressione formale accettata, documentata nel router.

### Cosa resta
- `foodcost_recipes` (28 endpoint) e `foodcost_matching` (18): servono due decisioni. L'archivio ricette e' letto anche dal composer preventivi, che e' aperto a sala/sommelier/contabile — quindi la lettura non puo' essere solo cucina.
- Le route in `App.jsx` che **non passano il `sub`**: `/prenotazioni/tavoli`, `/prenotazioni/impostazioni`, `/acquisti/proforme`. Dichiarate admin in `modules.json`, di fatto aperte a sala/sommelier/contabile. **E' lo stesso identico bug del modulo Dipendenti, in altri due moduli.** Marco non ha ancora deciso se stringerle: sistemarle toglie alla sala i tavoli e la config prenotazioni.
- La coda: `menu_templates`, il residuo di `tasks` e `bevande`, il seed `modules.json` orfano.

## SESSIONE 2026-09-01 (seconda parte) — M.G fase 1 + i 3 endpoint pubblici `[core]`

Seguito diretto della sessione qui sotto: chiusi i due prerequisiti prima di toccare gli altri moduli.

### M.G fase 1 — `app/services/permessi.py` (mattone platform)
Il mattone permessi era in `architettura_mattoni.md` da sempre, mai costruito. L'audit ha dato la spinta: 8 helper di guardia diversi reinventati router per router, e 636 endpoint fermi a `Depends(get_current_user)`.

Quattro forme d'uso, per coprire i casi veri trovati nell'audit:
- `user=Depends(richiede_ruoli("admin","contabile"))` nella firma — sta in OpenAPI e si vede senza leggere il corpo
- `APIRouter(dependencies=[Depends(solo_admin())])` su tutto il router — il default diventa chiuso, si aprono le eccezioni
- `verifica_ruoli(user, "admin", cosa="…")` nel corpo — quando il permesso dipende da un dato a runtime
- `ha_ruoli(user, "admin")` — per decidere **cosa** restituire invece che **se** (è il caso di `list_dipendenti`, che ai non-admin esce ridotto)

Due scelte deliberate:
- **`superadmin` implicito dove c'è `admin`**, specchio di `is_admin()` e di `roleMatch()` nel frontend. Dimenticarlo taglierebbe fuori il superadmin, ed è un errore che si fa una volta ogni due router.
- **Nomi ruolo validati all'import**, contro `VALID_ROLES`. `richiede_ruoli("sommellier")` fa fallire il boot con un messaggio chiaro. È il vantaggio vero su un `if` a mano: lì un typo diventa un permesso che non matcha mai, o — in un `not in` scritto storto — una porta aperta che nessuno nota. Testato: typo e lista vuota sollevano, `solo_superadmin()` esclude davvero `admin`.

**Le 59 guardie di Dipendenti ora delegano qui.** I `_require_admin()` / `_require_turni_write()` restano nei router come nomi parlanti, ma il corpo è una riga verso M.G: la logica del 403 vive in un posto solo. Rimossi gli `is_admin`/`_role_of` diventati morti.

**Fase 2 (matrice ruolo × azione configurabile da UI + `<CanDo>`) resta da fare.** Quando arriverà cambierà l'implementazione di `verifica_ruoli`, non le chiamate già scritte nei router — che è il motivo per cui conviene passare di qui da subito.

### I 3 endpoint pubblici
- **`foodcost_router.py`** era un `APIRouter()` nudo e `main.py` non aggiunge dependency: i suoi due endpoint erano **su internet senza token**, e restituivano l'ultimo prezzo pagato di ogni ingrediente attivo — il listino costi dei fornitori. Chiuso ai ruoli di `ricette/ingredienti` (admin, chef, sous_chef, commis) con `dependencies=` sul router. Verificato prima: nessun chiamante, né frontend né backend.
- **`menu_router.py`**: dict hardcoded con ruoli obsoleti, nessun chiamante, la navigazione vera passa da `modules.json`. Chiuso ad admin e marcato `deprecated` **invece che cancellato** — rimuovere un router è una decisione di Marco, non un effetto collaterale di un fix di sicurezza. Se confermi, si cancellano il file e la riga `_mount("menu_router", …)` in `main.py`.

### Versione prodotto: trovato e riparato un drift
`VERSION` era fermo a **5.39** mentre `versions.jsx` diceva **5.40** (probabilmente il bump della sessione email non ha toccato il file). CLAUDE.md dice che devono coincidere: allineati entrambi a **5.41**.

### Verifica
- `python3 -m compileall` su `app/routers`, `app/services`, `main.py`: pulito.
- `pyflakes` sui 7 file toccati: solo 3 warning **preesistenti e non correlati** (`_Path` non usato in `dipendenti.py:3311`, f-string senza placeholder in `turni_router.py:810`, `List` non usato in `reparti.py:19`). Nessun nome indefinito, nessun import morto introdotto.
- Logica di `permessi.py` testata con `fastapi` stubbato (il venv del repo ha i binari macOS, qui non gira): superadmin implicito, esclusione di admin da `solo_superadmin`, typo e lista vuota che sollevano, messaggi 403 corretti nei 4 casi.
- `docs_lint.py`: zero link rotti, index completo.

### Cosa resta (invariato, ora sbloccato)
Il piano in `docs/audit_permessi_2026-09-01.md` §6: passi 1 e 2 fatti, restano PII clienti/prenotazioni (3), banca e CG (4), fiscale (5), riparazione seed `modules.json` (6), il resto degli ALTI (7). Ogni modulo ora è "applicare M.G", non "inventare la guardia".

## SESSIONE 2026-09-01 — Permessi modulo Dipendenti: il sommelier vedeva le buste paga `[core]`

**Segnalazione (Marco):** *«Il modulo dipendenti non è ben protetto nei moduli. Nonostante faccia esempio il sommelier possa vedere solo i propri turni in realtà vede tutte le buste paga»*.

### Diagnosi — tre livelli aperti, non uno

1. **`DipendentiNav.jsx`** mostrava tutti e 8 i tab a chiunque vedesse il modulo. Il sommelier entrava da «Turni» e trovava «📋 Buste Paga» lì da cliccare: non doveva nemmeno inventarsi l'URL. (Il dropdown dell'header invece filtrava — `check: "admin"` in `modulesMenu.js`.)
2. **`App.jsx`**: tutte e 12 le route erano `<ProtectedRoute module="dipendenti">` **senza `sub=`**. In `modules.json` i sotto-moduli `buste-paga`/`anagrafica`/`scadenze`/`costi` erano già dichiarati solo admin, ma quel permesso non veniva mai letto. Il modulo Vini lo fa correttamente da sempre: svista di quando è nato Dipendenti.
3. **Backend**: 60 endpoint fra `dipendenti.py` e `turni_router.py` con solo `Depends(get_current_user)` = qualsiasi ruolo autenticato. `modules.json` è letto **solo** dal frontend: nasconde la voce di menu, non chiude l'endpoint. Anche sistemando 1 e 2, l'API restava aperta a chiunque avesse un token.

### Decisioni (Marco)
- Buste paga e costi: **solo admin + superadmin** (il contabile resta fuori).
- Il personale vede i **turni di tutti**, non solo i propri.
- Estendere l'audit a tutti i router.

### Fatto — dipendenti 2.32 (DA PUSHARE, nessuna migrazione)

**Backend — 59 guardie.** Helper locali `_require_admin()` / `_require_turni_write()` per router, coerenti col pattern già usato da `users_router` e `vini_magazzino_router`.
- **`dipendenti.py` (33)** — admin su buste paga, cedolini PDF, import paghe, scadenze, documenti, costi, impostazioni, scrittura anagrafica. `GET /dipendenti/` resta aperto (le viste turni hanno bisogno dei nomi) ma ai non-admin **toglie** iban, codice fiscale, telefono, email, indirizzi, note, codice comunicazione, is_amministratore (`CAMPI_ANAGRAFICA_RISERVATI`) e ignora `include_inactive`.
- **`turni_router.py` (14)** — scrittura admin (template compresi, sono uno strumento di redazione), 10 letture aperte, `/riepilogo-dipendenti` admin (restituisce i telefoni). `/miei-turni` resta self-service.
- **`intermittenti_router.py` (9)** — tutto admin: l'elenco ha CF e codici comunicazione, e `POST /comunica/` manda la comunicazione UNI al **Ministero** — un atto legale che partiva col token di un commis.
- **`reparti.py` (3)** — lettura aperta (filtri turni), scrittura admin.

**Frontend.**
- `App.jsx`: `sub=` su tutte le 12 route + sui target di `ModuleRedirect` (senza, il redirect mandava tutti sulla Dashboard).
- `DipendentiNav.jsx` v1.2: ogni tab dichiara il suo `sub` e si nasconde via `canAccessSub`.
- `FoglioSettimana.jsx`: flag `puoModificare`, celle e dot assenze inerti, chip «👁️ Sola lettura», nascosti Pubblica / Invia WA / Copia settimana / Template.
- `authHelpers.js`: nuovo `isTurniWriterRole()`, specchio di `RUOLI_SCRITTURA_TURNI`. **Non** `isAdminRole`, che include `contabile` (escluso dal backend) → bottone visibile e 403 garantito. Stesso motivo per cui esiste `isViniManagerRole`.
- `Header.jsx`: il dropdown deduceva la chiave del sotto-modulo dal path. Per `/dipendenti/dashboard` deduceva `"dashboard"`, che non è un sub di `modules.json` → `canAccessSub` ricadeva sui permessi del **modulo** (= tutti) e la voce restava visibile a chiunque, per poi rimbalzare. Ora una voce può dichiarare `sub` esplicito.

### Verifica
- Parse: AST Python sui 4 router, `@babel/parser` sui 6 file frontend. Tutti OK.
- Posizione delle guardie verificata via AST su tutte le funzioni toccate: sempre statement top-level, subito dopo la docstring, mai dentro un `if`/`try`, mai dopo una query.
- Coerenza `sub` chiave per chiave contro `app/data/modules.json` **e** `DEFAULT_MODULES`: nessuna chiave inesistente, la protezione non salta in silenzio da nessuna parte.
- Revisione incrociata (subagent) sui consumatori frontend: nessuna pagina non-admin legge i campi ora rimossi da `GET /dipendenti/`; nessuna chiamata HTTP backend→backend verso gli endpoint protetti; gli alert M.F che linkano `/dipendenti/scadenze` hanno già `dest_ruolo='admin'`.
- Tre regressioni trovate dalla revisione e sistemate nella stessa sessione: dot assenze cliccabili in `OrePanel`, voce Dashboard morta nel dropdown, `/dipendenti/turni-legacy` (editor senza gating) spostato ad admin.

### ⚠️ Trappola da ricordare: il seed `modules.json` è orfano
`MODULES_SEED_FILE = locale_data_path("modules.json")` punta a `locali/tregobbi/data/modules.json`, che **non esiste**. Il file `app/data/modules.json` non viene più letto da nessuno: in produzione vale il `modules.runtime.json` già scritto (o `DEFAULT_MODULES` hardcoded). **Conseguenza: aggiungere un sotto-modulo nuovo a `modules.json` oggi non ha effetto**, e una chiave `sub` inesistente fa ricadere `canAccessSub` sui permessi del modulo — cioè tutti, in silenzio. Per questo qui sono state usate solo chiavi già esistenti (`/dipendenti/dashboard` → `buste-paga`, Intermittenti e Reparti → `impostazioni`).

### Audit collaterale su tutti i 56 router → `docs/audit_permessi_2026-09-01.md`
**836 endpoint, 636 (76%) aperti a qualsiasi ruolo autenticato.** Con 9 ruoli in `VALID_ROLES`, oggi un `viewer` ha gli stessi poteri di un `superadmin` su banca, controllo gestione, clienti, prenotazioni e fatture. I tre peggiori: `GET /clienti/export/google-csv` (nome, email, telefono, compleanno di ~5.900 clienti in un CSV), `PUT /controllo-gestione/uscite/{id}/iban` (riscrive l'IBAN beneficiario di un pagamento fornitore), `POST /fic/connect` (sovrascrive il token Fatture in Cloud). E **3 endpoint pubblici per errore**, senza alcun token: `GET /foodcost/ingredienti` e `/foodcost/ingredient/{id}` espongono il listino costi fornitori; `GET /menu/` è codice morto da cancellare.

**Nota storica:** `banca_router` e `fe_import` erano già CRIT nell'audit 2026-06-12 come «pubblici senza auth». L'autenticazione è stata aggiunta a livello router, il **ruolo** no: quel fix si è fermato a metà.

**Decisioni PO aperte:**
1. Da dove ripartire — i 3 pubblici sono i più urgenti (non serve nemmeno un account), ma il vero sblocco è il mattone **M.G**: una dependency `require_roles()` invece di 8 helper reinventati router per router. Senza, ogni fix successivo è un'altra guardia scritta a mano.
2. La scrittura turni: oggi è admin. Se il responsabile di sala compila il foglio, servono `"sala"` in tre punti (le due `RUOLI_SCRITTURA_TURNI` + `isTurniWriterRole`).
3. Il contabile e le buste paga: escluso per decisione, ma il drill-down da Conto Economico verso `/dipendenti/buste-paga` ora gli rimbalza alla Home.

## SESSIONE 2026-09-01 — Mescita reversibile: la ✕ toglie il vino dalla carta `[core]`

**Segnalazione (Marco):** *«quando in vendita apro un vino per i calici questo viene messo in carta con il flag "in mescita" perfetto. quando viene finita la bottiglia io manualmente vado a cliccare sulla ✕ dei vini aperti, e il vino andrebbe tolto dalla carta (è finito, non è più in mescita) ma in realtà rimane, resta in lista ma viene tolto il tag "In mescita"».*

### Diagnosi
`vini_repository.load_vini_calici` include `VENDITA_CALICE = 1 OR BOTTIGLIA_APERTA = 1`. Due flussi di apertura accendevano **entrambi** i flag:
- `ViniVendite.jsx` — conferma di `DecidiPrezzoCalice`: `if (vino.VENDITA_CALICE !== 1) extra.VENDITA_CALICE = 1`
- `SchedaVino.jsx` — `toggleBottigliaAperta`: stesso set all'accensione

La ✕ (widget Calici, Regia calici, CartaStaff, Cantina mobile) manda solo `BOTTIGLIA_APERTA: 0`. Risultato: spariva il tag, ma `VENDITA_CALICE=1` — che è **anagrafica permanente**, non stato del momento — teneva il vino in carta al calice finché aveva giacenza.

Il set era anche **ridondante**: la carta prende già le bottiglie aperte, l'apertura ci entrava da sola. Non serviva nemmeno al fix 2026-06-24 (Marco #1310) che l'aveva introdotto: quello riguardava il widget Calici, che filtra su `BOTTIGLIA_APERTA` e basta.

### Decisione (Marco)
Non sporcare l'anagrafica: i flussi di mescita scrivono **solo `BOTTIGLIA_APERTA`**. `VENDITA_CALICE` resta la scelta esplicita «questo vino sta sempre al calice» e si cambia solo in anagrafica. Nessuna bonifica automatica dello storico — Marco ripulisce a mano dalla lista qui sotto.

### Fatto — vini 3.87 (DA PUSHARE, solo frontend)
- **`ViniVendite.jsx`** — rimosso il set di `VENDITA_CALICE`. Aggiunto `prezzoCaliceSalvato()` che precompila il modale con il `PREZZO_CALICE` già deciso; `defaultPrezzoCalice()` resta `PREZZO_CARTA/5` perché è il riferimento delle soglie.
- **`SchedaVino.jsx`** — `toggleBottigliaAperta` manda solo `BOTTIGLIA_APERTA`; testi del riquadro mescita riscritti (non promettono più l'ingresso in anagrafica).
- **`DecidiPrezzoCalice.jsx`** — nuova prop **opzionale** `prezzoIniziale` (retrocompatibile): precompila il campo **senza spostare** `defaultPrezzo`, così le zone «nota obbligatoria» (−, +40%, +50%) restano ancorate a `PREZZO_CARTA/5` come prima. Testo del modale ripulito dal gergo `VENDITA_CALICE ≠ SI`.
- **`CartaVini.jsx` (Regia calici) + `CaliciDisponibiliCard.jsx`** — le conferme dicevano «sparirà se non ha giacenza», ora dicono la verità: esce dalla carta, a meno che non sia un vino sempre al calice.
- **Nessuna modifica backend, nessuna migrazione.** `CartaStaff` e `CantinaMobile` erano già corretti (mandavano solo `BOTTIGLIA_APERTA`).

### Verifica
- Parse `@babel/parser` (jsx) sui 5 file toccati: OK.
- Grep di controllo: nessuna scrittura residua di `VENDITA_CALICE` fuori dall'edit anagrafica (`SchedaVino` FlagToggle + `saveAnagrafica`, wizard NuovoVinoV2, import xlsx).
- Query sul DB locale: **31 bottiglie** con `VENDITA_CALICE=1` e mescita spenta — cioè in carta al calice senza calice. Tutte con `PREZZO_CALICE_MANUALE=1` tranne una (id 1317, Blauburgunder), impronta dell'apertura estemporanea.
- Script di bonifica provato su copia del DB: dry-run (nessuna scrittura), apply (15 flag spenti, 15 movimenti tracciati, giacenze e bottiglie aperte invariate, `integrity_check ok`), rilancio (0 da fare — idempotente), e tre casi di abort forzati (descrizione diversa, produttore diverso, bottiglia aperta) che escono senza scrivere e senza creare backup.

⚠️ **Nota di metodo:** a metà sessione il DB locale è stato risincronizzato da un push di un'altra sessione (file riscritto alle 14:30). La prima lista mostrata a Marco era di uno snapshot vecchio: 21 vini invece di 31, con giacenze diverse. **Rileggere il DB al momento di decidere, non fidarsi di una query fatta 20 minuti prima** — vale per qualunque lavoro su dati mentre girano sessioni parallele.

### Bonifica dello storico — `scripts/bonifica_calici_2026-09.py` (DA LANCIARE SUL VPS dopo il push)
Marco ha rivisto i 31 uno per uno. **15 da spegnere**, 16 restano al calice fissi.

Da spegnere: 1187 Bakkanali KANI · 1238 Lagrein St. Michael · 1303 Bordeaux Lavergne · 1316 Champagne Jaffelin · 1185 Bakkanali ROSA · 1251 Pinot Nero Maculan · 1307 Crémant Limoux · 1318 Chardonnay Festival Merano · 1206 Pinot Grigio Lapis Argentum · 1320 Chardonnay Martina Magri · 559 Pinot Nero Colterenzio · 1285 Côtes du Rhône Pasquiers · 1197 Champagne Brut Tradition · 1312 Vieris Vie di Romans · 1243 Cabernet Franc Brandolini.

Restano al calice: 1317, 1294, 107, 1214, 1264, 1310, 1241, 818, 1240, 1250, 1059, 1242, 1192, 1296, 1222, 1266, 1295, 1313 e gli altri già in mescita. (1311 Lugana Montunal risultava già spento tra i due giri.)

Lo script: dry-run di default, `--apply` per scrivere, backup WAL-safe prima di toccare, validazione id+descrizione+produttore, abort se una bottiglia è aperta in quel momento, traccia in timeline come movimento `MODIFICA` con nota `[BONIFICA-CALICI]`, sanity check finale su `ATTESI_DOPO = 16` (se ne restano di più, il fix 3.87 non è in produzione).

## SESSIONE 2026-08-21 — Cantina mobile: filtro scaffali + movimentazione in scheda `[core]`

**Richieste (Marco), in ordine:** *«gestione vino / cantina mobile. se clicco su "scaffale" mettimi un filtro per cercare lo scaffale o il frigo da vedere»* → *«ricordati che la cantina mobile è utilizzata sugli iPhone, migliorami la grandezza del testo, anche i colori»* → *«se clicco sul vino dobbiamo migliorare l'esperienza d'uso di quella pagina. Ok dove si trova, ma va migliorata la parte della movimentazione..fammi proposte»*.

**Decisioni prese da Marco sulle proposte:** pacchetto operativo (barra azioni + righe locazione operative + timeline leggibile + toggle mescita); scrittura riservata a **sommelier + admin**; il tasto «venduta» scrive **VENDITA** (entra nelle statistiche di vendita).

### Fatto — vini 3.85 (già pushato, commit `7d437a2b`)
Modo «Per scaffale» del finder: searchbar sul nome locazione (matcha anche le etichette contenute, così «barbera» mostra in quali scaffali sta), chip categoria Scaffali/Frigo/Matrice/Altro con conteggio locazioni, accordion con una locazione aperta per volta (prima srotolava tutta la cantina), totale bottiglie nel titolo di ogni locazione.

### Fatto — vini 3.86 (DA PUSHARE)
- **`CantinaMobile.jsx` v1.2** — la scheda registra movimenti. Barra azioni fissa in fondo (venduta −1 / carico / conta) con `env(safe-area-inset-bottom)`, bottom sheet «da dove?» quando i posti sono più d'uno, stepper quantità a tasti grandi (66px) con tastierino numerico, toast **Annulla 8s** che chiama `DELETE /vini/magazzino/movimenti/{id}`. Righe di «Dove si trova» toccabili → sheet azioni sul posto (vendita / scarico / carico / conta). Timeline movimenti aperta, raggruppata per giorno, con ora, utente, origine e **giacenza risultante** ricostruita a ritroso dal totale attuale (`saldiMovimenti`), più «annulla» sull'ultimo movimento. Toggle mescita in scheda (`PATCH /bottiglia-aperta`, che il backend concede anche a `sala`).
- **`utils/authHelpers.js`** — nuovo `isViniManagerRole(role)`, specchio esatto di `is_vini_manager()` (admin/superadmin/sommelier). Serviva perché `isAdminRole` include `contabile` ed esclude `sommelier`: usarlo qui avrebbe dato i permessi alla persona sbagliata in entrambe le direzioni.
- **Tipografia/colori** per l'uso su iPhone in cantina: corpi +2px circa (il Cormorant ha occhio piccolo), secondari da `#8a7a65` a `#6b5c46`, terracotta da `#a04000` a `#8f3800`, touch target 44–56pt, `font-size:17px` di base sul root e 18px sugli input (sotto i 16px iOS zooma da solo al focus).
- **Nessuna modifica backend**: usa `POST /vini/magazzino/{id}/movimenti`, `DELETE /movimenti/{id}`, `PATCH /{id}/bottiglia-aperta` così com'erano.

### Due invarianti di sicurezza dati (decise qui, motivate)
1. **La conta corregge per DELTA sul posto**, con `CARICO`/`SCARICO` e nota `[CONTA]` — **mai con RETTIFICA**. In `registra_movimento` la RETTIFICA è un valore assoluto **globale** e nel ramo `else` lascia le `QTA_<LOC>` invariate: usarla dal telefono avrebbe sfasato `QTA_TOTALE` dalla somma dei posti, cioè esattamente il dato che questa pagina serve a tenere in ordine.
2. **La matrice (loc3) resta read-only da mobile.** Un CARICO su loc3 muove `QTA_LOC3` senza toccare `matrice_celle`, e uno SCARICO senza `celle_matrice` fa lo stesso al contrario: senza griglia a schermo si accumulerebbe drift silenzioso. Dal telefono la matrice si legge; per spostarla c'è il gestionale.

### Verifica
- Parse con `sucrase` su `CantinaMobile.jsx` e `authHelpers.js` dopo ogni blocco di modifiche.
- `saldiMovimenti` provata a mano su una sequenza mista (vendita, carico, vendita, modifica, rettifica, carico): saldi `[5,6,0,2,8,null]` — la catena si chiude sotto la RETTIFICA invece di inventare un numero, `MODIFICA` è no-op. `giornoLabel` verificata su oggi/ieri/data vecchia/null.
- **Doppio tap**: la guardia era su stato React (`busy`), che si aggiorna al render successivo → due tap nello stesso frame passavano entrambi (= doppia vendita). Aggiunta `busyRef` che si alza prima della fetch, su tutte e tre le scritture.
- Dopo il POST si **ricarica da `/vini/v2/bottiglie/{id}`** invece di usare `data.vino` della risposta: quella è la riga grezza di `vini_bottiglie` e non ha i campi in join (produttore, regione, denominazione) che l'hero mostra — l'avrebbe svuotato a schermo.
- `npm run build` **non lanciabile da remoto**: da fare prima del push.

### Resta da fare
Fase 3 «conta d'inventario a tappeto» (giro completo con lista di spunta), che è cosa diversa dalla conta sul singolo posto fatta qui.

## SESSIONE 2026-08-08 — Gift Card `[core]`

**Richiesta (Marco):** *«Ho bisogno di una funzione nel modulo clienti per creare delle gift card, soprattutto per gestirle con dei codici e con uno "scarico/annullamento" della gift card usata. Attualmente usavo un Excel.»*

**Decisioni prese da Marco in apertura:**
1. **Uso unico**, non saldo residuo multi-uso.
2. **Entrambi i tipi**: a valore e a esperienza.
3. Scarico da **pagina dedicata con ricerca per codice**.
4. Extra richiesti: **scadenza + alert**, **PDF stampabile**. Gift card anonima non richiesta (risolta con `intestatario_nome` testo libero, che serve comunque per l'import dello storico).
5. **Contabilità: registro separato dalla cassa.** Né emissione né scarico toccano corrispettivi o chiusure turno.

### Fatto
- **`app/models/clienti_db.py`** — `clienti_giftcard` + `clienti_giftcard_movimenti` (log append-only), indici, trigger updated_at, 4 impostazioni in `clienti_impostazioni`. Create da `init_clienti_db()` con IF NOT EXISTS, nessuna migrazione di schema. **UNIQUE index sulla forma normalizzata del codice** oltre al UNIQUE di colonna: `TG-1234` e `tg1234` sono lo stesso buono in mano al cliente, il vincolo di colonna da solo li accetterebbe entrambi.
- **`app/routers/clienti_giftcard_router.py` (NUOVO)** — prefix `/clienti/giftcard`. Lista+filtri, `stats`, `impostazioni`, `lookup/{codice}`, dettaglio con movimenti, POST emissione, PUT modifica (il **codice non è modificabile**: è già stampato sul buono), `scarica`, `annulla`, `riattiva` (solo admin), `pdf`, DELETE (solo admin). `lookup` risponde **sempre 200** con `trovata`: "codice inesistente" è un esito da mostrare al banco, non un errore HTTP.
- **`app/services/giftcard_pdf_service.py` (NUOVO)** — A5 orizzontale, identità del locale da `branding.json` → `client_pdf`. **Non usa M.B `pdf_brand`**: quello è il brand del gestionale, il buono va in mano al cliente (stessa logica della carta vini). Degrada a buono neutro se `branding.json` manca, invece di 500 al banco.
- **`alert_engine.py`** — checker `giftcard_scadenza` + **mig 166** per il seed `alert_config` (30 giorni, antidup 168h). Una notifica riepilogativa, non una per card.
- **`ClientiGiftCard.jsx` (NUOVO)** — banco (campo codice grande, autofocus, verdetto a colori, scarica + auto-reset) e ufficio (numeri, filtri, elenco, emissione, dettaglio con storico) nella stessa pagina. Primitives M.I riusati. Tab in `ClientiNav`, route in `App.jsx`, voce in `modulesMenu.js`, sub `giftcard` in `modules.json` **e** in `DEFAULT_MODULES`.

### Nota semantica (applicata la lezione degli stati pagamento)
`stato` = ciclo di vita (`attiva`/`usata`/`annullata`). La **scadenza è una dimensione separata**, derivata da `data_scadenza` in `scaduta`/`spendibile`. **Non esiste `stato='scaduta'`**: una card scaduta resta `attiva`, così è prorogabile senza resuscitare uno stato e i filtri restano query sulla data. Nella UI sono due chip distinti.

### Verifica
- `compileall` su 7 file backend; schema eseguito su DB temporaneo (tabelle, indici, trigger, FK, `integrity_check ok`).
- **19 asserzioni verdi** su DB di prova con 6 card in tutti gli stati (spendibile, in scadenza, scaduta-ma-attiva, usata, annullata, senza scadenza), eseguendo le SQL vere del router: filtri lista, conteggi stats, `valore_spendibile` = 150 (esclude correttamente la scaduta da 75 e l'annullata da 30), `in_scadenza` a 30 giorni, lookup normalizzato su 4 grafie diverse dello stesso codice, campi derivati `scaduta`/`spendibile` su tutti i casi, query del checker alert. Verificato anche che l'indice UNIQUE normalizzato **rifiuta** `tgaaaa1111` quando esiste `TG-AAAA-1111`.
- PDF: `weasyprint` non è installabile nell'ambiente remoto, quindi generazione provata con il motore mockato — verificati HTML e CSS prodotti su 3 casi (valore intero, valore con decimali, esperienza), branding letto davvero da `locali/tregobbi/branding.json`, escaping HTML sulle note, font Cormorant trovati. **Il rendering vero va guardato dopo il push.**
- Parse JSX con `@babel/parser` su 4 file. `npm run build` **non lanciabile da remoto** — serve prima del push.

### Storico Excel (CL.16) — prima come feature, poi travaso one-shot

⚠️ **Due commit sullo stesso lavoro, leggere in ordine.** `547f9761` aveva introdotto un import da UI (service + endpoint + modale con anteprima). Marco: *«no no togli l'import da excel»* e poi *«importa tu ora i dati e stop, è solo one shot»*. Il commit successivo **rimuove** service, endpoint e modale, e mette i dati in una **migrazione one-shot 167** (`TRGB_SPECIFIC`, record embedded). Motivo: era un trasloco, non una funzione di prodotto.

Nota operativa: `push.sh` **scarica** i DB dal VPS, non li carica. Scrivere sul `clienti.sqlite3` locale non sarebbe arrivato in produzione: la migrazione è l'unico modo per far entrare i dati al deploy.

Cosa resta della modifica al modello: **l'importo si conserva anche su `tipo='esperienza'`** (era in `547f9761`, mantenuta). Serve proprio a queste card: 85 delle 90 importate sono esperienze con un valore incassato.

**Marco:** *«la logica della gift è A1 seguito dall'anno - numero progressivo»*. Questa informazione ha cambiato il taglio dell'import: la serie **A124 è stata aperta a dicembre 2023** per i regali di Natale, quindi 26 buoni hanno data 2023 ma codice 2024. Filtrando per data si sarebbero persi **18 buoni ancora attivi per 3.535 €**. Marco ha scelto di far vincere l'anno del codice.

**5 regole decise da Marco:** anno dal codice (soglia 2024) · importo obbligatorio, dedotto dalla descrizione se la colonna è vuota (`deg 130` → 130 €) · righe senza importo fuori · codici doppi: vince l'importo più alto · importate senza scadenza.

**Codici delle card nuove (correzione in corsa).** Marco: *«la creazione di nuove gift segue la logica che ci siamo detti?»* — no: il generatore faceva codici casuali `TG-4KMP-9XQD`. Rifatto sullo schema reale `<lettera>1<AA>-<progressivo>` (`B126-354`): lettera da impostazione (bollettario, la cambia solo Marco), anno corrente, progressivo `MAX+1` su **tutte** le card comprese usate e annullate — un numero gia' stampato non va riassegnato. Il progressivo **non si azzera a Capodanno** (281 nel 2024, 341 nel 2025, 353 nel 2026). Mig **168**: `giftcard_prefisso` da `TG` a `B`, solo se non gia' personalizzato. `GET /impostazioni` espone `prossimo_codice`, mostrato in emissione.

**Scadenza retroattiva — mig 169.** Marco: *«flagga come scadute tutte quelle prima del 1/01/2025»* → **non** uno stato inventato (non esiste `stato='scaduta'`), ma `data_scadenza='2024-12-31'` sulle attive emesse prima del 2025: **56 card per 10.540 €** scadute, **18 per 2.285 €** ancora spendibili. Restano `attiva`, quindi prorogabili dalla scheda invece che da resuscitare. Le usate non si toccano.

> **Perché una migrazione separata e non una modifica alla 167:** la 167 era già stata deployata (`510ae547`) quando è arrivata la richiesta. Una migrazione applicata non viene rieseguita, quindi modificarla non avrebbe avuto effetto in produzione — oltre a essere vietato dalle convenzioni. Prima stesura dei dati con la scadenza dentro la 167 → annullata e rifatta come 169.

**Esito:** 90 card entrate (74 attive, 16 usate), 84 righe escluse (46 pre-2024, 35 senza importo, 1 doppio, 1 senza codice, 1 senza anno). Ogni card ha un movimento `import` che conserva il perché delle interpretazioni.

**Verificato sulla COPIA del `clienti.sqlite3` reale** (25.008 clienti, 32.513 prenotazioni): mig 167 e 168 eseguite due volte di fila → idempotenti; risultato **18 spendibili (2.285 €), 56 scadute, 16 usate**; `integrity_check ok`; clienti e prenotazioni intatti; lettera di serie `TG → B`; generatore che propone `B126-354` sul DB con lo storico dentro, e `B126-359` dopo un codice manuale fuori sequenza. Casi sporchi: `20/'5/2'23` → 20/05/2023, `29/02/2023` (data che non esiste, il 2023 non è bisestile) → segnalata invece che inventata, la card entra con l'anno del codice.

### Grafica del PDF — vista davvero e corretta (3 difetti)

Marco: *«com'è la grafica del pdf?»*. Finora il PDF non era mai stato **guardato**: `weasyprint` non era disponibile in ambiente remoto e la verifica era stata fatta col motore mockato (HTML/CSS prodotti, non il risultato). Installato weasyprint nel sandbox e generato per davvero → tre difetti, tutti corretti e verificati sul PDF finale:

1. **Font mai applicato.** `@font-face` da `file://` ignorato in silenzio: `pdffonts` mostrava Liberation Serif, non Cormorant. Rimedio: dichiarare anche la famiglia di sistema in `font-family`, come fa il CSS del menu pranzo con Sabon. Ora `pdffonts` dice `Cormorant-Garamond` + `Bold` + `Italic`.
2. **Contenuto schiacciato in alto**, un terzo di pagina vuoto: `display:table` + `vertical-align:middle` **non centra** su WeasyPrint (testo a y=22 su 350px). Rifatto con flexbox → centro del testo a y=300 su pagina 320.
3. **`€ 100` si leggeva `€ IOO`**: Cormorant usa cifre old-style. `font-feature-settings: "lnum" 1` su importo, codice e date.

Sistemata anche la cornice, che con `@page margin:0` + `outline-offset` finiva tagliata dal bordo foglio: ora margine di pagina 7mm e filetto doppio interno.

**Lezione generalizzabile:** un PDF non è verificato finché non lo si è guardato. Il mock del motore di rendering conferma solo che le stringhe sono giuste. Vale per i prossimi PDF del progetto.

### Bug preso in produzione — PDF `{"detail":"Not authenticated"}`
`apriPdf` usava `window.open(${API_BASE}/clienti/giftcard/{id}/pdf)`: una scheda nuova non porta l'header Authorization, quindi l'endpoint autenticato rispondeva 401 in JSON. Rifatto con `apiFetch` + blob + download, come il PDF preventivi. Scartata l'alternativa `?token=` (usata in `RicetteSettings` e `ViniImpostazioni`): mette il JWT nella cronologia del browser.

### Aperto
- Nessun tab Gift Card nella scheda cliente (CL.17).
- Restano nel repo altri `window.open` su endpoint autenticati con `?token=` in URL (`RicetteSettings.jsx:284`, `ViniImpostazioni.jsx:314,327`, `GestioneVino2.jsx:78`, `CantinaTools_legacy.jsx:237`): funzionano, ma è JWT in chiaro nella cronologia. Da valutare se uniformare al pattern blob.
- Le 35 righe senza importo (per lo più "BOX" o vuote) restano fuori per scelta di Marco: se ritrova gli scontrini si inseriscono dalla UI, il campo codice accetta il codice originale.
- Le card importate non hanno intestatario: l'Excel non lo registrava (la colonna Utente è chi ha venduto). Al banco si riconoscono dal codice.
- **`A125-330` da controllare a mano:** serie 2025 ma data 08/12/2024 (la gemella scartata diceva 08/12/2025), quindi è finita fra le scadute. Se è del dicembre 2025 va prorogata dalla scheda.
- **Da controllare dopo il deploy:** migrazioni 167 e 168 in `schema_migrations`, pagina che mostra **18 spendibili per 2.285 €** e 56 scadute, e che una card nuova esca `B126-354`.
- **Trovato di passaggio:** `modules_router.MODULES_SEED_FILE` punta a `locali/<id>/data/modules.json`, ma in git è tracciato solo `app/data/modules.json`. Il sub `giftcard` è stato messo in entrambi per sicurezza, ma va chiarito quale è davvero il seed letto in produzione (§15.6 di `modulo_clienti_crm.md`).

### Commit
`[mixed] CL.16 storico via mig 167 + scadenza retroattiva + codici di serie (mig 168) + rimozione import da UI` (questo)
`[core] CL.16 import da Excel` → **547f9761** (poi rimosso, vedi sopra)
`./push.sh "[core] CL.15 Gift Card — emissione a valore/esperienza, codici leggibili al telefono, verifica al banco e scarico a uso unico, annullo/riattiva tracciati, PDF A5 con identita' del locale, alert scadenza M.F (mig 166), clienti 3.1"`

---

## SESSIONE 2026-08-08 — RD.1: il widget vini diventa il selettore del riordino `[core]`

**Richiesta (Marco):** *«il widget "vini attivi in carta senza giacenza" deve diventare un primo selettore sul riordino. Se flaggo da ordinare lo evidenzi nel widget ordini e nel widget riordini per fornitore; se flaggo ordinato dovrebbe già metterlo in ordine che poi vado a riprendere; se flaggo annata esaurita o non ricomprare non viene più proposto.»*

**Correzione in corsa (Marco, importante):** la prima versione usava una soglia in bottiglie (`QTA_TOTALE <= N`). *«La soglia numerica non mi serve a nulla, ci sono vini importanti che è normale avere in una sola bottiglia. Il senso va ragionato sul consumo.»* Rifatto su **copertura in giorni** = giacenza × finestra ÷ vendite nella finestra. Chi non vende nella finestra non entra mai.

### Fatto
- **`app/services/vini_riordino_service.py` (NUOVO)** — fonte unica di "cosa riordino": `sql_da_riordinare()` (condizione SQL con subquery inline, sta in un `WHERE` senza wrapping), `parametri_riordino()`, `copertura_giorni()`. Sostituisce `QTA_TOTALE = 0` copiato in 4 query: widget alert + `riordini_per_fornitore` (`vini_magazzino_db`), `fornitori_con_lavoro` + `da_ordinare` (`vini_ordini_db`). Aritmetica intera (`qta * finestra < copertura * vendite`) per non dividere per zero.
- **Setting `alert_carta_giorni_copertura`** (default 21) + **migrazione 165**: sync `INSERT OR IGNORE` di `vini_widget_settings` su `WIDGET_DEFAULTS`. Recupera anche le 4 chiavi ordini di O5 che erano nel service ma non in tabella — quindi leggibili in codice e **non editabili da UI**, perché `set_widget_setting` rifiuta le chiavi assenti. Gruppo "🛒 Widget riordino" + "📦 Ordini ai fornitori" in `ViniImpostazioni`.
- **Flag `0` Ordinato → riga in bozza** del fornitore con `qta_suggerita`, via `POST /vini/ordini/riga/`. Nuovo campo `preserva_qta` su `RigaPayload` (default `false`): l'automatismo non sovrascrive una qta già scelta a mano nel carrello. Non bloccante: se fallisce, lo stato resta salvato e il toast dice cosa non è successo. Il semaforo 📦 Ordini si ricarica da solo (`refreshKey`).
- **Colori per stato riordino** (da `viniConstants`, non reinventati) su widget riordini per fornitore e `RigaDaOrdinare` in `/vini/ordini`, + chip «📝 da ordinare» / «📦 segnato ordinato». Ogni riga porta giacenza **e** copertura (`🍷 2 bt · ~9gg`). Banner rosso solo se c'è un esaurito, altrimenti ambra.
- `setStatoRiordino` ora aggiorna lo stato locale di **entrambe** le liste (prima solo `alert_carta_senza_giacenza`: il chip nel widget fornitori restava indietro).

### Verifica
- `compileall` su 5 file backend; parse JSX (`@babel/parser`) su 3 pagine. `npm run build` **non lanciabile da remoto** — serve prima del push.
- Query sul DB reale (`locali/tregobbi/data/vini_magazzino.sqlite3`, 1316 vini in carta, 423 bt/60gg): copertura 0→55 righe, 14→56, **21→60 (54 esauriti + 6 in esaurimento)**, 30→61, 45→67. Con 21gg entra p.es. Pinot Nero AA 2024 (1 bt, 7 vendute/60gg, ~9gg) e restano fuori **116 vini con 1 bt ma fermi**. Una soglia in bottiglie a 1 li avrebbe presi tutti (176 righe). Tempi 0-2 ms.
- Migrazione 165 provata su **copia** del `vini_settings.sqlite3` reale: run 1 aggiunge 5 chiavi, run 2 zero (idempotente), valori già personalizzati intatti (`calici_fresh_hours` resta 12).

### Aperto
- Il widget `riordini_per_fornitore` non espone `copertura_giorni` (la sua query non calcola la finestra vendite): la colonna Giac. resta un numero secco. Da valutare se serve.
- Resta il codice morto del vecchio modale ordine in `DashboardVini.jsx` (~145 righe, già censito in `inventario_pulizia.md`).

### Commit
`[core] RD.1 — widget vini = selettore riordino: copertura in giorni ... vini 3.81` → **PUSHATO** `f6f1cfcc`

### RD.1.1 (stesso giorno, dopo prova in produzione) — «ho flaggato, ma restano lì»

Marco ha flaggato ~10 vini col nuovo widget e la lista non si è mossa: `D` era solo un colore. Il widget non era una coda che si smaltisce e il flag più naturale da premere non portava il vino da nessuna parte.

- Il widget ora esclude **ogni** `STATO_RIORDINO` non nullo (prima solo `0/A/X`): è la lista dei non decisi.
- `D` fa quello che fa `0`: riga nella bozza del fornitore con `qta_suggerita`.
- Il vino deciso **non sparisce sotto il dito**: blocco verde «Sistemati adesso (N)» con chip `📦 in bozza · fornitore · N bt`, e sparisce al ricaricamento. Il contatore del banner scende subito (filtro locale allineato al backend).
- **Annullabile:** `bozzaRighe` tiene `{vinoId → {rigaId, fornitore, qta}}`; ri-cliccando il flag parte anche `DELETE /vini/ordini/riga/{id}`. Tocca solo le righe aggiunte da questo widget, non i carrelli composti a mano.

**Verifica del ciclo completo** su copia del DB reale (locale temporaneo `TRGB_LOCALE`): widget = 48 righe con solo stato `None`; flag `D` su #900 → bozza «Davide Previtali» 1 bt → il vino **esce dal widget** (47) e **compare in `/vini/ordini`** con `in_bozza=1`; annullo (DELETE riga + stato `NULL`) → **torna nel widget**. Cartella temporanea rimossa.

Vini 3.81 → **3.82**. Solo `vini_magazzino_db.py` + `DashboardVini.jsx`: nessuna migrazione, ma **serve `npm run build`**.

### RD.2 (stesso giorno) — contesto annate nel Monitor

Marco: *«se un vino ha un'annata nuova dovresti aiutarmi a capirlo per decidere in questo Monitor.»*

**Il dato che giustifica la feature:** 10 righe su 48 erano falsi allarmi. Non mancava il vino, era finita *quell'annata*, e la vendemmia dopo era già in cantina e in carta (Valcalepio Lyr 2022 a zero → 2023 con 30 bt; Fiano d'Avellino 2017 → 2021 con 5 bt). Quelle vanno marcate «Annata esaurita», non ordinate.

- `vini_riordino_service.arricchisci_annate(cur, righe)`: `annata_successiva` (`{id, annata, qta, in_carta}` della bottiglia più recente della stessa `madre_id`, con giacenza in cima), `altre_annate`, `ultimo_acquisto` (ultimo `CARICO` su qualunque annata della madre). **Una query per tutte le righe**, non una per vino.
- UI Monitor: chip verde cliccabile `➡️ 2023 in cantina · 30 bt` (apre la bottiglia nuova), chip neutro `➡️ esiste 2023 (0 bt)` quando anche quella è a zero, chip `📥 comprato ~14 mesi fa` / `nessun carico registrato`. Contatore nel banner: «N hanno già l'annata nuova in cantina».
- **Scelta di Marco:** restano in lista, spariscono solo quando marca lui «Annata esaurita». Niente gruppo separato, niente esclusione automatica.
- Annate non numeriche (`s.a.`, vuote — 6 righe su 48) non partecipano al confronto: verificato che nessuna riceve `annata_successiva`.

**Verifica** su copia del DB reale: 48 righe monitor in **25 ms** (con la query annate dentro), 11 righe con annata successiva in anagrafica di cui **10 con bottiglie**, `ultimo_acquisto` valorizzato su 12/48 (i carichi sono tracciati dal 03/2026 → per le altre il chip dice "nessun carico registrato", non "mai comprato", e il tooltip spiega perché). Nessun campo mancante su nessuna riga.

Vini 3.82 → **3.83**. Nessuna migrazione. **Serve `npm run build`.**

### RD.6 (stesso giorno) — il widget «Riordini per fornitore» viene assorbito dalla pagina Ordini

Marco: *«il widget riordini per fornitore lo integri con il modulo ordini? ragiona su come farli coesistere.»* → scelta: **assorbimento**.

Era il buco **B3** del piano O, che O6 aveva chiuso solo a metà: widget e pagina facevano la stessa cosa sugli stessi dati, ma solo la pagina ha carrello, invio, ricezione, storico. Il widget però era l'unico posto con tre funzioni che servono col rappresentante davanti — quindi prima si migrano, poi si spegne.

**Migrato in `/vini/ordini`:**
- **listino inline editabile** sulla riga da-ordinare (click sul prezzo → input, Invio salva, Esc annulla); il `PATCH EURO_LISTINO` alimenta `vini_prezzi_storico` da solo, niente codice nuovo lato storico;
- **duplica nuova annata** (bottone 🗓️ + modale): crea la bottiglia nuova (giacenza 0, fuori carta, `STATO_RIORDINO='0'`) **e la mette in bozza** con la qta suggerita;
- **ordinamenti** (barra «Ordina per»): urgenza (copertura crescente — nuovo), ritmo, giacenza, listino, ult. carico, ult. vendita;
- **tracciamento `A`/`X`** → sezione **«Messi da parte (N)»** chiusa di default. Nuovi: `GET /vini/ordini/archivio/?fornitore_nome=` + `vini_ordini_db.archivio_fornitore()`;
- **contesto annate RD.2** anche qui (chip `➡️ 2023 c'è (30)`), e `ultimo_carico` aggiunto a `da_ordinare`.

**Rimosso:**
- `DashboardVini.jsx` **−536 righe** (widget 328 + modale duplica 74 + state/handler orfani 134): **2233 → 1697**. Rimossi `riordSort`/`toggleRiordSort`, `mostraGiacPositiva`, i tre handler duplica e i tre listino;
- la query `riordini_per_fornitore` da `get_dashboard_stats` (**~940 righe di payload** a ogni apertura dashboard) e il campo dalla risposta;
- `includi_giacenza_positiva` **deprecato**: resta accettato e ignorato (firma + query param) perché un browser col JS in cache lo manderebbe ancora. `fetchStats()` non prende più argomenti.

**In dashboard restano due blocchi con ruoli distinti:** Monitor (si decide, per vino) e **📦 Ordini** (si vede lo stato e si sceglie con chi lavorare) — il semaforo di O6 più i **fornitori con lavoro** come chip (`nome · N da ordinare · 🛒 · 🚚`, primi 8) da `GET /vini/ordini/fornitori/`: **32 fornitori invece di 940 bottiglie**.

**Verifica** su copia del DB reale: `riordini_per_fornitore` non è più nel payload; dashboard **25 → 19 ms**; chiamata legacy con `includi_giacenza_positiva=true` non rompe e torna gli stessi dati; `da_ordinare` 332 righe in 11 ms con tutti i campi nuovi (`ultimo_carico`, `copertura_giorni`, `annata_successiva`, `PREZZO_CARTA`); `archivio_fornitore` 7 righe sui primi 6 fornitori. `compileall` + parse JSX su 3 file OK.

**⚠️ Nota che pesa adesso (RD.3):** il Monitor filtra `STATO_VENDITA >= 2`, la pagina Ordini no — «0,75 di Valentino Rossi» mostra **332 righe da ordinare**. Disallineamento pre-esistente, ma da oggi la pagina è l'unica lista per fornitore, quindi va deciso: allinearla al filtro del Monitor o tenerla larga? **Da chiedere a Marco.**

Vini 3.83 → **3.84**. Nessuna migrazione. **Serve `npm run build`.**

### Suggested commit
Due push separati, o uno solo se si preferisce (nessuna migrazione in mezzo):

`./push.sh "[core] RD.1.1 — il widget riordino e' una coda: elenca solo i vini non decisi, il flag Da ordinare mette in bozza come Ordinato, blocco verde Sistemati adesso con annullo (toglie anche la riga dal carrello), vini 3.82"`

`./push.sh "[core] RD.2 — contesto annate nel Monitor: annata_successiva + ultimo_acquisto da arricchisci_annate() (1 query), chip 'gia in cantina' cliccabile e contatore nel banner — 10 falsi allarmi su 48 smascherati, vini 3.83"` → **PUSHATO** `d7774b89` (insieme a RD.1.1)

`./push.sh "[core] RD.6 — assorbimento widget Riordini per fornitore nella pagina Ordini (chiude B3): listino inline con storico, duplica annata che mette in bozza, ordinamenti, sezione Messi da parte + endpoint archivio; via 536 righe da DashboardVini e la query riordini_per_fornitore (dashboard 25->19ms), includi_giacenza_positiva deprecato, vini 3.84"`

---

## SESSIONE 2026-08-07 — Fix: turni multi-reparto non assegnabili `[core]`

**Sintomo (Marco):** flaggato "Sala" fra i reparti extra in anagrafica, ma assegnando a sé stesso un turno in sala → 400 *"Dipendente non appartiene a questo reparto"*.

**Causa:** mig 162 ha reso multi-reparto le query di lettura (`turni_service.py`, tre costanti SQL), ma le validazioni **inline** di `turni_router.py` confrontavano ancora `dipendenti.reparto_id` secco, ignorando `dipendenti_reparti`. Limite già annotato in `modulo_dipendenti_turni.md` il 03/08 come "non ancora capitato": è capitato appena Marco ha spuntato la casella.

**Fatto:**
- nuovo helper `turni_service.dipendente_in_reparto(conn, dipendente_id, reparto_id)` — unica fonte di verità per "questa persona può avere un turno qui?" (principale OR aggiuntivo);
- `POST /turni/foglio/assegna` e `PUT /turni/foglio/{id}` (cambio dipendente) passano dall'helper;
- **bug latente sistemato di rimbalzo:** il check "slot già occupato" in `assegna` filtrava `d.reparto_id = ?`, quindi non vedeva i turni di chi sta nel reparto come aggiuntivo → due persone potevano finire sullo stesso slot senza 409. Ora usa `SQL_DIP_D_DEL_REPARTO` + `SQL_TURNO_DEL_REPARTO`, gli stessi criteri con cui il foglio decide cosa mostrare.

**Verifica:** su DB in memoria con lo schema minimo — Marco cucina+sala assegnabile in entrambi, senza il flag extra resta rifiutato, dipendente inesistente rifiutato; il suo turno di tipo SALA occupa lo slot del foglio sala e non quello di cucina. Nessuna migrazione (`dipendenti_reparti` esiste da mig 162, l'helper la crea `IF NOT EXISTS` per sicurezza).

**Nota:** solo backend, `npm run build` non serve.

## SESSIONE 2026-08-07 — Menu Carta multilingua (motore i18n) `[core]`

### Contesto
La pagina pubblica `/carta/menu` esisteva solo in italiano. Obiettivo: aggiungere la dimensione lingua a tutto lo stack (DB, API, pagina ospite, backoffice) per **it, en, fr, es, de, uk**, con l'italiano lingua madre e le altre come traduzioni. Sostituisce nel tempo il PDF stampato come canale digitale; il PDF resta italiano e non è stato toccato.

### Le tre decisioni prese con Marco prima di scrivere codice
1. **Tabella `menu_translations`**, non `menu_carta_translations`. La regola 3 del CLAUDE.md vuole il prefisso `<modulo>_*`, ma le 4 tabelle esistenti del modulo (mig 098) sono tutte `menu_*`: quello *è* il prefisso reale di `menu_carta`, e a R8 il manifesto ne dichiarerà uno solo invece di due.
2. **Il `nome` delle degustazioni resta italiano.** *"Fidati dell'oste"* è la firma della casa; "Trust the innkeeper" perde il tono e suona da traduzione. Il sottotitolo, che è discorsivo e spiega il percorso, viene tradotto e fa il lavoro.
3. **La Storia dell'oste è testo di locale**, non di edizione: andrà in `locali/tregobbi/strings.<lang>.json`. ⚠️ Emerso durante la ricognizione: **oggi quella pagina non esiste** — non è in `CartaMenuPubblica.jsx` e `menu_editions` non ha nessuna colonna `storia`. L'entità è predisposta in `menu_translations` ma inutilizzata: va progettata in sessione dedicata.

### Cosa è stato fatto — `[core]`
- **Mig 163** `menu_translations`: chiave `(entita, entita_id, lang, campo)` + `valore`, `rivisto`, `updated_at`. Una tabella sola per piatti, degustazioni ed edizioni. L'alternativa scartata (`titolo_en`, `titolo_fr`, …) sarebbe stata 6 lingue × 4 campi = 24 colonne e un `ALTER TABLE` su DB live a ogni lingua nuova. Idempotente, solo `CREATE ... IF NOT EXISTS`.
- **`app/services/menu_i18n_service.py`**: `normalizza_lang()`, `traduci()` (una query per entità per pagina, mai N+1), `applica()`/`applica_riga()` con fallback a cascata traduzione→italiano, `upsert()`. Più il dizionario statico delle **etichette di sezione** e del micro-copy, con **gemello** `frontend/src/config/menuI18n.js`.
- **`?lang=` su `/menu-carta/public/today`**, sull'endpoint esistente e non su uno parallelo. Retrocompatibile: le traduzioni si scrivono *dentro* i campi originali (`titolo_override`, …), quindi la forma della risposta non cambia e i soli campi nuovi sono `lang` e `lingue_disponibili`.
- **Selettore lingua** sulla pagina pubblica: sei sigle testuali, **niente bandiere** (una bandiera è uno stato, non una lingua). Priorità `?lang=` URL → `localStorage` → `navigator.language` → it; il cambio riscrive l'URL con `replaceState`, così il link è condivisibile senza intasare la cronologia. Un solo QR in sala.
- **Tab Traduzioni** in `MenuCartaDettaglio.jsx`: italiano a sinistra in sola lettura, lingua a destra editabile, checkbox *Approvata* (`rivisto`), barra di copertura per lingua, filtri (da tradurre / da rivedere / non approvate), salvataggio massivo con toast. Mattoni M.I, `bg-brand-cream`, `API_BASE`.
- **`/translations/`** (GET/PUT) e **`/translations/coverage/`** sotto il router autenticato, con trailing slash.

### 🐛 Bug trovato e sistemato di rimbalzo
**La sezione 'dolci' non compariva sulla pagina pubblica.** `SEZIONI_ORDINE` in `CartaMenuPubblica.jsx` non era stata aggiornata quando la sezione è nata (2026-07-19, mig 154 + router v1.2): 5 dolci `is_visible=1` in `foodcost.db` (*La piantina del tiramisù*, *Cheesecake ai frutti di bosco*, *Ti ricordi il "Solero"?*, *Panna cotta dell'Ingegner Danisi*, *Pesca Melba*) erano **invisibili a chiunque inquadrasse il QR da tre settimane**. Il backoffice e il PDF li mostravano regolarmente, per questo non è saltato all'occhio. Risolto: l'ordine sezioni ora è unico e vive in `menuI18n.js`.

### Scelte di dettaglio che vale la pena ricordare
- **Traduzione vuota = cancellazione**, non riga vuota: è l'unico modo per dire "questa traduzione era sbagliata" e tornare al fallback italiano. Una riga con valore `''` darebbe un buco in carta.
- **Il clone di un'edizione porta con sé le traduzioni** (`ON CONFLICT DO NOTHING`, mantiene `rivisto`). Senza, ogni cambio di carta stagionale butterebbe via sei lingue di lavoro sui piatti riportati.
- **Cleanup orfani esplicito** su delete di publication/tasting path/edition: `entita_id` è polimorfico, quindi niente FK e il cascade di SQLite non lo raggiunge; un id riciclato da AUTOINCREMENT erediterebbe le traduzioni di un piatto morto.
- **`?lang=` sbagliato non è un errore**: un QR stampato male deve dare il menu in italiano, non un 400 a un ospite seduto al tavolo. Verificato anche con `../../etc/passwd`.

### Verifica
Su copia di `foodcost.db` (edizione *Estate 2026*, 44 piatti, 89 campi traducibili), con stub di fastapi/pydantic perché la VM non ha rete:
- migrazione rilanciata due volte → no-op, `integrity_check` ok;
- **retrocompatibilità**: risposta di `public/today` senza `lang` e con `lang=it` **identica** al baseline pre-traduzioni (confronto JSON serializzato) anche dopo aver inserito traduzioni EN;
- fallback: piatto senza traduzione e piatto con traduzione di soli spazi → entrambi in italiano;
- `normalizza_lang` allineata fra Python e JS su 10 input; dizionari IT/EN/FR/ES confrontati chiave per chiave fra i due gemelli → allineati;
- upsert: insert/update/cancellazione su vuoto/scarto di lingua madre, entità e campi non ammessi;
- clone → 4 traduzioni trasferite; delete edizione → 0 righe orfane residue.

### ⚠️ Da fare prima del push
- **`npm run build`**: tocco 3 file frontend e non posso lanciarlo (il `node_modules` ha i binari per macOS, la VM è Linux). Sintassi verificata con `@babel/parser` su tutti i file toccati.

### Seed Tre Gobbi — FATTO (mig 164, `[locale:tregobbi]`)
I testi sono arrivati in serata, e con **cinque** lingue invece di tre: EN, FR, ES + **DE e UK**. Sorgente `locali/tregobbi/seeds/menu_traduzioni_lug_set_2026.py` (generato) coi sorgenti accanto in `sorgenti_menu_lug_set_2026/`.

**Copertura piena: 44/44 publications, 2/2 degustazioni, 400 righe** (80 per lingua), tutte `rivisto=0`. Le tre discrepanze cartaceo↔DB risolte nel matching: tag dietetici `(NG)(NL)` nel titolo, `(prezzo per 2 persone)` nel titolo (riusato per tradurre `prezzo_label`), `PRIMO PIATTO` vs `Primo piatto bambini`.

Due cose non ovvie: `da 14 a 26` dei piatti del giorno non era nel seed tradotto (lì il prezzo è una stringa condivisa fra lingue) → preso **dai PDF consegnati**, non inventato; `<i>…</i>` nei due testi tedeschi strippato perché React lo stamperebbe letterale e non vale un renderer HTML su pagina pubblica senza auth.

⚠️ **Debito**: `(NG)`/`(NL)` = senza glutine / senza lattosio, che è un "adatto a" e non un allergene presente. Non esiste un campo a DB e l'italiano non lo porta, quindi è stato tolto ovunque. Il QR resta alla pari con l'italiano di oggi ma più povero del cartaceo: **un celiaco al tavolo non trova col telefono quello che vede sul menù di carta.** È la prima cosa da fare dopo.

## SESSIONE 2026-08-04 — Verifica docs vs codice TOTALE: tutti i moduli restanti (Blocco 2)

### Contesto
Marco, dopo la conversione leggera: "vorrei che li facessi tutti 1 ad uno verificando il codice in maniera approfondita e non a campione". Fatto: 13 pagine modulo verificate contro il codice reale (riconciliazione bidirezionale: ogni endpoint/pagina reale → documentato?; ogni claim del doc → ancora vero?), con 8 agenti su domini disgiunti. Il Blocco 1 (vini, CG, menu carta, pranzo, vendite) non è stato rifatto: check drift OK (vini e pranzo aggiornati il 3/8 con cantina mobile e M.J).

### Risultato: 13 doc promossi ad `attuale · 2026-08-03`
acquisti, fatture_xml, fatture_in_cloud (riscritto: era stub con ~6 fatti falsi), dipendenti, dipendenti_turni, intermittenti, prenotazioni (riscritto: era fermo a "in progettazione", 27 endpoint censiti), preventivi (30 endpoint vs 12 documentati), ricette_foodcost (63 endpoint), selezioni_giorno (da stub a pagina completa, 57 endpoint), banca (riscritto: il vecchio doc citava router e 6 tabelle MAI esistiti), clienti_crm (33 endpoint vs 3 documentati), cucina (path API tutti corretti: `/tasks/*` non `/cucina/*`, DB `tasks.sqlite3`), statistiche (12/12, mode=ro e cutover dinamico confermati).

### 🐛 Bug REALI trovati nel codice durante la verifica (docs li riportano come limiti noti; fix in sessioni dedicate)
1. **`menu_templates_router.py:34`** — `is_admin(user)` riceve il dict invece del ruolo → **salva/carica template menu = 403 per tutti, admin compreso** (conferma: tabella `clienti_menu_template` vuota).
2. **`giorno_chiusura` UI↔backend incoerente** — UI 0=nessuno/1=domenica…, backend 0=dom…6=sab: la UI mostra "Martedì" per il mercoledì del backend (`PrenotazioniImpostazioni.jsx:17` vs `prenotazioni_router.py:283-287`).
3. **Multi-reparto turni, bug latente** — `turni_router.py:215` (assegna) e `:340` (cambio dipendente) validano solo il reparto principale: appena si userà `dipendenti_reparti` (mig 162, oggi vuota), l'assegnazione di un aggiuntivo fallirà con 400.
4. **"+ Nuovo Cliente" rotto** — `ClientiLista.jsx:267` naviga a `/clienti/nuovo` che non ha route; `POST /clienti/` non ha alcun caller FE. I clienti oggi nascono solo da import TheFork.

(minori: 2 redirect legacy `/cucina/*` parametrici con `:id` letterale in `App.jsx:522-523`; `POST /intermittenti/test-email/` doppione senza UI dopo `/email/test/`; card Home "Flussi di Cassa" legge la legacy `finanza_movimenti`.)

### ✅ Verifiche di sicurezza confermate
- **CRIT A1 audit 2026-06-12 RISOLTO**: `banca_router.py:41-45` auth a livello router, `banca_carta` per-endpoint — verificato oggi, nessun `/banca/*` raggiungibile senza JWT.
- Ancora aperto invece: `foodcost_router.py` legacy con 2 GET **senza auth** (`/foodcost/ingredienti`, `/foodcost/ingredient/{id}`) — decisione PO sotto.

### Decisioni PO aperte (per Marco)
1. A R8 le **Selezioni del Giorno** vanno nel modulo vendibile `ricette` (come dice CLAUDE.md) o `cucina` (come dicono i commenti nel codice)?
2. `foodcost_router.py` legacy senza auth: proteggere o rimuovere?
3. Creazione manuale cliente: implementare la route `/clienti/nuovo` o i clienti nascono solo da import?
4. Roadmap disallineata in 2 punti (non toccata): A.5/A.6 proforme "IN PAUSA" ma implementate; CL.7 note rapide "MEDIA" ma già fatta.

### Nota metodo
"Ultima verifica: 2026-08-03" nei 13 header = data di inizio verifica (a cavallo di mezzanotte). Lint finale: ✅ zero warning. Solo `docs/` toccato, nessun codice.

## SESSIONE 2026-08-03 — Docs→wiki: conversione completata (le 25 pagine rimaste)

### Contesto
Marco: "Abbiamo ancora lasciato indietro i file docs, e la conversione in wiki". La struttura wiki (index, convenzioni, lint, archivi) era già pushata dal 24/7, ma 25 pagine su ~50 erano ancora senza header di stato. Deciso con Marco: **conversione leggera di tutte** (header onesto + link veri), deroga una-tantum alla regola "solo al tocco" di [convenzioni_wiki.md](convenzioni_wiki.md); la verifica vs codice resta a blocchi futuri (Blocco 1 già fatto: vini, CG, menu carta, pranzo, vendite).

### Cosa è stato fatto (solo `docs/`, nessun codice)
- **Header di stato su tutte le 25 pagine** rimanenti: 14 modulo_*.md, 7 spec/analisi, 3 operative (readme, sicurezza_backup, installazione_nuovo_server), 1 stub (modulo_selezioni).
- **Criterio "Ultima verifica" onesto**: data git dell'ultimo aggiornamento sostanziale, NON la data di oggi. Stato `parziale` per tutto ciò che non è mai stato verificato vs codice; `attuale` solo per modulo_intermittenti e spec_utenze (scritti insieme al codice, luglio/agosto); `storico` per analisi_app_apple, analisi_hardening_vps, spec_riconciliazione, refactor_anagrafiche_vini (chiuso col cutover, rimando a modulo_vini) e lo stub modulo_selezioni.
- **Riferimenti testuali → link veri** negli attacchi pagina ("Documenti correlati"/"Doc collegato" assorbiti nel "Vedi anche"); righe "Ultimo aggiornamento" ridondanti rimosse (le sostituisce l'header; la data vera la dice git).
- **readme.md §11 corretto**: i DB vivono in `locali/tregobbi/data/` (path canonico da R6.5), non in `app/data/` (solo fallback legacy). Fatto noto, era rimasto indietro.

### Verifica
`python3 scripts/docs_lint.py` → ✅ nessun link rotto, index completo, **zero pagine senza header** (prima: 25). Diff: 25 file, tutti in `docs/`, +87/−22.

### Da fare (futuro)
- Blocchi di verifica vs codice per promuovere le pagine `parziale` → `attuale` (candidati: dipendenti+turni+intermittenti, acquisti+fatture, prenotazioni che è ferma alla progettazione).
- Gli stub dichiarati restano stub: modulo_fatture_in_cloud, modulo_selezioni_giorno.

## SESSIONE 2026-08-03 — Vini: "Cantina da iPhone" fase 1 «trova la bottiglia»

### Contesto
Marco, dopo la CartaStaff v2.0: "la pagina sommelier dovremmo ottimizzarla anche per un uso della cantina da iphone". Deciso insieme (3 mockup): tre funzioni — 1 trova la bottiglia (sola lettura), 2 correggi giacenze (+/−, = V.9 scritture), 3 conta inventario. Partiti dalla **fase 1**, rischio zero. Casa scelta: **pagina dedicata** `/vini/cantina-mobile` (non terza modalità di sommelier), così cresce con le fasi 2-3 senza gonfiare lo strumento di sala.

### Cosa è stato fatto ([core], vini 3.80, V.9 fase 1)
- **`CantinaMobile.jsx`** (nuova): finder mobile-first — modo Cerca (ricerca + filtro per categoria: scaffali/frigo/matrice) e Per scaffale (vista inversa), scheda mobile read-only con «Dove si trova» + griglia matrice (parsata da `LOCAZIONE_3`), anagrafica, movimenti collassabili. Un solo componente: `useParams().id` → scheda, altrimenti finder.
- Route `/vini/cantina-mobile` + `/:id` (sub=magazzino), tab **📱 Cantina mobile** in ViniNav.
- **Zero backend**: riuso `/vini/v2/bottiglie/?only_positive_stock=true` (tutte le bottiglie in giacenza — verificato: oggi le 380 in giacenza sono comunque tutte carta), dettaglio `/vini/v2/bottiglie/{id}`, movimenti `/vini/magazzino/{id}/movimenti`.

### Verifica
esbuild parse OK. Endpoint verificati sul router v2. Nessuna scrittura in questa fase.

### Da fare
- Provare sul telefono in cantina; poi valutare **fase 2** (+/− giacenze — attenzione ai movimenti, lezione RETTIFICA fantasma) e **fase 3** (conta inventario). Vendita/scrittura da loc3/matrice resta esclusa.

## SESSIONE 2026-08-03 — Pubblicare i PDF sul sito dall'app (mattone M.J)

### Contesto
Marco: *"riusciamo a incollare un file su un ftp?"*, poi il vero bisogno: *"se devo aggiornare un menu sul sito possiamo farlo da app?"*. Il sito è un WordPress su hosting Aruba, ma i PDF pubblici (menu del pranzo settimanale, carta vini) sono **file statici in `www.tregobbi.it/privata/`**, caricati a mano col client FTP. L'app li generava già: mancava solo l'ultimo metro.

### Cosa è stato fatto
Mattone **M.J Pubblicazione web**: `ftp_publish_service.py` (backend, `ftplib` da stdlib — nessuna dipendenza nuova), router platform `/pubblicazione/`, componente `<PubblicaSulSito>` riusabile. Endpoint di pubblicazione **dentro i router dei rispettivi moduli** (pranzo, vini) che chiamano il servizio platform: regola 2 dell'architettura modulare, niente import tra router di moduli diversi.

### Le decisioni
1. **Nome remoto fisso** (`menu-pranzo.pdf`, `carta-vini.pdf`). Marco ha confermato che già oggi sovrascrive con nome fisso: il link su WordPress non va più toccato. Era la condizione perché l'automazione avesse senso.
2. **Upload atomico** (`.part` + RENAME). Senza, una linea che cade a metà lascia ai clienti un PDF troncato. Con il RENAME rifiutato su destinazione esistente (capita su certi server) si cancella e si ritenta.
3. **Solo la carta CLIENTE è pubblicabile.** Per `pdf-staff` non esiste endpoint di pubblicazione: la versione interna non deve poter finire su un server pubblico per distrazione. La generazione del PDF cliente è stata estratta in `_render_carta_pdf_cliente()` così download e pubblicazione usano lo stesso codice.
4. **Config in `.env`, niente hardcode**: host, utente, password, cartella e persino i nomi file sono variabili. Il servizio è `[core]`, i valori sono `[locale:tregobbi]`.
5. **Storico in `web_publish_log`** creata on-demand in `notifiche.sqlite3`: nessuna migrazione, zero rischio con le sessioni parallele in corso.

### Test
Tre suite con server FTP finti in sandbox (`claude/test_ftp_publish_mj*.py`): pubblicazione, sovrascrittura, nessun residuo, rifiuto dei file da 0 byte, errore di rete che ritorna esito invece di eccezione, storico, sonda di scrittura, utente in sola lettura smascherato, path traversal nel nome file. I due che contano: **con il server irraggiungibile a metà il PDF già sul sito resta quello buono**, e **con un server che rifiuta il RENAME per permessi il file pubblicato viene ripristinato** invece di sparire.

### Cosa ha trovato la review avversariale (tutto corretto prima del push)
2 bloccanti: il rollback del rename **cancellava il file vivo** lasciando il sito a 404 quando l'errore non era "destinazione esistente"; e `FTP_TLS=auto` ricadeva in chiaro anche su errore di login, **rispedendo la password vera in cleartext** su un server che invece parla TLS. Più: notifica di fallimento intestata a `dest_ruolo="admin"` che a un `superadmin` non arriva; `static/carta_vini.pdf` condiviso fra tutte le richieste (una generazione concorrente poteva riscriverlo mentre la pubblicazione lo leggeva); host/utente FTP leggibili da qualsiasi utente loggato; "Prova connessione" che passava anche con FTP in sola lettura.

**Falla pre-esistente chiusa per strada:** `static/` è servito senza auth e la carta vini **staff** ci veniva parcheggiata come `carta_vini_staff.pdf` — scaricabile da chiunque indovinasse l'URL (A4 aveva protetto l'endpoint, non il file). Ora cliente e staff ritornano bytes, niente file su disco.

### Da fare / attenzione
- **Sul VPS: cancellare `static/carta_vini.pdf` e `static/carta_vini_staff.pdf`** — i residui delle generazioni precedenti restano lì e sono pubblici finché non si eliminano.
- **Decisione aperta per Marco:** `GET /vini/carta/pdf` è tuttora **senza autenticazione** (chiunque scarica la carta cliente completa). Non l'ho toccato perché i bottoni la aprono con `window.open` senza token: metterci l'auth richiede passare da `?token=` come già si fa per `pdf-staff`. Da decidere.
- **Prima del push serve `npm run build`** (tocca il frontend), e **le variabili `FTP_*` in `.env` sul VPS**: finché mancano, il bottone appare disabilitato con scritto cosa manca. Servono host, utente, password FTP di Aruba e la cartella esatta (`FTP_DIR=/privata` o il path che il client FTP mostra come radice).
- **Verificare se Aruba accetta FTPS**: se sì, `FTP_TLS=1`. Con `auto` su hosting senza TLS **la password viaggia in chiaro**.
- Dopo il primo test reale: mettere il link fisso su WordPress (`/privata/menu-pranzo.pdf`, `/privata/carta-vini.pdf`) e non toccarlo più.
- Possibile passo successivo: pubblicazione automatica del menu quando si salva la settimana (`tasks_scheduler`). Non fatto: prima si guarda che il manuale funzioni.

## SESSIONE 2026-08-02 (bis) — Ordini ai fornitori: O3-O6 in un colpo

### Contesto
Marco carica i telefoni dei distributori che usa di piu' e dice: "tutto, nell'ordine che ti e' piu' semplice, iniziamo oggi finiamo oggi". Sui prezzi: "il prezzo e' gia' all'interno della madre, se ci sono sconti e' dentro" -> `EURO_LISTINO` e' gia' il netto, niente campo sconto, O7 rimandata.

### Cosa e' stato fatto
Migrazione 158 (`vini_ordini` + `vini_ordini_righe`), model, router `/vini/ordini`, pagina `OrdiniVini.jsx`, template WhatsApp configurabile, dashboard ridotta a riepilogo. **O2 assorbito in O6**: costruire i quick wins sul widget vecchio e poi rifarli nella pagina nuova lo stesso giorno non aveva senso.

### La cosa che ha cambiato il piano in corsa
La review avversariale ha trovato il rischio grosso: **i due sistemi d'ordine convivevano**. Un vino con pending aperto ha `STATO_RIORDINO='0'`, quindi ricompariva nella nuova lista "da ordinare" senza segnale -> doppio ordine; e confermando l'arrivo da entrambi i sistemi `QTA_TOTALE` veniva incrementata **due volte**. In piu', da quando la dashboard rimanda alla pagina nuova, i 2 pending residui non erano piu' chiudibili da nessuna schermata: mine pronte a sparare un carico fantasma. Il piano rimandava il travaso a UI verificata; erano 2 righe e 3 bottiglie, quindi ho scritto la **migrazione 159** e l'ho fatto subito.

### Decisioni
1. **Chiave di raggruppamento = `DISTRIBUTORE`** (testo sulla bottiglia), non il nome dell'anagrafica: c'e' un doppione reale (`Emanuele Poloni` / `Emanuele Polloni`, 20 e 27 vini) che avrebbe mandato le righe in una bozza invisibile dal gruppo in cui si e' cliccato.
2. **Qta nel carrello si sostituisce**, qta in ricezione sono **incrementi** con tetto al doppio dell'ordinato (60 al posto di 6 viene rifiutato).
3. **Ricevere una bozza e' vietato**: salterebbe `inviato` e quindi la data di partenza, cioe' il lead time.
4. **Vino cancellato in ricezione**: la riga NON viene marcata ricevuta. Meglio un ordine che resta `parziale` e si vede, che uno chiuso che dichiara arrivata merce mai caricata.

### Aggiunta a fine sessione — flag `attivo` sui distributori (mig 160)
Marco: "così posso togliere il flag a quelli inattivi da cui non sto comprando". Interruttore in Anagrafiche > Distributori, i non attivi spariscono dalla pagina Ordini. **Eccezione voluta:** se un distributore non attivo ha un ordine aperto resta visibile (in fondo, in corsivo) — nasconderlo renderebbe l'ordine irraggiungibile, lo stesso errore dei pending orfani.

### Da fare / attenzione
- **Prima cosa dopo il push:** aprire `/vini/ordini`. I 2 ordini travasati (SOGEGROSS, aprile e maggio) compariranno come **fermi da oltre 30 giorni** — vanno chiusi o annullati, e' merce vecchia.
- **Fondere `Emanuele Poloni` / `Emanuele Polloni`** in Anagrafiche > Distributori.
- **2 bottiglie disallineate** (il `DISTRIBUTORE` scritto sopra non combacia col fornitore della loro madre): id 1034 Franciacorta Blanc de Blanc, id 1313 Salento IGT Calafuria. Nessun cascade le raggiunge: producono un gruppo fantasma nella pagina Ordini. La Calafuria va decisa da Marco (SOGEGROSS o Poloni?).
- **Codice morto** in `DashboardVini.jsx` (modale ordine, ~145 righe) e endpoint pending senza gate di ruolo: censiti in `inventario_pulizia.md`, push dedicato.
- Testato end-to-end su copia del DB di produzione. Niente build (Vite serve i sorgenti), verifica con `@babel/parser`.

## SESSIONE 2026-08-02 — Ordini vini: il piano, e il primo pezzo

### Contesto
Marco: "dashboard vini, rivediamo un attimo i riordini per fornitore, devo avere un modo per lavorarci meglio, dammi proposte". Alla domanda su dove ordina davvero: **col rappresentante davanti, oppure mandando un messaggio WhatsApp**. Questa risposta ha deciso tutta l'architettura del piano: fornitore-centrico e WhatsApp-first, il vino e' una riga dentro un ordine e non l'unita' di lavoro.

### La ricognizione, prima delle proposte
Tre buchi nel sistema attuale:
1. **Non esiste il concetto di ordine.** Solo `vini_ordini_pending` con `UNIQUE(vino_id)`: una riga per vino, nessuna testata, nessuno stato, nessuna data di invio.
2. **Non esiste storico.** `conferma_arrivo_ordine_pending()` **cancella** il record quando la merce arriva. Impossibile sapere cosa si e' ordinato a un distributore, quando, e quanto ci ha messo ad arrivare.
3. **Due widget sovrapposti** in DashboardVini: "Riordini per fornitore" e "Vini in carta senza giacenza" hanno entrambi `+ ordina` ed entrambi raggruppano per distributore.

### Il numero che ha ribaltato l'ordine delle fasi
L'invio WhatsApp era fermo dal 2026-04-24 come "punto 7 differito" perche' mancava il telefono del rappresentante. Query sul DB scaricato dal VPS: il campo **esiste dalla mig 125**, ma e' compilato su **0 fornitori su 40**. Non era piu' un problema di schema, era data entry — quindi O1 diventa "rendere indolore riempire quei 40 contatti", non una rifinitura di fine piano.

Nella stessa ricognizione, due conferme che tolgono rischio: **1273/1275 bottiglie** (99,8%) risolvono `bottiglia -> madre -> fornitore_id`, e **40/40** distributori testuali matchano `vini_fornitori.nome`. Nessuna riconciliazione anagrafica da fare prima di partire.

### Cosa e' stato fatto (`[core]`)
- **`docs/modulo_vini_ordini.md`** — piano canonico O1–O7 (contatti, quick wins widget, schema ordini, composizione+ricezione, invio WA, pagina `/vini/ordini` fornitore-centrica, condizioni fornitore).
- **O1 implementato** — modalita' contatti in Anagrafiche > Distributori: edit inline, `Invio` scende alla riga sotto, barra di completezza, filtro "solo senza telefono".
- **Fix backend fuori piano** — il `PATCH /fornitori/{id}` lanciava il cascade sync a ogni chiamata: su una schermata di data entry sono ~120 riscritture di centinaia di bottiglie che non cambiano un valore. Ora parte solo se il patch tocca `nome` o `rappresentante_nome`, gli unici due campi del fornitore denormalizzati sulle bottiglie.

### Decisioni
1. **La pagina `/vini/ordini` viene DOPO il modello dati (O6 dopo O3/O4)**, non prima. Farla adesso significherebbe riscriverla.
2. **Telefono salvato come lo si scrive**, non normalizzato: `buildWaLink()` normalizza gia' all'uso, e un numero leggibile vale piu' di uno canonico. La cella segnala con ⚠️ quelli che `normalizePhone()` non sa interpretare.
3. **Colonne contatto non ordinabili** in modalita' contatti: ordinare su una colonna che si sta compilando fa saltare la riga a ogni Invio.
4. La whitelist dei campi che scatenano il cascade vive in `vini_anagrafiche_sync.py`, non copiata nel router: la fonte di verita' e' `_compute_synced_values()`, che sta li'.

### Da fare / attenzione
- **Niente build da lanciare** (verificato 2026-08-02): `frontend/dist/` non e' tracciato, `push.sh` non compila, il post-receive fa `npm install` solo se cambia `package.json` e riavvia `trgb-frontend`, che serve Vite. Verifica fatta con `@babel/parser` — un import rotto si vedrebbe solo a runtime, quindi aprire la pagina Distributori dopo il push.
- **Prima cosa dopo il push:** Marco riempie i 40 contatti. Senza quelli O5 (invio WhatsApp) non parte.
- **4 domande aperte** in fondo al piano, da chiudere prima di O4. La piu' pesante: il totale € dell'ordine va sul listino o sul netto scontato? Se i distributori applicano sconti fissi, `sconto_std_pct` va anticipato da O7 a O4.
- I numeri della ricognizione vengono dalla copia locale del DB: **riverificarli sul VPS** prima di partire con O2.

## SESSIONE 2026-08-03 — Intermittenti: rifinitura, flag unico, canale email dal gestionale

**Configurazione in Impostazioni, flag in Anagrafica.** I dati del datore sono una sezione della sidebar di `DipendentiImpostazioni.jsx`; flag, CF e codice comunicazione stanno nella scheda del dipendente. Backend: i tre campi in modello/SELECT/INSERT/UPDATE di `dipendenti.py`, con COALESCE su CF e codice comunicazione perche' un form che non li manda non azzeri il CF che arriva dai cedolini. Rimossi `PUT /intermittenti/lavoratori/{id}` e `set_lavoratore()`: un solo scrittore.

**Un solo flag (mig 161).** `trasmissione_telematica` significava gia' "intermittente": dati travasati su `intermittente`, casella vecchia tolta dall'anagrafica, colonna lasciata nel DB (niente DDL distruttivo).

**Canale email dal gestionale.** Config in `email_settings.json` del locale (+ .env fallback), password cifrata con chiave nel .env, tab Email in Impostazioni Sistema con destinatario di prova. Niente scrittura nel .env dall'app: si leggerebbe solo al restart, e il restart e' la finestra di corruzione SQLite.

**Multi-reparto (mig 162).** Marco lavora in sala e in cucina: caselle "Lavora anche in" in anagrafica + tabella `dipendenti_reparti`. Il punto vero non era il flag: il foglio mostrava i turni delle PERSONE del reparto, non i turni DEL reparto. Ora filtra per il reparto del TIPO di turno (`turni_tipi.ruolo` = `reparti.codice`), con rete di sicurezza per chi ha un reparto solo. Otto query aggiornate in `turni_service`, test end-to-end su copia del DB.

**Da fare:** `.env` del VPS con `TRGB_SECRET_KEY` (la genera il backend al primo salvataggio con password), poi CF azienda + email datore in Impostazioni Dipendenti, poi la verifica col consulente.

## SESSIONE 2026-07-30 — Intermittenti: le chiamate si comunicano dai turni

### Contesto
Marco chiede il modello per le chiamate degli intermittenti, poi: "vorrei che creassimo il sistema da abbinare al nostro sistema turni". Risposta chiave alle domande di scoping: **oggi quelle chiamate non vengono comunicate a nessuno**. Da qui la priorita' e anche il rischio (400-2.400 EUR per giornata omessa, non sanabile a posteriori).

### Il pezzo difficile: il tracciato
Del file XML **non esiste alcuna specifica pubblica**. Il campione del commercialista si e' rivelato la chiave: e' un XFA Adobe, e il suo bottone "Genera XML e invia via email" fa `<submit format="xml">`, quindi l'allegato che parte E' il packet `datasets` dell'XFA. Estratto con pikepdf: struttura esatta, e soprattutto il JavaScript interno del modulo, che vale piu' di qualsiasi guida (email obbligatoria con regex propria, `data_inizio >= data_fine` = errore quindi giornata singola con data fine VUOTA, max 10 righe, un modulo per email).

**Formato date `DD/MM/YYYY`**: dedotto dal `<bind><picture>` presente su tutti e 20 i campi data. Lo script del modulo confronta le date come ISO perche' legge `rawValue`, che e' ISO *in memoria*: non e' una contraddizione. Resta comunque un setting, non una costante.

### Cosa e' stato fatto (`[core]`)
Migrazione 156, `email_service.py` (M.D minimo), `uni_intermittenti_service.py`, `intermittenti_router.py`, pagina `Intermittenti.jsx`, checker M.F, doc `modulo_intermittenti.md`. Logica del generatore testata: sequenza degli elementi XML identica al campione reale, compattazione dei soli giorni consecutivi, split a 10, tutte le regole di validazione del modulo.

### Decisioni
1. **`intermittente` e' un campo NUOVO**, non un riuso di `a_chiamata` (che Marco ha confermato significare "extra del turismo"). Rinominare la semantica di una colonna viva e' il drift gia' costato caro.
2. **Invio manuale** in prima battuta (scelta di Marco): l'aggancio automatico a "Pubblica settimana" viene dopo.
3. **Le righe le ricalcola il server** dal periodo: il client non dichiara nulla al Ministero.
4. Turni `OPZIONALE` esclusi: comunicarli sarebbe dichiarare prestazioni che potrebbero non esserci.

### Rifinitura (stessa sessione, dopo la prima passata)
**Configurazione in Impostazioni, flag in Anagrafica** (richiesta di Marco). I dati del datore + stato SMTP sono una sezione nuova della sidebar di `DipendentiImpostazioni.jsx`; flag `intermittente`, CF e codice comunicazione stanno nella scheda del dipendente in Anagrafica. Backend: i tre campi aggiunti a modello/SELECT/INSERT/UPDATE di `dipendenti.py`, con **COALESCE** su CF e codice comunicazione perche' un salvataggio senza quei campi non azzeri il CF che arriva dai cedolini. Rimossi `PUT /intermittenti/lavoratori/{id}` e `set_lavoratore()`: un solo scrittore.

### Da fare / attenzione
- **`npm run build` non lanciato** (node_modules con binario rollup macOS) — obbligatorio prima del push.
- Serve `.env` con SMTP_HOST/PORT/USER/PASS, poi CF azienda + email in pagina, poi la spunta di chi e' intermittente e i codici comunicazione (li ha il consulente).
- **Verifica col consulente del tipo di contratto reale** prima di usarlo davvero: se sono extra del turismo la comunicazione non e' dovuta.
- Il Ministero non manda ricevute: primo mese in doppio binario col consulente.
- Trappola M.I trovata: `TextInput` passa a `onChange` il VALORE, non l'evento, ed e' controllato (`defaultValue` inutile).

## SESSIONE 2026-07-27 — La Lavagna: la Bacheca diventa un briefing di servizio

### Contesto
Marco: "dai un'occhiata alla bacheca nella homepage… al momento non viene utilizzata, ripensiamo al suo uso". Due risposte hanno cambiato il problema: **la Home non la apre nessuno con regolarità**, e la direzione voluta era la somma di briefing automatico + nota a frizione zero + feed unico.

Diagnosi: la Bacheca era l'unico blocco della Home che si riempiva solo con lavoro umano, circondato da card che si riempiono da sole (Alert, Selezioni, notifiche M.A). Per pubblicare servivano titolo + messaggio + destinatari + urgenza + scadenza in `/comunicazioni` — cinque campi per dire una cosa che in osteria si dice a voce. Vuota → non la guardi → non ci scrivi.

### Cosa è stato fatto (`[core]`)
Fatto prima un mockup HTML a parte per decidere se tenerla; approvato, poi implementata.

- **`app/services/lavagna_service.py`** — servizio platform che compone il briefing del turno: lede in italiano, tavoli da segnalare (allergie → occasioni → gruppi ≥8 → note, in quest'ordine), selezioni, turni, task, eventi, testo WhatsApp. Selezioni e alert **iniettati dal router**, non ricalcolati: dipendenza router → service, mai il contrario.
- **Endpoint** `GET /dashboard/lavagna` (separato da `/home` così la nota non ricarica tutto) e `GET/POST/DELETE /comunicazioni/nota`.
- **Frontend** `Lavagna.jsx` + `useLavagna.js`; innestato in **Home.jsx (v9.3)** e **DashboardSala.jsx (v5.3)**.
- **Schema:** soft-migration `ADD COLUMN` idempotente su `comunicazioni` (`tipo`, `data_riferimento`, `turno`), nessuna migrazione già girata toccata. Le 3 query della bacheca classica filtrano `tipo='bacheca'`.

### Decisioni prese (Marco ha detto "procedi", quindi le ho prese io — reversibili)
1. **Dove vive:** servizio platform in `app/services/`, non un modulo nuovo. È un aggregatore cross-modulo come `statistiche`, e CLAUDE.md §2 vuole i dati cross-modulo via servizio platform.
2. **La card Alert è stata assorbita** nello strato eventi: nella stessa colonna era un doppione concettuale.
3. **Anche in DashboardSala** — non era richiesto, ma con ruolo `sala` l'utente atterra lì e la Home non la vede mai: mettere il briefing solo nella Home significava non farlo vedere a chi serve. Sola lettura per la sala.

### Da fare / attenzione
- **`npm run build` non l'ho potuto eseguire**: il `node_modules` ha il binario rollup per macOS e la VM remota è Linux. Sintassi e identificatori verificati con `@babel/parser` sui 4 file (tutti OK), ma **la build va lanciata prima del push**.
- **Il bottone "Copia" non invia**: `wa.me` non funziona sui gruppi, prepara solo il testo negli appunti. Se si vuole l'invio vero serve un'altra strada (M.D email, o API WhatsApp Business).
- **Il problema vero resta aperto:** un widget migliore non crea il rituale di aprire la Home. La leva è portare il briefing dove lo staff già sta.
- Task manager e checklist: le tabelle locali sono vuote, quindi lo strato task non l'ho potuto vedere con dati veri — la query c'è ed è difensiva.
- Nome "La Lavagna": nativo d'osteria, ma da rivedere se il prodotto deve girare fuori da Tre Gobbi.

## SESSIONE 2026-07-25 — Verifica contenuti docs vs codice — Blocco 1 (vini, CG, menu carta, vendite)

### Contesto
Marco, primo giro di lettura sul wiki: "mi sembrano pieni di errori e non aggiornati". Vero — la conversione wiki aveva sistemato la struttura, non i contenuti. Avviata la verifica sistematica dei modulo_*.md contro il codice (4 verificatori in parallelo su snapshot fresco del repo). Il codice fa fede, sempre.

### Cosa è stato fatto (6 doc corretti in place, [core])
- **modulo_vini.md + widget_dashboard** — ~26 problemi: versioni ferme a 3.67 (reale 3.72/sistema 5.38), V-BUG1 dichiarato aperto ma chiuso da maggio, endpoint iPratico e carta-staff con path sbagliati, rotte carta bevande rimosse ancora documentate, ~25 endpoint vivi mai documentati (bulk, matrice, backup, pricing), payload conferma-arrivo sbagliato, pagine _legacy citate come vive.
- **modulo_controllo_gestione.md** — ~17 problemi: stati pagamento VECCHI ovunque (DA_PAGARE/… al posto dell'enum 8 valori), 3 endpoint rimossi documentati attivi, nav "3 tab" (reali 8), KPI dashboard obsoleti, riconciliazione banca/contanti/carta documentata "FUTURO" ma implementata, ~40 endpoint mancanti aggiunti (adeguamenti ISTAT mai documentati), versione 2.19→2.21.
- **modulo_menu_carta.md** — IL PEGGIORE: diceva ancora "Stato: PROPOSTA, niente codice" per un modulo in produzione da mesi. Sezione dolci assente, endpoint di fantasia mai esistiti, migrazione init sbagliata (097→098), route FE sbagliata. + modulo_pranzo.md (endpoint pdf-esterno, versioni).
- **modulo_vendite.md** — prefix chiusure turno sbagliato in tutta la tabella (reale /admin/finance/shift-closures, 11 endpoint riscritti con file:riga — chiude il gap CRIT-3/DH.4), endpoint admin_finance inesistenti, versione "v1.x" (reale corrispettivi 4.8), logica giorni chiusi obsoleta (fix V.1), path config pre-R6.5, nota id preconti volatili.
- Tutti e 6 con header **"Ultima verifica: 2026-07-25 (vs codice)"**, stato "parziale" dove restano zone non verificabili dallo snapshot (App.jsx, migrazioni, template PDF — dichiarate nell'header).

### Da fare / attenzione
- **Blocco 2** (prossimi): acquisti+fatture, ricette, banca, cucina/tasks. **Blocco 3**: prenotazioni+preventivi, clienti, dipendenti+turni, statistiche + spec_*.
- Le sezioni "parziale" si chiudono verificando App.jsx e migrazioni (bastano nel prossimo snapshot).
- Incoerenza segnalata: CorrispettiviAnnual.jsx presente su disco ma dichiarato rimosso in v4.0 (v. modulo_vendite §10.5) — candidato inventario_pulizia.

## SESSIONE 2026-07-24 — Docs → wiki completo (index, convenzioni, conversione, lint, archivi)

### Contesto
Marco porta il gist "LLM wiki" di Karpathy e chiede come applicarlo a TRGB. Deciso: per TRGB il problema non è l'accumulo ma navigabilità e coerenza → `docs/` diventa un wiki per convenzioni, senza riorganizzazioni. Poi "procediamo" su tutti e 4 i passi successivi.

### Cosa è stato fatto (docs + 2 file infra, [core])
**Fase 1 — fondamenta:**
- **`docs/convenzioni_wiki.md` (nuovo, ⚙ schema)** — 3 tipi di pagina (📓 log / 📄 wiki / ⚙ schema) + 4 regole: home=index, un fatto una pagina, link relativi, header di stato (`Stato` + `Ultima verifica`). Adozione opt-in stile M.I; vietato big-bang di rinomine. + regola log ~3 mesi e sezione Lint.
- **`docs/index.md` (nuovo)** — home del wiki: catalogo completo per argomento, una riga per pagina.
- **`docs/readme.md`** — §12 tabella docs → link a index.md.

**Fase 2 — conversione + lint + archivi + duplicazioni:**
- **14 pagine convertite** (header di stato + ~150 riferimenti testuali trasformati in link cliccabili): roadmap, refactor_monorepo, architettura_locale/mattoni/pattern, stack_tecnico, database, deploy, stato_pagamento_unificato, GUIDA-RAPIDA, controllo_design, checklist_visione_insieme, inventario_pulizia, styleguide. "Ultima verifica: —" (i contenuti NON sono stati riverificati sul codice: il trattino lo dice onestamente).
- **`scripts/docs_lint.py` (nuovo, solo stdlib)** — link relativi rotti in docs/+CLAUDE.md, pagine fuori da index.md, info pagine senza header. `--warn-only` per push.sh. Al primo giro ha trovato **4 link rotti veri** in sessione.md (home_per_ruolo/menu_carta rinominati, archivio spostato, memoria Cowork linkata come file) → fixati.
- **`push.sh`** — hook docs lint nel Guardiano L1 pre-push, warning-only MAI bloccante, skip silenzioso se python3/script mancano (`bash -n` ok). Primo pezzo di DH.7.
- **Log archiviati (~3 mesi vivi):** sessione.md 500→~250KB (sessioni ~39→59 + vecchie mappe pre-refactor superate → `archive/sessione_archivio_59.md`); changelog.md 700→~200KB (dic 2025–apr 2026 → `archive/changelog_archivio_2026-04.md`). File d'archivio con nota storica in testa; sezione "## Storico" con link in coda ai file vivi.
- **Duplicazione palette sanata** — era pure una CONTRADDIZIONE: styleguide (pre-sessione 28) diceva ancora `bg-neutral-100`, CLAUDE.md impone `bg-brand-cream`. Ora `styleguide.md` §Palette è canonica (tabella hex TRGB-02 + regola cream + nota storica sugli snippet); CLAUDE.md tiene link + minimo operativo. Stato pagina: `parziale` (onesto: gli snippet layout restano da aggiornare).
- **`readme.md` §9** — descrizioni moduli → tabella una-riga-per-modulo + link alle pagine wiki.
- **`CLAUDE.md`** — riga in §Ambiente: mappa docs = index.md, regole = convenzioni_wiki.md.

### Verifica
`python3 scripts/docs_lint.py` → ✅ 0 link rotti, index completo (l'albero locale simulava tutti i file del repo); `bash -n push.sh` ok; ogni link di index/convenzioni validato contro l'elenco reale dei file.

### Da fare / attenzione
- ⚠️ Dopo il push, primo `./push.sh` mostra l'esito del docs lint: 30 pagine risultano ancora senza header (info, non errore) — si convertono al primo tocco.
- Duplicazione residua: readme §11 tabella DB ↔ database.md (piccola, al primo tocco).
- `/guardiano lint` semantico (contraddizioni roadmap↔problemi, "Ultima verifica" stantia) resta concept.
- Le "Ultima verifica: —" si compilano quando si verifica DAVVERO una pagina sul codice.

## SESSIONE 2026-07-20 — Vini: Vista Sommelier v2.0 "banco di servizio" (V.22)

### Contesto
Marco: "Pagina sommelier, da rivedere … rivediamone il senso, così è inutilizzata, che idee abbiamo?". Proposte 3 direzioni con mockup HTML (banco di servizio / strumento di vendita / pre-servizio); Marco: "prova a svilupparlo così" → implementate 1+3 combinate (la 2, abbinamenti/da spingere, rinviata: richiede dati nuovi nel Menu Carta).

### Cosa è stato fatto ([core], modulo vini, chiude V.22/#136)
- **`CartaStaff.jsx` riscritto (v2.0)** — due modalità con switch in header:
  - **Preparazione**: checklist pre-turno client-side — ultima bottiglia (qta 1, ancora in carta), calici aperti (chiusura inline), frigo da rifornire (≤2 in frigo con stock altrove, dice da dove prendere).
  - **Servizio**: ricerca/filtri invariati + per riga "📍 prendi da" e azioni one-tap: Vendi −1 (VENDITA dalla locazione; picker inline se multiple; undo 10s = DELETE movimento, delta inverso) e toggle mescita (endpoint bottiglia-aperta, già aperto a sala). Nome vino → /vini/v2/bottiglia/:id.
- **`carta-staff/` endpoint**: `locazioni[]` con campo additivo `slot` (frigo|loc1|loc2|loc3) — serve al FE per indicare la locazione della vendita.
- **loc3/matrice esclusa dal one-tap** (drift celle): rimanda alla scheda col MatricePicker.
- **Semantica esauriti corretta su osservazione di Marco** ("se sono a 0 non sono in carta"): giusto — `load_vini_ordinati` filtra con `min_qta_stampa` (default 1), a 0 bt il vino sparisce da carta/QR da solo. Quindi niente "da non proporre": card ⚠️ solo per l'ultima bottiglia (quella SÌ ancora in carta), card 📦 separata per gli esauriti come promemoria riordino (in mescita = ancora visibile nei calici). Il badge Preparazione conta solo ultime+frigo.
- Docs: modulo_vini.md (tab + endpoint), roadmap V.22 ✅, changelog, versions vini 3.71→3.72.

### Verifica
py_compile router OK; parse JSX (esbuild) OK; verificato su codice: ordine movimenti DESC (l'undo aggancia il movimento appena creato), trailing slash solo su carta-staff/ (endpoint root), sub-path senza slash come da backend.

### Da fare / attenzione
- Provare in servizio vero: soglie (frigo ≤2, ultima bt) sono costanti in testa al file, facili da tarare.
- Parte "strumento di vendita" (da spingere + abbinamenti piatto→vino dal madre): da valutare come iterazione, richiede campo abbinamenti nel Menu Carta (cross-modulo via servizio platform).

## SESSIONE 2026-07-19 (ter) — Fix schema tasks.sqlite3 (mig 155) — segue menu Estate

### Contesto
Generando i MEP dell'edizione Estate 2026, `POST /menu-carta/editions/{id}/generate-mep` → 500 `table checklist_template has no column named livello_cucina` (journalctl letto da Marco via ssh).

### Diagnosi
- Il `tasks.sqlite3` vivo (`locali/tregobbi/data/`, 98KB) è un **DB ricreato da `init_tasks_db()`** con schema pre-088: quasi certamente durante l'incidente S60-INC1 (inizio maggio) il file non fu spostato da `app/data/` (oggi non esiste più) e l'init ne creò uno vergine nel path canonico.
- La 088 (`livello_cucina` su 3 tabelle) è **marcata applicata** → non rigira. Rotti da maggio, silenziosamente: generatore MEP carta e `POST /tasks/templates` (creazione template da UI).
- **Perdita dati constatata: 0 template nel DB vivo** — MEP fissi mig 097 e checklist HACCP di aprile persi, backup fuori retention. → `problemi.md` TASKS-1.

### Fix (2 file, [core])
- `app/migrations/155_selfheal_tasks_schema.py`: self-heal idempotente `livello_cucina` + indici su checklist_template / checklist_instance / task_singolo (regola: mai modificare una migrazione già girata → nuova migrazione).
- `app/models/tasks_db.py` v1.3: CREATE difensivi allineati post-088 + mappa `HEAL_COLUMNS` con self-heal post-CREATE. Lezione generalizzata: ogni futura ADD COLUMN su tasks.sqlite3 va replicata nell'init.

### Verifica
Sandbox: DB ricreato con schema v1.2 identico al prod → 155 run 1 (3 tabelle toccate) + run 2 (0 toccate) → INSERT identico a quello del generatore MEP passa; init v1.3 testato su DB fresco e su DB vecchio (self-heal). py_compile ok.

### Dopo il push
1. La 155 parte al boot → 2. Marco: Estate 2026 → "⚙ Genera MEP cucina" (ora crea 5 template, partita Dolci compresa) → 3. Task Manager → Template: attivarli. 4. Decidere su TASKS-1 se ricreare i MEP fissi/HACCP di aprile (docx `Checklist_Cucina_Primavera_2026` come riferimento).

## SESSIONE 2026-07-19 (bis) — Menu Carta: Estate 2026 in carta + sezione Dolci

> (Sezione riscritta: era stata sovrascritta da una sessione parallela. Il codice è nel push `b8c96816` delle 18:07.)

### Contesto
Marco: "dobbiamo inserire il menu estate" + PDF `menulugagoset2026web.pdf` (lug-ago-set 2026). Confermato: formaggi fuori carta, edizione direttamente `in_carta`, sezione Dolci nuova.

### Cosa è stato fatto
- **[core] Sezione 'dolci'**: `menu_carta_router.py` v1.2 (`SEZIONI_VALIDE`, 3 CASE SQL, `PDF_SEZIONI_ORDER`, `SEZIONE_TO_PARTITA` → partita MEP "Dolci") + `MenuCartaDettaglio.jsx` v1.4 (`SEZIONI_ORDER`).
- **[locale:tregobbi] Migrazione `154_seed_menu_estate_2026.py`** (`TRGB_SPECIFIC`, idempotente, pattern 100): 20 ricette skeleton nuove (di cui 5 dolci, senza items — le rifinisce Marco dal modulo Ricette); archivia Primavera, crea "Estate 2026" `in_carta` (1/7→30/9) con 44 publications e 2 degustazioni. Prezzi: vitello 20→22, ossobuco 24→26, tè 8→10. Rinomine via `titolo_override` ("I salumi misti dell'osteria", "Fettuccine all'Alfredo se fosse nato a Bergamo"), descrizioni cambiate via `descrizione_override`.
- Docs: `MIGRATIONS_TRGB.md` (+154), changelog, versions menuCarta 1.1→1.2.

### Verifica
Sandbox: 098+100+154 due volte (idempotenza, vincolo unique in_carta, conteggi 9/7/1/8/7/5/5/2, primavera intatta). **In produzione**: `/menu-carta/public/today` serve Estate 2026 completa (verificato dopo il push).

### Da fare / attenzione
- ⚠️ Allergeni piatti nuovi solo dove evidenti (Battuta e Solero vuoti) — verificare da app.
- Ricette nuove senza ingredienti → food cost non calcolabile finché non popolate.
- MEP estate: bloccato dal 500 di cui sopra → risolto nella sessione (ter).

## SESSIONE 2026-07-19 — Rettifica preconti marzo–luglio (solo dati, VPS)

### Contesto
Marco: "ne sono stati fatti troppi" — rettificare/eliminare parte dei preconti **mantenendo le quadrature** (contanti abbassati dello stesso delta).

### Cosa è stato fatto
- **Export Excel** dei 210 preconti (2/3 → 17/7, €30.406 totali) con colonne ELIMINA / NUOVO IMPORTO; Marco l'ha compilata → 116 rettifiche richieste (0 = elimina riga).
- **Script `scripts/rettifica_preconti_2026-07.py`** (convenzione bonifiche in `scripts/`): dry-run di default, `--apply` con backup WAL-safe via sqlite backup API, validazione id+importo atteso (abort su mismatch), abort su contanti negativi, transazione unica. Per ogni chiusura coinvolta: preconti ridotti/eliminati e `contanti` + `totale_incassi` abbassati dello stesso delta → differenza di quadratura invariata (verificato su copia locale: 96 chiusure modificate, 0 quadrature alterate).
- **2 cap** per non mandare i contanti in negativo: 24/4 cena preconto 130→10 (non 0), 11/6 cena 120→30 (non 0) — entrambe chiudono a contanti 0.
- **1° dry-run VPS fallito su 4 id** (238, 287-289): le chiusure 19/6 cena e 11/7 cena erano state rieditate dalla UI dopo l'ultimo sync — l'update chiusura fa DELETE+reinsert dei preconti → **id rigenerati**. 3 rettifiche risultavano già fatte a mano da Marco → tolte dallo script; il T10 dell'11/7 rimappato sul nuovo id 303.
- **✅ Applicato sul VPS 2026-07-19 12:27** — 113 preconti su 95 chiusure, riduzione totale **€12.082** (mar 3.426 / apr 2.185 / mag ~3.032 / giu ~2.199 / lug 1.240). Preconti rimasti: 169 per €17.544. Backup: `admin_finance.sqlite3.prev-rettifica-preconti-20260719-122719`.

### Note
- Solo dati (`admin_finance.sqlite3` sul VPS): nessun restart backend. Il DB locale si riallinea al prossimo push (push.sh scarica i DB dal VPS).
- ⚠️ Lezione: gli id di `shift_preconti` (e `shift_spese`, `shift_checklist_responses`) sono **volatili** — il salvataggio di una chiusura dalla UI li cancella e reinserisce. Mai costruire rettifiche su id presi da uno snapshot senza rivalidarli sul DB vivo (lo script lo fa: per questo si è fermato).

---

## SESSIONE 2026-07-18 (quater) — Vini 3.71: fix RETTIFICA fantasma da modifica giacenze

### Contesto
Marco: "oggi sono state caricate delle bottiglie tramite la giacenza, ma non crea il movimento..possibile? credevo fosse stato gia corretto questo bug". Il fix 3.62 (giugno) c'è ed è attivo — questo è un **secondo bug sotto**, presente dal commit iniziale del DB cantina (dic 2025).

### Diagnosi
- Flusso PATCH giacenze (`update_vino_magazzino` nel router): PRIMA `db.update_vino` aggiorna le QTA e ricalcola QTA_TOTALE, POI chiama `registra_movimento(RETTIFICA, qta=qta_dopo)`. Ma `registra_movimento` calcola `delta = qta - qta_attuale` leggendo la giacenza dal DB **in quel momento** — già aggiornata → `delta = 0` → INSERT saltato dal guard `if delta != 0`. Nessuna eccezione → nessun warning journalctl (il log 3.62 copre solo le eccezioni). Giacenza salvata, storico muto, zero tracce.
- Bug collegato scoperto durante la diagnosi: l'INSERT salvava `abs(delta)` come qta anche per RETTIFICA, mentre replay giacenza-storica e `delete_movimento` interpretano la qta di una RETTIFICA come **valore assoluto**. Rettifica 10→7 dal form → salvava qta=3 → replay "giacenza := 3".

### Fix (vini 3.71)
- `registra_movimento`: nuovo param opzionale `qta_precedente` — baseline esplicita del delta per RETTIFICA quando il chiamante ha già aggiornato il DB. Il router PATCH passa `qta_precedente=qta_prima`.
- INSERT movimento: per RETTIFICA salva `nuova_qta` (assoluto) invece di `abs(delta)`. CARICO/SCARICO/VENDITA invariati (lì coincidono).
- Bonus ripristinato: l'auto-reset `STATO_RIORDINO` su "RETTIFICA in salita" (vini 3.61) ora scatta anche dal PATCH giacenze (prima mai, delta era sempre 0).

### Verifica
Suite locale su DB isolato (stub `locale_data_path` + schema minimale `vini_bottiglie`): flusso PATCH completo → RETTIFICA registrata con qta assoluta; rettifica form 10→7 salva 7; no-op non genera movimento; CARICO invariato; azzeramento (caso 3.62) registra qta=0; replay giacenza-storica chiude a drift 0; entrambi i file compilano.

### Note / limiti
- I movimenti persi oggi non sono ricostruibili (mai scritti): se serve traccia, RETTIFICA manuale dal form.
- Restano senza movimento per design: celle matrice (QTA_LOC3) e giacenze iniziali di una nuova annata → aggiunto in `problemi.md` come punto aperto da decidere con Marco.

### File
`app/models/vini_magazzino_db.py`, `app/routers/vini_magazzino_router.py`, `frontend/src/config/versions.jsx` (3.70 → 3.71). **DA PUSHARE** (insieme a sotto-categorie 3.70).

---

## SESSIONE 2026-07-18 (ter) — Carta Bevande: caricamento Tè e Tisane

### Contesto
Marco porta la lista tè+tisane del fornitore (spunta = presente in casa): "sistemami questa lista per poterle caricare in carta".

### Cosa è stato fatto
- **Lista pulita**: solo voci con spunta → **7 tisane + 12 tè**. Fuori: English Breakfast, Gyokuro Okabe (non presenti), Nearly Grey (FINITO), doppione Sun Rouge. Tolte note magazzino ("1 aperta"…) e numeri pagina; refusi corretti (aromatico, Shizuoka, Fukuroi, Tokushima→Tokunoshima).
- **Fix import testo (`CartaSezioneEditor.jsx` v1.3-panel)**: `importColumns` include anche le textarea (descrizione/ingredienti), esclusa solo `note_interne` — prima il bulk-import di tè/tisane perdeva le descrizioni (il BE le accettava già). Colonne birre invariate. ⚠️ Partito dentro il push `3a8b774c` (audit dropdown) che non lo cita nel messaggio — v. changelog.
- **TSV consegnati e importati da Marco**: `tisane_import.tsv` (Nome/Categoria/Ingredienti/Prezzo) e `te_import.tsv` (Nome/tipologia/Descrizione/Paese/Prezzo — tipologia = value del select: nero/verde/oolong/rosso). **Prezzo 10 € su tutte le voci.**

### Note
- Milky Oolong e Lapsang Souchong senza `paese_origine` (assente nell'originale) — completare a mano se serve in carta.
- ⚠️ **Conflitto docs tra sessioni parallele**: la sessione Utenze ha riscritto `sessione.md` partendo da una copia stale, cancellando i blocchi del 18/7 (audit dropdown + distillati). Recuperati da git HEAD e rimessi qui sotto. Se si lavora in parallelo: rileggere i docs subito prima di scriverli.

---

## SESSIONE 2026-07-18 (bis) — Audit menu a discesa header

### Contesto
Marco: "controllo menu a discesa, a me sembra che manchino dei tasti". Confronto sistematico `modulesMenu.js` (config del dropdown header + Home) contro le sub-nav di tutti i moduli e le route di `App.jsx`.

### Cosa è stato fatto
- **5 voci mancanti aggiunte a `modulesMenu.js`**: Vini → "Sommelier" (/vini/carta-staff) e "Anagrafiche" (/vini/anagrafiche, admin); Acquisti → "Pro-forme" (/acquisti/proforme, admin); Controllo Gestione → "Batch" (/controllo-gestione/batch-pagamenti) + ordine voci riallineato alla nav; Statistiche → "Prodotti" (/statistiche/prodotti).
- **`modules.json`**: aggiunta sub-key `vini.anagrafiche` (superadmin/admin) — senza, il fallback di `canAccessSub` avrebbe mostrato la voce anche a sala/sommelier che non possono aprire la pagina (route protetta da sub=settings).
- Verificati e risultati GIÀ allineati: vendite, flussi-cassa, prenotazioni, clienti, dipendenti, tasks, ricette (il dropdown ricette è volutamente più ricco della nav: Selezioni, Menu Pranzo, Matching).
- Nessun bump versione (solo menu). Sintassi verificata: `node --check` OK, JSON valido.

### Note / decisioni aperte
- **Incoerenza preesistente da decidere**: `ViniNav` mostra "Anagrafiche" anche a sommelier ma la route è admin-only (sub=settings) → tasto cieco per sommelier. Aprire ai sommelier o togliere dalla nav?
- `controllo-gestione.confronto` sopravvive in modules.json (pagina rimossa) — innocuo, non toccato.

### Da fare al push
Entra nel prossimo `./push.sh` insieme a vini 3.69. Post-push: aprire il menu header e verificare le 5 nuove voci (con utente admin si vedono tutte; con sala NON si devono vedere Anagrafiche/Pro-forme).

---

## SESSIONE 2026-07-18 — Carta Bevande: distillati (fix #31, import select, caricamento whisky+grappe)

### Contesto
Marco apre il form "Nuova voce" nella sezione Distillati della carta e la pagina crasha: "Qualcosa è andato storto — Minified React error #31 … object with keys {value, label}".

### Cosa è stato fatto
- **Fix crash (`FormDinamico.jsx` v1.3)**: il seed di distillati e tè (`app/models/bevande_db.py`) definisce le options dei select come oggetti `{value, label}`, ma FormDinamico renderizzava `{opt}` direttamente → React #31. Ora `optValue`/`optLabel` normalizzano entrambi i formati (stringa e oggetto). ⚠️ Il fix è partito dentro il push `695e6270` ("RC.1.fix + V.1") che NON lo cita nel messaggio di commit — annotato qui per tracciabilità.
- **Import testo con tipologia (`CartaSezioneEditor.jsx` v1.2-panel, push `c1930519`)**: `importColumns` non filtra più i campi select — prima il bulk-import creava voci senza tipo, da correggere a mano. Il valore incollato deve combaciare col `value` delle options (es. "Grappa", "Whisky").
- **Ricerca prezzi di mercato** (web, shop IT/EU + whiskybase) per i 17 whisky di Marco → prezzi a dose 40 ml per fascia osteria (coeff. ~3-3,5 su retail, ridotto per le rarità). Note: gli indie 2006/1997/1998 sono G&M Connoisseurs Choice fuori catalogo (valore di sostituzione); Malt Fusion 1994 e Bowmore 1996 sono Moon Import da collezione (250-400 € bottiglia).
- **Caricate 29 voci in sezione Distillati** via import testo (TSV 5 colonne: tipologia, regione, produttore, nome, prezzo): 17 whisky (8-35 €) + 12 grappe (6-9 €). Decisioni Marco: As We Get It 14 €, Yushan scambiati (Signature 12, Blended 10), Classic Laddie corretto a 50% (il 47% era refuso), Nonino "8 anni" non "years".

### Sotto-categorie da Impostazioni (vini 3.70, DA PUSHARE)
Marco (giustamente): basta hardcode. Fonte di verità = options del select tipologia nello schema_form; l'ordine delle options è l'ordine dei gruppi in carta. Nuovo `PUT /bevande/sezioni/{key}/tipologie` (rename propagato alle voci, delete bloccato con 409 se in uso — lezione rename-stati), helper `tipologie_order_from_sezione()` nel service, `tipologie_order` nel payload pubblico, blocco "Sotto-categorie" in Impostazioni → Ordinamento Carta (`TipologieBevEditor.jsx` nuovo). Rimosse le costanti `_TIP_ORDER`/`TIPOLOGIA_ORDER` introdotte in mattinata.
Push: `./push.sh "[core] carta bevande: sotto-categorie gestibili da Impostazioni (endpoint tipologie + editor UI), ordine gruppi da schema, zero hardcode (vini 3.70)"`
Post-push: Impostazioni → Ordinamento Carta → blocco Sotto-categorie (Distillati e Tè); provare riordino e verificare la carta pubblica; provare rinomina su tipologia usata e controllare che le voci seguano. NB sessione parallela: nessun conflitto — verificato con git diff che le modifiche tè/tisane/import-textarea restano intatte.

### Dosi di riferimento (per food cost distillati)
Dose standard 40 ml → ~17 dosi da bottiglia 700 ml (12 da 500 ml); 30 ml come dose degustazione per bottiglie rare (Bowmore '96, Malt Fusion '94: valutare doppia dose in carta).

### Note tecniche
- L'estensione Claude-in-Chrome non è collegata (Marco usa Safari) e il computer-use su browser è solo read → il paste dell'import l'ha fatto Marco a mano dal file `import_distillati.tsv` preparato in sessione.
- Prossima volta che si tocca la carta: verificare che anche la sezione Tè (stesso schema options a oggetti) funzioni — il fix #31 la copre già.


### Aggiunta in giornata (stessa sessione)
- **Amari & Liquori**: ricerca prezzi retail per 15 amari di Marco → prezzi carta 4-6 € a dose 40 ml; TSV `import_amari.tsv` consegnato (colonne: nome, produttore, regione, prezzo). Nota: Il Carlina è di Torino (Piazza Carlina), non Cuneo — da verificare su etichetta.
- **Carta raggruppata per tipologia (vini 3.69, DA PUSHARE)**: `BevTabella4Col` in `CartaClienti.jsx` (v2.4) raggruppava per regione → ora per tipologia con ordine canonico Grappa→Rum→Whisky→Cognac→Altro; senza tipologia (amari) tabella piatta. Backend `carta_bevande_service.py` (v1.2) allineato allo stesso ordine (prima alfabetico, "Altro" apriva la carta). ⚠️ `TIPOLOGIA_ORDER` (FE) e `_TIP_ORDER` (BE) da tenere allineati tra loro e col seed.
- **Liquori & after-dinner**: prezzati altri 10 liquori (4-6 € a dose; eccezione Nonino GingerSpirit 50%: bottiglia ~115 €/500ml → 12 € a dose). TSV `import_liquori.tsv` consegnato, stessa sezione Amari & Liquori. Note: Limoncello di Capri oggi imbottigliato a 32% (Marco ha scritto 30%, verificare etichetta); Drambuie 6 €.
- **Gin & Vodka (mig 153)**: prezzati 12 gin (liscio 7-9 € / G&T 10-12 €, Sabatini ZERO analcolico G&T 8 €) e 2 vodka (7 €). Per caricarli: mig 153 aggiunge tipologie Gin/Vodka e campo prezzo_label allo schema distillati del DB vivo (+seed v1.3 per DB nuovi); ordine gruppi carta esteso Grappa→Rum→Whisky→Gin→Vodka→Cognac→Altro. Doppio prezzo gin via prezzo_label ("liscio 8 · G&T 11"). TSV `import_gin_vodka.tsv` (6 colonne) consegnato — importare DOPO il push. Nota: Sipsmith è 41,6% (il 46% era refuso); Gin Heart e OriGine introvabili online → prezzo stimato su bottiglia ~35-40 €.
- Push da fare: `./push.sh "[core] carta: gruppi per tipologia FE+BE + tipologie Gin/Vodka + prezzo_label form distillati (mig 153, vini 3.69)"` — post-push ricaricare la carta pubblica e verificare gruppi Grappa/Whisky in Distillati e tabella piatta in Amari.

---

## SESSIONE 2026-07-17 (quater) — Utenze: fix multi-layout + ri-analisi

### Contesto
Marco ha caricato le 16 bollette 2026 in pagina: alcune con problemi. Diagnosi sui PDF (girati in chat): 4 forniture reali (luce 210000714820, luce secondaria 210002323473 POD ...128 consumo zero, gas 210000749330, gas secondario 210000750924) e storico gas su pagina variabile (p3 O p4).

### Fix (dettaglio nel changelog)
Parser per-marker invece che per-pagina-fissa; "Stimata" assente = zeri; consumo zero = nota unica al posto di 13 warnings. `POST /bollette/{id}/riparse` + FE: grafici per fornitura (POD in etichetta), 🔄 singola e "🔄 tutte", ⚠️ tooltip. 16/16 PDF puliti, e2e completo in sandbox (192 righe serie, lug 2024 → giu 2026).

### Da fare al push
`./push.sh "[core] Utenze: parser multi-layout (storico p3/p4, consumo zero, 4 forniture) + riparse endpoint + grafici per fornitura"`. **Post-push: aprire Utenze → cliccare "🔄 tutte"** per completare le bollette importate col parser vecchio (lo storico mancante arriva da lì). Poi verificare: 4 card KPI, grafici etichettati per POD/PDR, gas secondario con serie.

---

## SESSIONE 2026-07-17 (ter) — Analisi Utenze U3+U4: pagina + alert

### Contesto
Prosecuzione della sessione utenze: U1+U2 (parser+mig 151+router) pushate e verificate live (endpoint 401 = montati). Marco: "vai" → U3+U4.

### Cosa è stato fatto
- `ControlloGestioneUtenze.jsx` (nuova, M.I primitives + PageLayout): upload/drag&drop con preview→conferma, KPI cards, 3 grafici Recharts (fasce luce, gas rilevato/stimato, potenza vs impegnata), tabella bollette con link fattura. Route + tab 💡 nav CG + modulesMenu + bump CG 2.21. esbuild parse OK su tutti i file toccati.
- `GET /utenze/bollette` aggiunto al router (serviva per la tabella).
- 2 checker M.F in `alert_engine.py`: `utenze_scadenza_condizioni` (60gg default; con le bollette attuali scatterà ~1 ottobre per la scadenza 30.11.2026) e `utenze_consumi_stimati` (30% default; scatterà SUBITO dopo il primo run: ultima gas al 45,3%). Soglie da Impostazioni → Notifiche. Testati in sandbox con DB reale simulato: notifiche e urgenze corrette.
- Mig 152: seed alert_config (idempotente, INSERT OR IGNORE su notifiche.sqlite3).
- Nota tecnica: per `utenze_consumi_stimati` la colonna `soglia_giorni` di alert_config è usata come SOGLIA PERCENTUALE (documentato nel docstring e in mig 152).

### Da fare al push
`./push.sh "[core] CG 2.21 Analisi Utenze U3+U4 — pagina FE (upload+KPI+grafici) + 2 checker M.F + mig 152 seed alert_config"`. Post-push: Ctrl+Shift+R, aprire Controllo Gestione → tab Utenze → caricare le 2 bollette PDF (luce 526509846068 + gas 526509036373) e verificare KPI/grafici/aggancio fattura. Attendersi la notifica 🔥 autolettura gas al primo run dei checker.

### Il modulo Utenze è COMPLETO (U1-U4)
Fuori scope rimasti (spec §9): parser altri fornitori (fallback form manuale NON ancora implementato — se serve, sessione dedicata), bollette acqua/telefono, confronto offerte automatico.

---

## SESSIONE 2026-07-17 (bis) — Analisi Utenze U1+U2 (spec_utenze.md)

### Contesto
Marco: dai dati FIC sulle utenze si ragiona poco → gira i 2 PDF bolletta A2A (luce 526509846068, gas 526509036373). Verificato che il PDF contiene dati decisionali assenti dall'XML SDI (fasce, letture, potenza, spread, scadenza condizioni, storico 18 mesi). Spec scritta e approvata (`docs/spec_utenze.md`), classificazione [core], modulo controllo_gestione.

### Cosa è stato fatto (U1+U2 backend completi)
- `app/services/utenze_parser.py` — parser A2A luce+gas, pattern elab_parser. Validato sui 2 PDF reali: **zero warnings**, sanity check aritmetici OK (fasce sommano al totale, storico 18/18 mesi, potenza 12 mesi).
- `app/migrations/151_cg_utenze.py` — 3 tabelle `cg_utenze_*` in foodcost.db, idempotente.
- `app/routers/cg_utenze_router.py` — upload (preview + archivio PDF), conferma (scrive + aggancia `fe_fatture` via numero bolletta; retro-aggancio pregressi), dashboard KPI, serie consumi, dettaglio/delete bolletta. JWT ovunque.
- `main.py` + `core/moduli/controllo_gestione/module.json` — router registrato (R8).
- Test e2e su DB temporaneo: migrazione 2x, conferma entrambe le bollette, doppione→409, upsert protetto (bolletta vecchia non sovrascrive), retro-aggancio verificato. Numero bolletta = `fe_fatture.numero_fattura` confermato su dati reali (gas → id 7032).

### Numeri emersi (bollette Tre Gobbi)
Luce: 66.499 kWh/anno, €23.089/anno, all-in 0,347 €/kWh, potenza 30 kW vs max 27,3. Gas: 5.106 Smc/anno, €6.016/anno, 45,3% consumo stimato. **Scadenza condizioni 30.11.2026 per entrambi** → alert M.F in U4.

### Da fare al push
`./push.sh "[core] CG Analisi Utenze U1+U2 — parser bollette A2A luce+gas, mig 151 cg_utenze_*, router upload/conferma/dashboard (spec_utenze.md)"`. Post-push: verificare in /docs FastAPI che gli endpoint `/controllo-gestione/utenze/*` ci siano; la mig 151 gira al boot.

### Prossime fasi
U3 pagina FE `ControlloGestioneUtenze.jsx` (tab 💡 in nav CG + modulesMenu, upload zone, KPI, grafici fasce/potenza/gas). U4: 2 checker M.F (`utenze_scadenza_condizioni` 60gg, `utenze_consumi_stimati` 30% — soglie in config, NON hardcoded).

---

## SESSIONE 2026-07-17 — Fix Cantina v2: madri con tutte le annate (vini 3.68)

### Contesto
Marco: "vino id 1181 dovrebbe avere madre m0913; ma sotto quella madre vedo solo la 1287". Verifica su DB: il link c'era (1181 Lugana I Frati 2024, giacenza 0 → madre 913; 1287 = annata 2025, giacenza 3). Il problema era in CantinaV2: `groupByMadre` girava sulle bottiglie GIÀ filtrate, e col default "solo giacenza positiva" un'annata esaurita spariva silenziosamente dalla madre — sembrava un `madre_id` rotto.

### Cosa è stato fatto (`frontend/src/pages/vini/v2/CantinaV2.jsx`)
- **Vista madri**: i filtri decidono QUALI madri appaiono (almeno un'annata passa i filtri), ma ogni madre mostra SEMPRE tutte le sue annate (`madriTutte` = groupByMadre sul dataset completo; `madriVisibili` = filtro per id). Contatore "N madri · M annate" allineato a ciò che è renderizzato.
- **Scheda madre** (`openMadre`): lookup su `madriTutte` — si apre sempre con tutte le annate, anche via deep-link `?openMadre=N` da una bottiglia nascosta dai filtri (prima il deep-link falliva silenziosamente se la madre era tutta esaurita).
- Annate con giacenza 0 rese in `opacity-60` nella card madre (visibili ma riconoscibili come esaurite).
- Bump vini 3.67 → 3.68 in `versions.jsx`.
- Verifica: esbuild parse OK.

### Da fare al push
`./push.sh "[core] vini 3.68 — Cantina v2: vista madri mostra sempre tutte le annate (fix annata esaurita sparita dalla madre col filtro giacenza)"`. Post-push: Ctrl+Shift+R, aprire Cantina v2 → vista Madri → M0913 deve mostrare 2024 (esaurita) + 2025.

---

## SESSIONE 2026-07-12 — Audit completo modulo Vini + fix (vini 3.67)

### Contesto
Marco: "Audit completo modulo vini" → audit read-only (3 agenti paralleli su BE/FE/docs + verifica manuale riga-per-riga dei findings gravi), report consegnato. Poi "sistema" → applicati i fix sicuri; lasciate fuori le decisioni PO.

### Cosa è stato fatto
- **Fix dei findings** (dettaglio nel changelog di oggi): B1 boot-crash DB vergine (guardia sui bulk-fix `vini_bottiglie` nell'init), A1 rollback→410 Gone, A2 backup/restore WAL-safe + tenant-aware, A3+M1 init riscritto S52-1 senza zombie (chiude il residuo rinviato della sessione 10/07 sera-3), A4 auth pdf-staff/carta-cantina, M2 PRAGMA standard, M3 reset senza orfani, M4 ensure_defaults run-once, M7/M8/M9/M11 fix UI, print debug rimosso.
- **Verifiche**: py_compile su tutti i .py; esbuild su tutti i .jsx/.js; smoke test funzionale dell'init su DB vergine (prima crashava, ora boot OK) e su DB post-cutover (zombie non ricreata, bulk-fix applicato, doppio boot idempotente).

### Findings NON fixati (aperti)
- `/vini/carta/pdf` e `/docx` senza auth: intenzionale per QR? Se no, chiudere (scrivono anche file in static/ a ogni hit anonima).
- V-H.I cleanup legacy (4 file `*_legacy.jsx` + MagazzinoSubMenu.jsx, 2.546 righe morte): finestra aperta dal 15/06, farlo in R7.
- Doppione `/vini/{id}/movimenti` (v1, senza `prezzo_unitario`) vs `/vini/magazzino/{id}/movimenti`: chi passa dal v1 non salva lo snapshot prezzo.
- Docs in drift: database.md pre-cutover, refactor_anagrafiche_vini.md dichiara ancora "fase 8-10 da fare", sessioni vini 3.63→3.66 mai documentate (fix calici di inizio luglio).
- Bonifica FK sul VPS (script del 10/07): esecuzione non ancora confermata nei docs — ora che l'init non ricrea più la zombie, dopo lo script il DB resta pulito davvero.

### File modificati (13)
main.py · app/models/vini_magazzino_db.py (init riscritto) · vini_settings.py · routers vini/anagrafiche/cantina-tools · services/vini_widget_settings_service.py · FE: ViniImpostazioni, DashboardVini, CartaVini, SchedaMadreV2, modulesMenu.js, versions.jsx (vini 3.67)

### Da fare al push
`./push.sh` (o /guardiano push) con messaggio proposto: `[core] vini 3.67 — hardening audit: init S52-1 senza zombie + fix boot DB vergine + rollback rimosso + backup WAL-safe + auth pdf-staff/carta-cantina + fix UI`. Post-push: Ctrl+Shift+R e verificare anteprima carta in Impostazioni (iframe ora autenticato), widget Riordini in Dashboard (badge stati), backup/restore da Impostazioni.

---

## SESSIONE 2026-07-10 (sera, 3a parte) — Audit Sessione 3: bonifica FK orfane

### Decisioni Marco
- cg_entrate (65 incassi, €58k, link banca morto): **lasciare invariati** (foreign_key_check li segnalerà ancora, ok).
- Tabelle morte: **DROP** dopo il re-point.

### Cosa è stato fatto (testato su copie fresche `claude/fresh/`)
- Forensica read-only sui dati del 10/07 19:38: ipratico 1264 orfani ma tutti i vino_id validi in vini_bottiglie (FK impossibile cross-db); vini_magazzino 161 violazioni (movimenti 113, prezzi 47, matrice 1) tutte rimappabili tranne 1 cella morta; scoperte 2 tabelle extra da ripuntare (ordini_pending, note).
- **Migrazione 148** (foodcost.db): ricostruisce ipratico_product_map senza la FK impossibile. Testata: orfani 1264→0, dati intatti, idempotente.
- **scripts/bonifica_fk_vini_magazzino.py**: ripunta 5 tabelle a vini_bottiglie, cancella 1 cella morta, droppa zombie+legacy. Testato --apply su copia: foreign_key_check 161→0, integrity ok, backup+rollback-on-fail.
- Residuo rinviato: fix di init_magazzino_database (zombie ricreata vuota al boot + FK code verso vini_magazzino) — boot code non testabile qui, la zombie ricompare vuota e innocua.

### Da fare sul VPS (deploy)
1. push del codice (mig 148 gira al boot su foodcost).
2. `sudo systemctl stop trgb-backend` → lanciare lo script `--apply` → `start`. Backup automatico + verifica pre-commit.

### Stato audit
Sessione 3 dati **completata e testata**. Restano: fix codice init_magazzino (rinviato), e le sessioni 4-11.

---

## SESSIONE 2026-07-10 (sera, 2a parte) — Audit Sessioni 2 "Login robusto" + 3 "Igiene DB"

### Decisioni Marco (AskUserQuestion)
- PIN: **6 cifre per admin/contabile** (non per tutti).
- Lockout: **soglie in settings con default sensati, UI dopo** (rispetta la regola no-soglie-hardcoded).
- Sessione 3: **prima solo indice + WAL (rischio zero)**; la bonifica delle 1.362 FK orfane (tocca dati di produzione) in una finestra dedicata con backup/conteggi.

### Cosa è stato fatto
- **A1-04 lockout**: `auth_service.py` — contatore per-utente in memoria, backoff 5→(30s×2^n cap 900s), 429+Retry-After, reset su successo, soglie in `auth_settings.json`. Testato in isolamento.
- **A1-04 PIN policy**: validazione backend su add_user/change_password per {superadmin, admin, contabile} ≥6 cifre.
- **A7-02/A2-03 indice fe_righe**: migrazione 147 (guardata) + self-heal in `fe_import._ensure_tables`.
- **A2-13 WAL vini.sqlite3**: one-shot difensivo al boot in `main.py` (try/except). vini.sqlite3 è legacy-write ma ancora letto (dashboard widget + alert sottoscorta).
- **A2-07**: push.sh rimuove wal/shm/.fuse_hidden orfani dopo il download DB.
- **A4-03**: slash su `/auth/users/` in CambioPIN.
- **A6-07** (complementare, VPS): conf nginx con `location = /auth/login` + `limit_req` pronta in `claude/nginx/`, runbook §6.0/6.1 aggiornato. Da applicare a parte (serve la zona `trgb_login` in nginx.conf).
- Bump: `VERSION` 5.33, versions.jsx sistema 5.33 + auth 2.2.

### Note tecniche / decisioni non ovvie
- **048 NON flaggata** (già dalla parte 1): idem qui, la migrazione 147 è guardata su `sqlite_master` perché fe_righe nasce dal self-heal, non da una migrazione → su fresh install l'indice arriva dal self-heal (evita il pattern drift A2-01).
- Lockout tracciato **solo per utenti reali** (username già pubblici via /auth/tiles) → nessun leak di enumerazione e dict limitato a ~10 voci.
- WAL fatto come one-shot al boot e non a ogni connect (evita overhead sull'hot-path dashboard). `try/except` totale: non può impedire l'avvio.

### Stato audit dopo oggi
0 CRIT. Sessione 1 al 100%. **Sessione 2 sostanzialmente chiusa** (resta solo l'applicazione live di A6-07, opzionale, + eventuale valutazione A1-11 token 8h). **Sessione 3 parte sicura fatta** (indice+WAL+cleanup); resta la bonifica FK (A2-02/A2-04) in finestra dedicata. Prossimo: bonifica FK guardata, oppure Sessione 4 "Module gating".

---

## SESSIONE 2026-07-10 (sera) — Audit: ricognizione delta + chiusura Sessione 1 al 100%

### Contesto
Marco: l'audit profondo fatto con Fable 5 il 12/06 era rimasto fermo (Fable 5 disattivato). Ricognizione delta: dei 110 finding, chiusi solo 4; i 22 commit dal 13/06 erano tutti feature. Report completo in `docs/audit-2026-06-12/11_DELTA_2026-07-10.md`. Decisione Marco: "prima ricognizione delta", poi "parti" sui 2 CRIT residui.

### Cosa è stato fatto
- **Ricognizione delta** (grep su tutto il repo + probe HTTP live) → `11_DELTA_2026-07-10.md` con stato per finding e priorità riordinate.
- **A9-01 CRIT chiuso**: `TRGB_SPECIFIC = True` su mig 047 (prestiti BPM reali). 048 non flaggata di proposito (solo schema, si popola dai dati di 047). Pushato da Marco: commit `054d1460`.
- **A9-02 CRIT chiuso**: fail-loud SECRET_KEY in `config.py` (prod senza chiave → RuntimeError al boot) + runbook §5.1. Verificato prima che tregobbi avesse la chiave nel `.env`. Stesso push.
- **A6-06 MED chiuso** (decisione PO: tenere Swagger ma dietro login): Basic Auth nginx su `/docs|/redoc|/openapi.json`, utente `marco`, file `/etc/nginx/.htpasswd_trgb_docs`.
- **A6-09 MED chiuso**: 4 header sicurezza su entrambi i domini + `server_tokens off`. Config nginx caricate via scp da `claude/nginx/*.conf` (Marco odia nano — file completi pronti, niente editor sul server).
- **A6-12/A6-13 riconfermati live** dopo 28 giorni: sshd no-root/no-password, 9000/9443 su localhost, 3389 spenta.
- Runbook §6.0/6.1 aggiornato (header + docs-auth per i clienti nuovi) con nota A9-07 ancora aperto.

### Incidenti/note operative
- Primo `nginx -t` fallito: il backup `.bak` era DENTRO `sites-enabled/` e nginx lo caricava (duplicate listen). Spostato in `/etc/nginx/backups/` → test OK, reload OK, zero downtime (il fail era pre-reload).
- `git status` dal bridge Cowork ha lasciato un `.git/index.lock` orfano (il bridge non può fare unlink): spostato in `claude/_to_delete/`. **Regola per le prossime sessioni Cowork: niente comandi git che scrivono l'index dal bridge.**

### Stato audit dopo oggi
**0 CRIT.** Sessione 1 del piano completata al 100% + 2 MED extra (A6-06, A6-09). Prossimo: indice `fe_righe` (A7-02, 1 riga, il ROI più alto dell'audit) e Sessione 3 "Igiene DB", oppure Sessione 2 "Login robusto" (A1-04+A6-07). Attenzione: A3-01 (stati_pagamento SSoT) peggiora a ogni feature CG nuova.

---

## SESSIONE 2026-07-10 — Turni: vista Mese intero (Per dipendente) + fix ⏪/⏩ mese (Miei turni)

### Contesto
Marco: "nella vista mensile per dipendente non riesco a selezionare il mese effettivo". Causa: la vista Per dipendente ragiona solo a settimane ISO (4/8/12 da `settimana_inizio`), frecce ±N settimane → impossibile inquadrare un mese di calendario esatto. Stesso difetto latente in Miei turni, dove "⏪ mese / mese ⏩" spostavano in realtà di ±4 settimane.

### Cosa è stato fatto
- **PerDipendente.jsx v1.4-vista-mese**: opzione "Mese intero" nel select periodo (accanto a 4/8/12 settimane), scelta confermata da Marco. Select Mese+Anno, frecce ±1 mese, "Oggi"=mese corrente. Backend invariato: FE calcola settimana ISO del 1° + num settimane che coprono il mese (4–6). localStorage: `turni_perdip_modo`, `turni_perdip_mese`.
- **MieiTurni.jsx v1.4-mese-vero**: `vaiMese(±1)` salta al mese di calendario vero (riferimento = giovedì della settimana corrente, regola ISO); validazione `turni_mieituri_n` 1..12.
- Bump `versions.jsx` dipendenti 2.28→2.29; doc aggiornato in `modulo_dipendenti_turni.md` (Fase 6, addendum 2026-07-10) + changelog.

### Verifica
- Script node: per tutti i 48 mesi 2024–2027 il range [lunedì settimana del 1°, +N*7-1] contiene l'intero mese, N sempre 4–6. Edge OK: Gen 2027 parte da 2026-W53, Feb 2027 (inizia lunedì) = 4 settimane esatte.
- @babel/parser OK su entrambi i JSX.

### Fix nella stessa sessione (v1.4.1)
Marco dopo la prima versione: "i calcoli non li fa sul mese". Giusto: i totali BE coprono tutto il range di settimane, code di mese adiacente incluse. Fix FE: in modo mese `totaliMese` (useMemo) ricalcola i totali sui soli giorni `YYYY-MM-*` riusando i per-giorno del payload (ore lorde/nette, is_chiusura, opzionali, assenza; lavorato/riposo con stessa definizione BE). Code fuori mese attenuate (opacity-40 + tooltip), header "(totali del solo mese)". Semaforo CCNL resta settimanale, volutamente.

---

**Sessione precedente (2026-07-02, sera):** Statistiche 1.2 — 4 feature nuove decise con Marco (le ha volute tutte): tab **Storico** (YoY 2021→oggi + giorno settimana), **"Cosa consuma un coperto"** in Coperti & Incassi (€/coperto per categoria iPratico), **movimenti prodotti** in Dashboard (crescita/calo vs mese precedente), **trend per prodotto** cliccabile in Prodotti. Endpoint 8-11 in `statistiche_router.py`; lettura cross-modulo `admin_finance.sqlite3` in mode=ro con cucitura daily_closures/shift_closures a cutover dinamico (K.12-proof). Fix label "Cucina"→"Dashboard" in modules.json/modulesMenu. Testato su DB reale post-push (iPratico gen-giu 2026 completi).

## SESSIONE 2026-07-02 (sera) — Statistiche 1.2: Storico YoY, weekday, spesa per coperto, movimenti

### Post-push: fix 1.2.1 (stessa sessione)
Marco dopo il push di 1.2: (a) Coperti & Incassi muta su gen/feb, (b) Storico marzo "il doppio", apr/mag non quadrano.
- **(a)** Le chiusure turno partono dal 1/3/2026 → aggiunto endpoint 12 `/statistiche/storico/giorni` + fallback nella pagina Coperti (incassi dal registro corrispettivi, banner, niente coperti).
- **(b) SCOPERTA IMPORTANTE — semantica cumulativa `shift_closures`:** la riga CENA contiene la **Z di giornata** (chiusura RT cumulativa, pranzo incluso); la riga PRANZO è il parziale. Prova: overlap 1-10 marzo `cena.preconto+fatture == daily.corrispettivi_tot` 8/8; 0 violazioni cena<pranzo su 102 giorni; col fix marzo=71.574 vs iPratico 71.506, giugno 49.370 vs 49.368. La v1.2 sommava i due turni (+preconti) → marzo 104k invece di 71.6k. Fix in `_storico_daily_rows` (aggregazione Python per giorno) + `spesa_per_coperto` riusa il helper. Scontrino medio giugno corretto: 50,12€ (prima 68€ gonfiato).
- **Nota aperta per Marco:** `/admin/finance/shift-closures/stats/daily` (modulo cassa) ha la stessa doppia conta nei `fatt_*` e nei pagamenti (POS/contanti cena = cumulativi di giornata) → media coperto della pagina Coperti gonfiata nei mesi shift. Non toccato (fuori modulo statistiche), da decidere in contesto K.12.
- Gap residuo apr/mag vs iPratico (-11k/-6k) = venduto iPratico ≠ incasso fiscale RT (gruppi/banchetti via bonifico senza scontrino). Metrica YoY scelta: RT+fatture, omogenea col 2021-2025.

### Contesto
Marco: "modulo un po' abbandonato, ora abbiamo un po' di dati, rendiamolo più utile". Push di Marco a inizio sessione ha portato iPratico maggio+giugno 2026 (ora gen-giu completi, ~354k€). Proposte 4 direzioni, Marco le ha scelte tutte.

### Scoperta chiave sui dati
- `daily_closures` (admin_finance): 6 anni di corrispettivi giornalieri 2021→2026 (~3M€), MAI usati dal modulo. Si ferma al **2026-03-10**.
- `shift_closures`: dal 2026-03-01, per turno con coperti. Overlap 1-10 marzo con daily ma valori divergenti (daily incompleta nella transizione).
- **Decisione cucitura**: cutover dinamico = MIN(date) di shift_closures. Prima daily (`corrispettivi_tot`), dopo shift (`preconto+fatture+shift_preconti`, stessa formula di /stats/daily). Post-K.12 il ramo daily muore da solo. ST.6 in roadmap per il cleanup.

### Cosa è stato fatto
Vedi changelog 2026-07-02 Statistiche 1.2. In sintesi: endpoint 8-11 (yoy, weekday, coperto, movimenti) + pagina StatisticheStorico + sezioni nuove in Coperti/Dashboard/Prodotti + route/nav/menu + versions 1.2.

### Verifica
- 4 endpoint eseguiti su DB reale con stub FastAPI: YoY coerente con SQL diretto; weekday sensato (sabato 3.194€ medi vs martedì 1.584€; mercoledì 91 gg = giorno di chiusura storico); scontrino medio giu 68,09€; movimenti giu-vs-mag plausibili (Casoncelli -41%, stagionalità).
- Sintassi: py_compile OK backend; @babel/parser OK su 7 file FE; modules.json JSON valido.

### Note per prossima sessione
- ST.3 pieno (YoY sui singoli prodotti) possibile solo dal 2027 (servono 2 anni di import iPratico).
- Categoria iPratico "BATTUTA SINGOLA" (36k€ in 6 mesi) è un buco di analisi: prodotti battuti a mano in cassa. Da valutare col tempo se ridurla lato operativo.
- Tab "soon" Cantina/Personale in StatisticheNav restano placeholder.

--- Le notifiche ricorrenti "Backup FALLITO" su `admin_finance.sqlite3` / `bevande.sqlite3` erano falsi positivi da write lock transitorio: `backup_db.sh` faceva `PRAGMA integrity_check` e `.backup` senza `busy_timeout` né retry, e buttava lo stderr in `/dev/null`. **backup_db.sh v2.2**: check sorgente con `-readonly` + busy_timeout 15s + retry-once 3s; `.backup` con busy_timeout 30s + retry-once + stderr loggato. **check_backup_health.sh v1.2**: dedupe notifiche — stessa firma issues (senza cifre) non ri-notificata prima di 6h, stamp in `backups/.last_health_notified`, reset quando torna sano. Prima `last_run_failed:1` veniva ri-notificato ogni 30 min. Doc aggiornata: `docs/sicurezza_backup.md` §2.1 e §2.2. Da pushare; nessun cron da toccare.

## SESSIONE 2026-07-02 — Fix falsi allarmi backup (lock transitori + notifiche duplicate)

### Diagnosi
- Notifiche viste da Marco: `admin_finance.sqlite3:backup_failed` (daily), `bevande.sqlite3:backup_failed` (daily), `admin_finance.sqlite3:source_corrupted` (hourly), e ripetuti "Backup health check FALLITO — last_run_failed:1".
- Causa: i DB più scritti dal backend falliscono saltuariamente `integrity_check`/`.backup` per "database is locked" (busy_timeout CLI default = 0). L'errore vero non era diagnosticabile perché stderr di `.backup` andava in `/dev/null`. Il fix retry v1.1 (mag 2026) era stato applicato solo al check LKG, non al backup della sorgente.
- I backup nel complesso FUNZIONANO: 1 file su ~15 fallisce a intermittenza, LKG preservata. Le notifiche doppie erano il health check ogni 30 min che ri-segnalava lo stesso status file fallito.

### Modifiche
- `scripts/backup_db.sh` → v2.2: `check_integrity` con `sqlite3 -readonly -cmd "PRAGMA busy_timeout=15000"` + retry-once dopo 3s; `do_backup` con busy_timeout 30s, stderr catturato e loggato, retry-once dopo 3s.
- `scripts/check_backup_health.sh` → v1.2: firma issues (digits stripped, sort, md5) in `.last_health_notified`; notifica solo se firma cambiata o >6h dall'ultima; reset stamp quando healthy.
- `docs/sicurezza_backup.md` §2.1/§2.2 aggiornate.

### HOTFIX v2.2.1 (stesso giorno, post-push)
Il primo push v2.2 ha ROTTO il backup orario: `-cmd "PRAGMA busy_timeout=15000"` stampa il valore ("15000") come prima riga → `head -1` leggeva quella invece di "ok" → **tutti e 10 i DB flaggati `source_corrupted`, backup orario saltato** (notifica "Backup hourly: 10 file FALLITI"). Il bug non era emerso in verifica perché il sandbox non ha la CLI sqlite3. Fix: `.timeout 15000/30000` (dot-command, output silenzioso) al posto del PRAGMA, nei 4 punti. Nessun danno: LKG intatta, la finestra senza backup orario è < 1h.

**Lezione**: mai fidarsi di `-cmd "PRAGMA ..."` per il tuning della CLI sqlite3 dentro pipeline che parsano stdout — i PRAGMA di set ritornano una riga. Usare i dot-command (`.timeout`).

### Verifica
- `bash -n` OK su entrambi gli script. Logica dedupe testata in sandbox (stessa issue con minuti diversi → soppressa; issue diversa → notifica). PRAGMA-ritorna-riga confermato via python sqlite3.
- **Test post-push consigliato (VPS)**: `ssh trgb "cd /home/marco/trgb/trgb && ./scripts/backup_db.sh && cat app/data/backups/.last_backup_status.json"` → atteso `failed_count: 0`.
- Post-push, se ricompaiono fallimenti su admin_finance/bevande ORA nel log ci sarà il motivo vero (`err=...`): a quel punto non è più lock, indagare davvero.

---

**Sessione precedente (2026-06-30):** — **BP.1+BP.2+BP.3+BP.4: pagina dedicata "Batch pagamenti"** (`[core]`). controlloGestione v2.18, sistema 5.30. Lo Scadenzario CG creava da sempre `cg_pagamenti_batch` ad ogni "Stampa / Metti in pagamento" ma non c'era pagina per gestirli post-creazione → 8 batch storici per €59k mai chiusi sul VPS Tre Gobbi. **Backend**: 3 endpoint nuovi in `controllo_gestione_router.py` — `DELETE /pagamenti-batch/{id}/uscite/{uid}` (rimuovi singola uscita atomic), `POST /pagamenti-batch/{id}/auto-close` (chiude se tutte le uscite pagate), `POST /pagamenti-batch/auto-close-all` (bulk per pulizia retroattiva). Helper `_try_auto_close_batch` gestisce sia il caso "uscite ancora collegate PAGATO" che "batch svuotato perché mig 104 sgancia pagamento_batch_id al pagamento". **Frontend**: nuovo `ControlloGestioneBatchPagamenti.jsx` su route `/controllo-gestione/batch-pagamenti`, 7° tab "📨 Batch" in `ControlloGestioneNav`. Vista lista con 3 sotto-tab stati + counter, vista dettaglio inline con bottoni Invia/Chiudi/Elimina/Rimuovi singola/Auto-chiudi. Test su DB locale: simulazione `/auto-close-all` chiude 7/8 batch storici, 1 (#13) resta IN_PAGAMENTO con 1 uscita ancora pendente. **BP.5 (PDF brandizzato)** rimandato a Push G2. **Bug Bugan SPOSTATO (#23)** ancora open, in attesa screenshot DevTools.

---

## Storico

Le sessioni più vecchie sono spostate in archivio (regola: in questo file restano ~3 mesi):
- [archive/sessione_archivio_2026-06.md](archive/sessione_archivio_2026-06.md) — sessioni maggio–giugno 2026 (R7 → batch pagamenti) + la vecchia intestazione «Ultimo aggiornamento» al 2026-10-02
- [archive/sessione_archivio_59.md](archive/sessione_archivio_59.md) — sessioni ~39 → 59 cont. e (marzo–aprile 2026) + vecchie mappe di riferimento
- [archive/sessione_archivio_39.md](archive/sessione_archivio_39.md) — sessioni ≤ 39

---

### (spostato dall'intestazione il 26/11, pushato) DA PUSHARE — Prenotazioni 2.41 / Clienti 3.51 / sistema 6.12: TRGB è la fonte, il form manda a TheFork** (mig 247; `app/utils/telefono.py` nuovo; `clienti_riconosci_service.py` nuovo; `thefork_invio_service.py` nuovo; `thefork_service.py` (`_email_vera`, `_tieni_trgb`, coda nel giro periodico); `prenotazioni_router.py` (`POST /` col riconoscimento e `persona_nome`, `GET /prefissi/`, `GET /clienti/riconosci`, `/clienti/{id}/persone`, `POST /{id}/thefork/riprova`, PUT/DELETE/stato riportati su TheFork); `PrenotazioniForm.jsx` 1.8, `PrenotazioniPlanning.jsx` 1.19, `TheForkInvioBadge.jsx` 1.0, `PrenotazioniImpostazioni.jsx` 2.15, `PersoneScheda.jsx` 1.0, `ClientiScheda.jsx`; `tests/test_thefork_invio.py` 13 ok) `[core]` — Marco 26/11 (Q #415-#419): «il form… da ora vorrei che diventasse la nostra fonte, non inseriremo più da TheFork», «parenti stretti nella stessa scheda», coda «da mandare» (via A), gruppi mandati e confermati a mano, prefissi per paese e gestione degli 00. Schermate approvate: artifact «TRGB · Prenotazione al telefono e TheFork (proposta)». **L'invio nasce SPENTO.** Provato: servizi su DB temporaneo con TheFork finto, migrazione due volte su una copia di clienti.sqlite3 vera, JSX col parser. **NON provato:** gli endpoint (FastAPI non c'è nella VM), il browser, l'invio dal vero, la garanzia con carta. **Dopo il push:** (1) Ctrl+Shift+R; Prenotazioni › «+ Nuova»: scrivere un numero già noto → «Questo numero è della scheda…», «Chi sta prenotando?», prefissi; (2) Impostazioni › TheFork › «TRGB è la fonte»: scrivere l'email di servizio (`prenotazioni+{numero}@tregobbi.it`, da verificare che la casella riceva i +) e accendere; (3) una prenotazione vera di prova → in Planning «su TheFork», su TheFork Manager compare, in TRGB resta UNA riga dopo il giro dei 15'; (4) spostarla e cancellarla da TRGB → cambia su TheFork. **Aperto:** le persone della scheda passano da endpoint `/prenotazioni/clienti/…` chiamati anche dalla scheda Clienti (a R8 vanno sotto clienti); nel form manca l'avviso PRIMA di salvare «questo orario è chiuso online» (oggi lo dice dopo); `whatsapp.normalize_phone` non tocca gli 00 esteri; decisione #381 (inserire su TheFork Manager) da segnare superata quando l'invio è acceso e provato; togliere prenotazioni e clienti di prova del 26/11 (10/12, «Prova TRGB»).
