# TRGB — Sessioni: archivio luglio–agosto 2026

> ⚠️ **Archivio storico** — sessioni dal 2026-07-02 al 2026-08-21, spostate da `sessione.md` il 2026-11-30 (regola dei ~3 mesi, `convenzioni_wiki.md`).
> I link relativi in questo file erano scritti per la cartella `docs/` e da qui possono non risolvere.
> Archivio precedente: [sessione_archivio_2026-06.md](sessione_archivio_2026-06.md).

---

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
