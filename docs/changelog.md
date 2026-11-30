# 📄 TRGB Gestionale — CHANGELOG
**Formato:** Keep a Changelog

---

## 2026-11-30 — Prenotazioni 2.74: tre difetti trovati con lo stress test `[core]`

### Corretto
- Stress test sul giorno cavia 12/01/2027 (Marco 30/11): 15 prenotazioni di prova da TRGB, modifiche, cancellazioni, riempimento, chiusura e riapertura delle fasce.
- Walk-in e «già al tavolo»: l'email di servizio è fatta sulla prenotazione («01» + id), non sulla scheda. Con la scheda condivisa «Walk-in» TheFork rifiutava dal secondo walk-in della sera in poi (`DOUBLE_BOOKING`): il posto restava libero per TheFork, cioè il difetto che la 2.72 doveva chiudere. `thefork_invio_service._cliente_di_passaggio`, test 44/44.
- Recupero da TheFork: una prenotazione mandata da TRGB non chiede più il cliente a TheFork. Per i clienti senza telefono né email vera nasceva una scheda cliente vuota a ogni prenotazione (10 su 10 nella prova). `thefork_service._sincronizza_prenotazione`. Non provato dal vero.
- Connettore, `prenotazione_aggiorna`: cambiando ora o persone la modifica si salvava ma lo strumento rispondeva errore (al motore arrivava un `Query` al posto della durata). `durata=None`.

## 2026-11-30 — Prenotazioni 2.73 + Statistiche 1.7 / sistema 6.24 (mig 261): da dove arrivano le prenotazioni `[core]`
Marco: «sì registriamo cosa arriva da instagram, e se riusciamo a vedere meglio le divisioni da altri canali ancor meglio».

**Aggiunto**
- **Provenienza** sulle prenotazioni dal widget (`clienti_prenotazioni.provenienza`, mig 261): `?da=` o `utm_source` del link (`prenota.tregobbi.it/?da=instagram`), `?ref=` del sito che lo incorpora, altrimenti il dominio da cui arriva il browser. Nomi fissi in `prenotazioni_inserimento_service.PROVENIENZE` (instagram, facebook, google, ricerca, ai, sito, whatsapp, newsletter, qr, altro). Solo il widget: TheFork e staff non la scrivono.
- **Statistiche › Canali** (`GET /statistiche/canali/`, `StatisticheCanali.jsx`): prenotazioni, coperti, quota, annullate e no-show per canale (noi, walk-in, TheFork e portali, sito) contro lo stesso periodo dell'anno prima; il sito per provenienza (visitatori → aprono «Prenota» → prenotano col widget TRGB).
- **Modulo sito**: alla chiusura del giorno salva anche da dove è entrato ogni visitatore e se ha aperto «Prenota», solo come totale per provenienza (`sito_giorni` `ingresso` / `ingresso_prenota`). Conta da oggi: i giorni già chiusi non lo hanno.

**Limiti**
- Chi prenota col pulsante «Prenota» di Instagram passa da TheFork e resta «TheFork»; il widget TheFork del sito non dice la provenienza. Le «Offline» (scritte su TheFork Manager) non distinguono telefono, WhatsApp, email.
- Sul sito 63 visitatori su 102 di oggi hanno come primo evento una pagina interna: l'ingresso vero si perde (probabile redirect `/` → `/it/`). Da sistemare lato sito (nota all'agente del sito).

## 2026-11-30 — Menu a discesa «Gestione Cucina»: Selezioni in una voce, voci coi permessi giusti `[core]`

### Corretto
- `frontend/src/config/modulesMenu.js`: le 4 voci «Selezioni · …» diventano una, «Selezioni del giorno» (`/selezioni`); «Dashboard Cucina», «Oggi (checklist)» e «Frigoriferi e scorte» dichiarano `sub: "cucina_dashboard"` come la route: sala, sommelier e capo sala non vedono più voci che li riportavano in Home. Audit del modulo in `claude/audit_cucina_2026-11-30.md`.

## 2026-11-30 — Comanda 2.5: «pronta», nascondi e archivio sullo schermo cucina `[core]`
Marco: «1) uscita intera 2) sul conto e tavoli 3) aggiungi un tasto per nasconderlo e un archivio per ripescarli».

**Aggiunto**
- **Pronta**: la cucina segna pronta l'uscita intera dallo schermo (e può ripensarci); la sala lo vede sul conto e sui Tavoli; «Attendi» lo azzera. `POST /comande/conti/{id}/uscite/{n}/pronta`, colonne `comande_uscite.pronta_at/da`.
- **Nascondi e Archivio**: un foglietto si toglie dallo schermo e si ripesca dall'archivio; torna da solo se alla cucina arriva altro. `POST /comande/schermo/nascondi`, `GET /comande/schermo/?archivio=1`, tabella `comande_schermo_nascosti`.

**Cambiato**
- Sullo schermo ogni uscita andata e non ancora pronta è «VA ADESSO» (prima solo l'ultima andata).

---

## 2026-11-30 — Prenotazioni 2.72: walk-in e «già al tavolo» occupano il posto anche su TheFork `[core]`

### Cambiato
- Domenica 29/11 cena TheFork ha venduto un tavolo da 3 alle 20:30 (#34776, prenotato alle 19:55) a sala piena: tre tavoli presi nella mezz'ora prima (due walk-in e una telefonata inserita già «al tavolo», 8 coperti) per TheFork erano liberi, perché non partivano. Da oggi partono (`thefork_invio_service`: `_di_passaggio`, `_cliente_di_passaggio`): email di servizio fatta sul codice della scheda e niente telefono, così TheFork non manda conferme a chi è seduto; l'ora è il primo quarto d'ora utile (come dal 28/11). «Al tavolo» parte solo se il pasto è oggi. Se TheFork risponde che non ha posto, la riga resta «solo in TRGB» senza coda. Interruttore `thefork_invio_passaggio` in `prenotazioni_config` (acceso se manca, nessuna migrazione). Test 43/43. Non provato dal vero.
- Limite noto: su TheFork il tavolo lo sceglie TheFork, può non essere quello vero; conta che il posto sia occupato.

## 2026-11-29 — Prenotazioni 2.71: prenotazione e preventivo collegati si aggiornano a vicenda `[core]`

### Aggiunto
- Marco 29/11 (gruppo Mor, 1/12: prenotazione confermata da 11, preventivo rimasto «inviato» da 12). `evento_confermato_service.prenotazione_cambiata` / `preventivo_cambiato` (platform): persone, giorno e ora cambiati sulla prenotazione passano al preventivo (titolo e totale compresi) e viceversa (da lì a TheFork). Prenotazione che passa a «Prenotato» con preventivo bozza/inviato/in attesa: menù già scelto → `conferma_evento` da solo; non scelto → avviso «manca il menù» ad admin e capo sala. Prenotazione cancellata → il preventivo non si tocca, avviso. Agganci: `PUT /prenotazioni/{id}`, cambio stato, cancellazione, sincronizzazione TheFork, `aggiorna_preventivo`. Tutto scritto nello storico del preventivo.
- Etichetta «Preventivo · Jolly» accanto al nome (apre il preventivo) e riquadro «Menù dell'evento» nella scheda aperta di Servizio e in «Modifica», separato dalle note.

## 2026-11-29 — Prenotazioni 2.70 / sistema 6.22: menù particolari (mig 259) `[core]`

### Aggiunto
- Impostazioni › Prenotazioni › Menù particolari: una data e un turno con un menù della libreria dei preventivi, in due modi. «Solo questo menù»: sul sito, dopo data e ora, compare «In questa data è possibile scegliere solo questo menù» con tutte le portate e il prezzo, e si va avanti solo confermandolo. «Menù o carta»: il cliente sceglie fra le due.
- Il form del gestionale fa lo stesso controllo: mostra il menù del giorno e la scelta; con «solo questo menù» si può salvare alla carta lo stesso, con l'avviso.
- La prenotazione porta il menù scelto: etichetta 🍽️ in Servizio e Planning, «Menù: …» nella nota a TheFork, riga col prezzo nell'email al cliente nelle 6 lingue. Le portate restano in italiano in tutte le lingue.

## 2026-11-29 — Prenotazioni 2.69: stress test del form prenotazioni `[core]`

### Corretto
- Pagina di prenotazione pubblica: con 0 persone o un numero negativo rispondeva con un errore del server; ora dice che il dato è sbagliato. Qualunque rifiuto del percorso unico arriva alla pagina come «dato non valido» o «non disponibile», mai come errore.

### Provato
- Stress test su una copia dei dati veri (`claude/stress_prenotazioni.py`, TheFork ed email finti): sera riempita dal sito fino all'ultimo posto senza nessuna prenotazione rimasta senza tavolo; 25 clienti insieme sullo stesso orario (8 entrati, 17 «occupato», nessun doppio ultimo posto); 30 casi di dati sbagliati o cattivi (nessun errore 500); limiti anti-abuso; lista d'attesa, gruppi, annullamento anche su TheFork, stesso numero con nomi diversi, orari del sabato.
- Da guardare: la lista degli orari di una sera quasi piena impiega in media 2-3 secondi (fino a 6) per il motore dei tavoli.

## 2026-11-29 — Prenotazioni 2.68: orari in più per un giorno della settimana `[core]`

### Aggiunto
- Impostazioni › Slot Orari: oltre agli orari di tutti i giorni, «Orari in più per un giorno» (per pranzo e per cena). Esempio: la sera si prenota dalle 19:30, il sabato anche alle 19:15 per il doppio giro. Valgono ovunque: form, sito, Servizio, motore dei tavoli, vendita online.

## 2026-11-28 — Prenotazioni 2.67: il widget del sito con la veste del sito e in 6 lingue `[core]`

### Cambiato
- Widget prenotazioni (prenota.tregobbi.it): stessi caratteri e colori del sito (EB Garamond, Courier Prime, carta e ottone), serviti da TRGB: prima di prenotare la pagina non chiama Google né altri.
- Il cliente vede solo gli orari liberi. Sotto: «Vuoi un altro orario? Mettiti in lista d'attesa», con gli altri orari del turno. Un giorno al completo si apre lo stesso e propone subito la lista d'attesa.
- Sei lingue come il sito (italiano, inglese, francese, tedesco, spagnolo, ucraino): il sito passa la sua, altrimenti quella del browser. Anche le email al cliente (conferma, richiesta, lista d'attesa, accettata, rifiutata, promemoria, annullamento) e la pagina di annullamento.
- Titolo facoltativo (Sig. / Sig.ra), che va anche a TheFork. Tre finali: confermata, richiesta, in lista d'attesa.

## 2026-11-28 — Prenotazioni 2.66: persone e ora sui tavoli della mappa `[core]`

### Corretto
- Una prenotazione nata su TheFork e cambiata in TRGB (persone, giorno, ora) tornava com'era a ogni sincronizzazione (Levati da 4 di nuovo a 6). Ora la modifica parte anche per TheFork (`thefork_invio_service.dopo_modifica`, solo `mealDate` e `partySize`); se TheFork ripete il vecchio numero di persone resta quello di TRGB (`pax_thefork`, mig 257, sistema 6.21; per l'ora vale `ora_thefork`).
- Form, «Durata» (Marco 28/11): le voci diventano «Nessuna limitazione» (di base: vale la durata di regola), «Primo turno, libera entro le 21:30» (durata fino a quell'ora, segue l'ora se la cambi) e «Secondo turno, dalle 21:30» (fino a chiusura; porta l'ora alle 21:30 se era prima). In più «Libera entro un'ora che scrivo io», con l'ora di fine a mano (anche a pranzo). Primo e secondo turno solo a cena; l'ora è `prenotazioni_config.secondo_turno_cena` (mig 258), in Impostazioni › Turni e chiusura. Le durate a mezz'ore non ci sono più (una già salvata resta visibile).
- Accanto al nome, in Servizio e in Elenco, l'etichetta «libera entro 21:30» (primo turno) o «2° turno» quando nel form è stata scelta la limitazione (`components/EtichetteCliente.jsx` v1.1).
- Form: il comando per creare un cliente nuovo finiva sotto l'elenco dei trovati; ora «+ Nuovo» sta accanto al campo. Per un cliente nuovo basta il nome o il cognome.

### Aggiunto
- Servizio, mappa (`PrenotazioniServizio.jsx` v1.27): su ogni tavolo occupato il cognome e una targhetta scura con persone e ora («4p 19:30»); sotto il tavolo, bordata di rosso, la prenotazione che viene dopo sullo stesso tavolo («Vermi 5p 21:30»). Chiesto da Marco: in sala lo trovano comodo su TheFork Manager. Non visto dal vero.

### Cambiato
- Vista «Mappa»: è la stessa pagina di Servizio (`PrenotazioniServizio` con `soloMappa`) con la sala grande; toccando un tavolo compare accanto la stessa scheda dell'elenco di Servizio (stato a caselle, modifica, tavolo +, scheda cliente, WhatsApp, altro), con striscia degli orari, targhette e sale come lì. Senza una scelta, accanto ci sono le prenotazioni ancora senza tavolo. La vecchia pagina (`TavoliMappa.jsx` v2.14: sposta, unisci, blocca, dividi) si apre dalla matita e ha «← Mappa del servizio» per tornare.

## 2026-11-28 — Prenotazioni 2.65: il tetto online conta solo chi prenota da solo online `[core]`

### Corretto
- Il massimo «online» di una fascia contava ogni prenotazione con un codice TheFork: anche quelle scritte a mano su TheFork Manager («Offline»), i walk-in e, dal 26/11, le telefonate prese in TRGB e mandate a TheFork. Ora conta solo chi ha prenotato da solo: portale e app di TheFork, TripAdvisor, il modulo di TheFork sul sito e il nostro widget. Il massimo dei coperti conta tutte le prenotazioni: con i due numeri diversi si tengono tavoli liberi per le prenotazioni prese da voi.

## 2026-11-28 — Prenotazioni 2.64: form a tre zone e filtri rapidi `[core]`

### Cambiato
- Form «Nuova prenotazione» / «Modifica» (`PrenotazioniForm.jsx` v2.0): da 1024 px in su tre zone affiancate, prenotazione · altri dettagli · sala. La sala (`components/SalaForm.jsx`, nuovo) disegna i tavoli all'ora e per le persone scelte (libero e adatto, libero ma piccolo, occupato a quell'ora) e il tavolo si sceglie toccandolo; l'elenco dei tavoli resta sotto, richiudibile. Persone e canale a pastiglie, Pranzo/Cena accanto agli orari, stato e riepilogo in fondo, tasto «Crea prenotazione» / «Metti in opzione» / «Aggiungi alla lista d'attesa». Stessi salvataggi e controlli di prima. Sul telefono resta in colonna (ordine: persone, giorno, ora, cliente, canale, tavolo, altri dettagli). Schermate approvate da Marco: artifact «TRGB · Prenotazioni › Nuova prenotazione: proposte», proposta B.

### Aggiunto
- Servizio (`PrenotazioniServizio.jsx` v1.24): filtri rapidi sopra l'elenco, come su TheFork Manager: Tutte · Imminenti (toglie chi è già arrivato) · Al tavolo · Senza tavolo, ognuno col conto; un filtro compare solo se ha righe.

## 2026-11-28 — Prenotazioni 2.63: tavoli uniti solo da quando servono `[core]`

### Corretto
- TheFork rifiutava (`INVALID_MEALDATE`) le prenotazioni segnate a orario già passato: Zavaglio, inserito alle 12:20 per le 12:15, era rimasto solo in TRGB. Ora parte col primo quarto d'ora utile (`THEFORK_PASSO_MINUTI`, 15) e in TRGB resta l'ora vera; `clienti_prenotazioni.ora_thefork` (mig 256, sistema 6.20) evita che la sincronizzazione riporti in TRGB l'ora mandata. Vale anche per le modifiche riportate a TheFork.
- Form, canale «Walk-in»: il nome non si chiede più; senza cliente scelto la prenotazione va sulla scheda comune «Walk-in» (creata la prima volta). `prenotazioni_inserimento_service.cliente_dal_form`, `PrenotazioniForm.jsx` v1.13.
- Servizio: un'unione fatta per una prenotazione (es. «1+2+0» alle 21:30) teneva i tavoli uniti per tutto il turno e nascondeva chi li aveva prima da soli (Reilly al 2, Ruffini all'1 alle 19:30). Ora, se quei tavoli nel turno sono anche di altri, in «Tutta la serata» e agli orari prima dell'arrivo si vedono separati, col bollino di chi segue; dall'ora della prenotazione in poi uniti. `GET /prenotazioni/tavoli/mappa` dà in più `pezzi` e `dalle`; `PrenotazioniServizio.jsx` v1.23. La vista Mappa e il motore dei posti non cambiano.

## 2026-11-28 — Prenotazioni 2.62: tavoli assegnati su TheFork Manager `[core]`

### Corretto
- Un tavolo assegnato su TheFork Manager a una prenotazione già arrivata non compariva in TRGB («senza tavolo»): per TheFork assegnare il tavolo non è una modifica, quindi quella prenotazione non rientrava nel recupero periodico. Ora ogni giro (15 minuti) rilegge anche le prenotazioni di oggi e domani per data del pasto. I giorni in avanti si regolano con `THEFORK_RECUPERO_GIORNI_PASTO` (default 1). Resta la regola del tavolo: quello messo a mano in TRGB non viene sovrascritto.

## 2026-11-28 — Prenotazioni 2.61: il cliente cercato su TheFork dal numero `[core]`

### Aggiunto
- Priorità al nostro sistema (Marco 28/11): TheFork si interroga solo quando TRGB non ha il dato, e i suoi dati riempiono solo i campi vuoti, mai sovrascrivono la scheda.
- Form: scrivendo un numero che non è in nessuna scheda, TRGB chiede a TheFork. Se lo conosce compare «Su TheFork questo numero è di …» con l'email e le sue prossime prenotazioni (quelle solo su TheFork segnate); «Usa questi dati» riempie nome, cognome ed email del cliente nuovo, o apre la scheda TRGB già legata a quel cliente TheFork. Consiglio di Régis (TheFork) del 28/11.

### Cambiato
- Invio a TheFork: se la scheda non ha l'email, prima di usare quella di servizio si chiede a TheFork chi è quel numero. Se ha l'email vera del cliente parte quella e si salva sulla scheda (anche il codice cliente TheFork). Prima TheFork agganciava la sua scheda dal numero e poteva sostituire l'email vera con la nostra. Se TheFork non risponde la prenotazione resta «da mandare» e si riprova.
- Email di servizio nella forma chiesta da TheFork: `{numero}@tregobbi.it` (mig 255; prima `prenotazioni+{numero}@tregobbi.it`, che resta riconosciuta come non vera).

## 2026-11-27 — Prenotazioni 2.60: un solo percorso per form e sito `[core]`

### Cambiato
- Form, sito, walk-in e Q inseriscono una prenotazione con gli stessi passi, nello stesso ordine: giorno e turno aperti, posto (fasce, tavoli, capienza, TheFork), stato di partenza, cliente, salvataggio, quello che segue (TheFork, vendita online, avvisi, conferma). Prima il sito aveva una strada sua e su diverse cose ragionava in un altro modo. Cambia solo chi può dire sì quando un controllo dice no: dal form si vede l'avviso e si salva lo stesso, dal sito il cliente no.
- Sito: niente più limite delle 2 ore prima né dei 60 giorni avanti. Si prenota se il servizio è aperto e c'è posto. Tolti i due campi da Impostazioni › Dal sito.
- Sito: le prenotazioni vanno anche su TheFork, come quelle del form. La richiesta di un gruppo e la lista d'attesa restano in sospeso e partono quando le confermate; se le rifiutate non partono.
- Sito: chi annulla dal link nell'email annulla anche su TheFork.
- Sito: il cliente si riconosce come nel form. Se il numero è di una scheda e l'email di un'altra vale il numero, l'email non si scrive e la prenotazione porta una nota da verificare. Se il nome è diverso da quello della scheda (la moglie col numero del marito) la prenotazione è «a nome di» e la persona si aggiunge alla scheda.

### Aggiunto
- Sito: lista d'attesa. Il cliente vede solo gli orari liberi; per un altro orario del turno può mettersi in lista d'attesa (email «Sei in lista d'attesa», avviso allo staff, email di conferma quando lo confermate). Il pulsante nella pagina arriva con la nuova grafica del widget.
- Sito: un orario che TheFork non lascia prenotare online (fermato da TheFork Manager) non si vende nemmeno dal sito.

## 2026-11-27 — Prenotazioni 2.59: bollino dei tavoli, spostamento dei tavoli abbinati `[core]`

### Aggiunto
- Servizio: avviso ambra, che non blocca niente, quando TheFork non lascia prenotare online orari che in TRGB risultano aperti (prenotazioni fermate da TheFork Manager, oppure al completo), o al contrario lascia prenotare orari che in TRGB sono chiusi. TRGB lo chiede a TheFork alla scelta di giorno e turno e poi ogni 5 minuti; l'avviso si chiude con la ✕. Contano solo gli orari che TheFork offre di norma in quel giorno della settimana (letti dalle due settimane dopo): quelli che TheFork online non ha mai, come 19:00 e 22:15, non fanno scattare l'avviso. Nell'avviso c'è la domanda «Vuoi bloccare le stesse fasce anche su TRGB?»: «Sì» chiude l'online di quelle fasce in TRGB (a TheFork non viene mandato niente, lì sono già ferme), «No» chiude l'avviso. Vale anche al contrario: se su TheFork le fasce tornano prenotabili e in TRGB l'online è ancora chiuso, l'avviso chiede «Vuoi riaprire le stesse fasce anche su TRGB?».
- Servizio, «tavolo +»: spostando una prenotazione da un tavolo che ha un'altra prenotazione abbinata (doppio turno, non ancora andata via) chiede se spostarle tutte e due o solo quella. Chi è già andato via non viene mai spostato: nello storico resta il tavolo dove ha mangiato, così la consumazione si lega a quello giusto.

### Corretto
- Servizio: il bollino col numero sul tavolo contava anche le prenotazioni già andate via (il 5 segnava «3» con una sola persona seduta). Ora conta solo chi deve ancora arrivare o è al tavolo; con una sola il bollino non c'è.

## 2026-11-27 — Prenotazioni 2.58 / sistema 6.19: stato della sala al riparo da TheFork, sovrapponi o inverti (mig 254) `[core]`

### Cambiato
- Una prenotazione presa senza telefono né email (uno che passa e torna più tardi) ora va lo stesso su TheFork, così il tavolo è bloccato anche lì. A TheFork va l'email di servizio col codice della scheda al posto del numero. Prima restava solo in TRGB finché non si aggiungeva un recapito. I walk-in continuano a non partire.

### Corretto
- Un tavolo liberato in TRGB tornava «Seduto» da solo: su TheFork Manager quel cliente risultava ancora seduto e alla sincronizzazione successiva TRGB lo rimetteva. Ora lo stato cambiato in sala resta (tavolo liberato, passo indietro): TheFork lo cambia solo se dice uno stato nuovo (cancellata, no-show, andato via…), non se ripete quello di prima.
- «Tavolo +» su una prenotazione che aveva già un tavolo: toccandone un altro lo aggiungeva senza dirlo (Balestra dal 3 al «3+7»). Ora chiede «Sposta al 7» o «Unisci: 3 + 7». I tavoli scelti sono pastiglie con la ✕: si tolgono uno alla volta, anche quando sulla mappa sono disegnati uniti.
- Una prenotazione arrivata da TheFork su più tavoli (es. «1+5») e poi rimessa in TRGB su un tavolo solo lasciava i tavoli disegnati uniti. Ora, cambiando il tavolo (Modifica, Mappa, «tavolo +»), l'unione nata da quella prenotazione si toglie da sola.

### Aggiunto
- Archivio: si ordina toccando l'intestazione «Data e ora» o «Inserita» (un tocco dalla più recente, un altro dalla più vecchia); la stessa scelta è nei filtri («Ordina per»), che è il modo di farlo sul telefono.
- Servizio, «tavolo +»: toccando un tavolo che è già di un'altra prenotazione si apre la scelta. «Sovrapponi» mette tutte e due sullo stesso tavolo (poi «Assegna»); «Inverti» scambia i tavoli delle due prenotazioni e salva subito (se chi si sta sistemando non aveva un tavolo, l'altra resta senza).

## 2026-11-27 — Prenotazioni 2.57: la mappa di Servizio mostra tutto il turno `[core]`

### Cambiato
- Servizio: senza un orario toccato la mappa mostra tutto il turno, con ogni tavolo assegnato a chi l'ha prenotato (indaco = deve arrivare, verde = al tavolo, bianco = senza prenotazione o già liberato). Prima, durante il servizio, mostrava da sola la sala «adesso»: alle 19 con i primi arrivi alle 19:30 sembrava tutta vuota. Toccando un orario sulla striscia si vede la sala a quell'ora; «Tutta la serata» / «Tutto il pranzo» riporta alla vista intera.
- Un tavolo con più prenotazioni nello stesso turno (doppio turno) ha un bollino nero col numero nell'angolo. Nella vista intera ogni tocco sul tavolo passa alla prenotazione successiva.

## 2026-11-27 — Prenotazioni 2.56 / sistema 6.18: colori del modulo, turni del personale nel Mese, riconferma «stasera» (mig 253) `[core]`

### Cambiato
- Colori di Prenotazioni, ogni colore un mestiere solo: blu del marchio per il bottone che scrive (Nuova, Salva, Assegna, Conferma), indaco scuro per «scelto / dove sono» (viste, pranzo/cena, giorno, orario, tavolo, interruttori), bianco col bordo per tutti gli altri bottoni, rosso per ciò che toglie o chiude (Cancella, No-show, Rifiuta). I colori degli stati restano solo sugli stati.
- Elenco: al posto dei bottoni di stato a sei colori, le stesse quattro caselle di Servizio (Prenotato · Confermato · Seduto · Libero); sotto restano solo i cambi che le caselle non fanno.
- Form: lo stato «Confermata» ora si chiama «Prenotato» anche lì.

### Corretto
- Riconferma su WhatsApp: il testo diceva sempre «domani», anche mandata il giorno stesso. Ora il giorno lo scrive TRGB con il segnaposto `{quando}`: «stasera», «oggi a pranzo», «domani sera», «domani a pranzo», oppure «sabato 5 dicembre». La migrazione cambia «per domani» in «per {quando}» nel testo salvato; il segnaposto è tra quelli elencati in Impostazioni.

### Aggiunto
- Mese: su ogni giorno le due figurine aprono «Chi è di turno»: personale di pranzo e di cena per reparto, con orario e «da confermare». Solo capo sala, chef e admin (`GET /turni/giorno`, modulo dipendenti, sola lettura).

## 2026-11-26 — Prenotazioni 2.55 / sistema 6.17: riconferma WhatsApp verificata (mig 252) `[core]`

### Cambiato
- La spunta verde sulla riconferma WhatsApp compare solo quando il messaggio è partito davvero: TRGB lo vede nell'archivio WhatsApp del numero del locale (messaggio uscito verso quel cliente dopo il tocco). Se si apre WhatsApp e non si manda, resta un «?» ambra: «aperta, non risulta mandata».
- Il conteggio «da riconfermare» dell'Elenco conta anche quelle aperte e non mandate.

## 2026-11-26 — Prenotazioni 2.54: azioni su una riga `[core]`

### Cambiato
- Servizio: sotto lo stato, le azioni della prenotazione stanno su una riga sola, con il disegno al posto della scritta: matita (modifica), tavolo col + (assegna i tavoli), persona (scheda cliente), fumetto (riconferma su WhatsApp, con ✓ se già mandata), tre puntini (altro).

## 2026-11-26 — Prenotazioni 2.53 / sistema 6.16: «Al conto» tolto (mig 251) `[core]`

### Aggiunto
- Servizio: sulla prenotazione scelta c'è il tasto col tavolo e il «+». Si toccano i tavoli sulla mappa (anche più d'uno, anche in sale diverse), poi «Assegna». Senza nessun tavolo scelto diventa «Togli il tavolo».
- Toccando il giorno nel titolo (Servizio, Elenco, Mappa) si apre un mese piccolo: si sceglie un altro giorno senza scorrere le date una a una.

### Tolto
- Lo stato «Al conto» non si sceglie più (Planning, Servizio, Mappa): non si usa, né in TRGB né su TheFork.
- Se TheFork lo manda, la prenotazione si scrive «Completata» e il tavolo è libero. Le 12 prenotazioni vecchie rimaste «Al conto» diventano «Completata».

## 2026-11-26 — Prenotazioni 2.52: stessa riga in alto nelle tre viste `[core]`

### Cambiato
- In Servizio, Elenco e Mappa la scelta della vista e «+ Nuova prenotazione» stanno sempre nello stesso punto, in alto a destra. La Mappa ha ora anche lei «+ Nuova prenotazione»; «Sposta» e «Unisci» sono scesi nella riga sotto.
- Sul telefono, nella scheda Mappa, gli orari sono un elenco a tendina.
- Sopra la sala, accanto a Osteria / Dehor / Veranda, il segno di aperta (pallino verde) o chiusa (nome barrato e «chiusa») per quel servizio.
- Servizio, stato della prenotazione: quattro caselle in una riga (Prenotato · Confermato · Seduto · Libero). Quella accesa dice dov'è; si tocca quella dove deve andare, in avanti o indietro. Modifica, Scheda cliente, WhatsApp e «Altro» stanno sotto, piccoli e tutti uguali.

## 2026-11-26 — Prenotazioni 2.51 / sistema 6.15: il giro della prenotazione, Servizio al centro (mig 250) `[core]`

### Cambiato
- **Un tasto solo per lo stato**, in Servizio: Prenotato → Confermato → Seduto → libera il tavolo. Accanto «↩» torna indietro di un passo; arrivato, al conto, in opzione, cancella, no-show e rifiuta stanno in «Altro».
- Lo stato che si chiamava «Confermata» ora si chiama **«Prenotato»**; **«Confermato»** vuol dire che il cliente ha confermato che viene.
- **Planning e Mappa Tavoli** non sono più nella barra: sono viste di Servizio, si scelgono in alto a destra (Servizio / Elenco / Mappa) restando sullo stesso giorno.

### Aggiunto
- Loghetto TRGB (le tre gobbette) accanto alle prenotazioni inserite da TRGB.
- Archivio: colonna «Inserita», quando e da chi.

### Corretto
- Form: gli orari non escono più dalla casella, «Seggioloni» resta dentro il riquadro.

## 2026-11-26 — Prenotazioni 2.50: grafica del modulo uniforme, secondo passo `[core]`

### Cambiato
- Stessi angoli arrotondati su bottoni, campi e riquadri di tutto il modulo Prenotazioni.
- Stesso sfondo e stessa larghezza di pagina anche su Recensioni, Editor Tavoli, Impostazioni e Archivio; titoli di pagina con lo stesso carattere.
- Mappa Tavoli: tasti della barra grandi come gli altri.
- Servizio: il riepilogo del turno è sopra la sala, la riga in alto non va più a capo.

## 2026-11-26 — Prenotazioni 2.49: ritocchi a Servizio e Mese `[core]`

### Cambiato
- Mese: «Pranzo» e «Cena» scritti per intero (P e C solo sul telefono).
- Servizio: toccando un orario la sala resta ferma; il pannello «Modifica servizio» non esce più sopra lo schermo.
- «Editor Tavoli» non è più nella barra dei tab: si apre da Impostazioni.
- Servizio: accanto al nome le stesse etichette del Planning (canale, stelle, bollino, no-show, allergie, doppione), tutti i cambi di stato, la riconferma su WhatsApp; il nome (o «Scheda cliente») apre la scheda del cliente.
- Grafica del modulo, primo passo: la riga in alto (frecce, titolo, Oggi, pranzo/cena, «+ Nuova prenotazione») è la stessa in Servizio, Planning, Mappa Tavoli e Mese.

## 2026-11-26 — Prenotazioni 2.48: il mese al posto della settimana `[core]`

### Cambiato
- Il tab «Settimana» diventa **«Mese»**: calendario del mese, e per ogni giorno i coperti di pranzo e di cena con una barra sulla capienza (rossa quando il turno è pieno), i coperti in opzione e le chiusure. Un tocco sul turno apre «Servizio» di quel turno, sul numero del giorno il Planning.

### Aggiunto (stessa 2.48)
- In «Servizio», **ingranaggio «Modifica servizio»** accanto a giorno e turno: sale aperte per quel servizio, fasce orarie e online, tavoli del turno, e i due bottoni rapidi **«Blocca le prenotazioni online»** (tutti gli orari del turno, anche su TheFork) e **«Chiudi servizio»** (solo amministratori; le prenotazioni già prese restano). Tutti e due chiedono conferma e si possono riaprire.
- **Matita** accanto alle sale: apre la Mappa Tavoli di quel turno, sulla stessa sala, pronta a spostare i tavoli.
- Servizio, Planning, Mappa Tavoli e Mese hanno la stessa larghezza di pagina.

## 2026-11-26 — Prenotazioni 2.47: si arriva su «Servizio» `[core]`

### Cambiato
- Aprendo Prenotazioni (dal menu, dalla Home o dall'azione rapida) si arriva sulla vista «Servizio», che è anche il primo tab. Il Planning resta subito dopo.

## 2026-11-26 — Prenotazioni 2.46: vista «Servizio», prenotazioni e tavoli insieme `[core]`

### Aggiunto
- **Prenotazioni › Servizio** (tab nuovo; Planning e Mappa Tavoli restano come sono): elenco del turno a sinistra, sala a destra. Toccando una prenotazione si accendono i suoi tavoli; toccando un tavolo si apre la sua prenotazione, con «Arrivato / Seduto / Completata» e «Modifica».
- **Striscia degli orari** sopra la sala (coperti sulla capienza e tavoli occupati): toccando un orario la sala si vede com'è a quell'ora; un tocco su un tavolo libero apre «Nuova prenotazione» con quel tavolo e quell'ora.
- Sul telefono: due schede, Elenco e Mappa, con il salto dall'una all'altra.

### Da sapere
- Non si trascina ancora una prenotazione su un tavolo: per cambiare tavolo si usa «Modifica» o la Mappa Tavoli.

## 2026-11-26 — Prenotazioni 2.45: niente più nome doppio su TheFork `[core]`

### Corretto
- Una scheda col solo cognome arrivava su TheFork con lo stesso nome in tutti e due i campi («Devasini Devasini»). Ora nel campo che manca va un trattino; se TheFork non lo accetta, si riprova da sola col nome ripetuto. Al ritorno dalla sincronizzazione né il trattino né il nome ripetuto finiscono sulla scheda di TRGB.

## 2026-11-26 — Prenotazioni 2.44: il numero cercato passa al cliente nuovo `[core]`

### Corretto
- Nel form, «Crea nuovo cliente» porta nei campi quello che era scritto nella ricerca: un numero nel telefono, un'email nell'email, un nome in nome e cognome. Prima andava riscritto.
- Invio a TheFork: una prenotazione salvata con una scheda senza telefono né email restava «solo TRGB» per sempre, anche aggiungendo il numero dopo. Ora resta «da mandare» e parte da sola al primo giro dopo che la scheda è completa; ripartono anche quelle già ferme. Nel form un avviso lo dice prima di salvare.

## 2026-11-26 — Prenotazioni 2.43: il form «Nuova prenotazione» in ordine `[core]`

### Cambiato
- **Orari** in griglia a caselle tutte uguali (4 per riga sul telefono, 7 sul computer); «Altro orario» è un campo a parte sotto la griglia.
- **Tavolo** a caselle divise per sala al posto della tendina: libero, occupato, bloccato, suggerito (verde); toccandone due si uniscono («1 + 2 · 8 posti»); «Assegna dopo» li toglie.
- Durata sulla stessa riga di Esterno e Seggioloni.

## 2026-11-26 — Prenotazioni 2.42 / sistema 6.14: quattro cose prese dal form di TheFork Manager (mig 249) `[core]`

Marco, dopo aver mandato le schermate dei due form di TheFork: «vai con le prime 4».

### Aggiunto
- **Carico sugli orari del form**: sotto ogni orario «+arrivi · coperti in sala/capienza» (`GET /prenotazioni/carico/{data}/{turno}`, stessa timeline del Planning).
- **Durata sulla singola prenotazione**: campo «Durata» (vuoto = regola del turno, passi di 30 minuti, «Tutto il turno»). `clienti_prenotazioni.durata_min`; la leggono il motore tavoli, `/motore/verifica?durata=` e la timeline. Vince anche sulla regola dei gruppi.
- **Titolo e lingua del cliente nuovo** (Sig./Sig.ra; lingua proposta dal prefisso, cambiabile): vanno sulla scheda e da lì a TheFork.
- **«Apri WhatsApp con la conferma, dopo il salvataggio»**: una spunta nel form nuovo; apre il messaggio di conferma e lo segna inviato.

### Da sapere
- La durata propria resta in TRGB: l'API di TheFork non la prende.
- Il consenso alle comunicazioni raccolto al telefono non c'è ancora: Marco deve decidere dove si scrive.

## 2026-11-26 — Produzioni 1.1: una produzione con la data vecchia non spariva dal registro, ma dall'elenco sì `[core]`

Marco, alla prima produzione vera (N27CKT, Amaro dell'Oste, datata 1/11): «non so se l'ha salvata». Era salvata, ma l'elenco mostrava solo le produzioni con data negli ultimi 7 giorni.

### Corretto
- L'elenco prende le produzioni prodotte **oppure registrate** negli ultimi 7 giorni, sempre raggruppate per giorno di produzione. Nessuna migrazione.

## 2026-11-26 — Cucina: Produzioni e codice lotto (cucinaProduzioni 1.0, sistema 6.13, mig 248) `[core]`

Marco: «logica produzione lotto che dia anno mese produzione e persona che l'ha prodotto però in una chiave non comprensibile al pubblico, 6/7 cifre». Poi: anche il giorno, numero produzione a 2 cifre, vanno bene le lettere; pagina nuova in Cucina; «admin, chef, sous chef e commis leggono e scrivono».

### Aggiunto
- **Codice lotto di 6 caratteri** (lettere e cifre, senza 0/1/I/O): dentro ci sono data di produzione, persona e numero produzione, rimescolati con una chiave segreta; il sesto carattere è di controllo. Solo TRGB lo sa rileggere. Vale fino al 16/03/2036.
- **Gestione Cucina › Produzioni e lotti** (`/cucina/produzioni`): elenco per giorno, «Nuova produzione» (cosa, chi, data, scadenza, etichette; il numero del giorno lo assegna TRGB), scheda con stampa dell'etichetta Brother 90×29 in due varianti («nome, scadenza e codice» o «solo il codice»), correzione di nome e scadenza, annullo, «Leggi un codice».
- Registro in `foodcost.db`: `cucina_produzioni`, `cucina_produzioni_persone` (mig 248). Sotto-modulo `ricette/produzioni` nella matrice Moduli.
- La chiave dei codici nasce da sola in `locali/<locale>/data/lotto_chiave.json` (finisce nei backup coi `*.json`).

### Da sapere
- Data, persona e numero non si correggono dopo: stanno dentro al codice. Si annulla e si registra di nuovo.
- Non provati: endpoint dal vero, pagina nel browser, stampa sulla Brother.

## 2026-11-26 — Acquisti 3.6: le fatture ferme in «Da registrare» su FIC entrano da sole `[core]`

Dopo aver visto l'elenco (44 fatture ferme da inizio ottobre, 3.594,71 €) Marco ha scelto: TRGB le importa senza aspettare la registrazione su Fatture in Cloud.

### Aggiunto
- La sync FIC ha una terza fase: scarica l'XML dei documenti di «Da registrare» e li importa come l'import XML manuale. Niente doppioni quando poi vengono registrati su FIC (uniti per P.IVA + numero + data).
- `POST /fic/da-registrare/importa` per lanciare solo questa fase; in Impostazioni Acquisti il risultato della sync dice quante ne ha prese da lì.

## 2026-11-26 — Acquisti/FIC: vedere le fatture ferme in «Da registrare» `[core]`

Marco: «alcune fatture come quelle di Bugan sono sicuro che vengano inviate, ma se restano su FIC poi non te le passa l'API». Vero: la sync legge solo le Spese registrate.

### Aggiunto
- `GET /fic/da-registrare` (admin, sola lettura): elenco live dei documenti di «Acquisti › Da registrare» di Fatture in Cloud (`/received_documents/pending`). Non scrive niente.

### Corretto
- `GET /fic/sync/count` dava 422: FIC ora vuole `per_page` ≥ 5.

### Aperto
- Se e come importare in TRGB le fatture ferme in «Da registrare» (FIC non permette di registrarle via API): decide Marco dopo aver visto cosa c'è.

## 2026-11-26 — Flussi di Cassa 1.24: l'import della banca non scarta più i movimenti gemelli `[core]`

Marco, riconciliando: «dovresti avere due importi da 1800… io ne vedo due». In banca c'erano, in TRGB uno solo. Confronto riga per riga con l'estratto 2–25/11: 13 movimenti persi su 169 (1 bonifico stipendio da 1.800 € e 12 commissioni da 0,85 €).

### Corretto
- **Dedup hard**: l'hash guarda solo i primi 40 caratteri della descrizione, e due bonifici dello stesso giorno e importo differiscono dopo (rif. `mb0b45561794` / `mb0b45561787`). Ora la seconda riga gemella dello stesso file prende un hash col numero d'ordine (`_dedup_hash_occorrenza`): la prima resta compatibile con lo storico, ricaricare lo stesso file non duplica.
- **Dedup soft** (formato pieno/vuoto, mig 058): bastava un movimento con stessa data e importo nell'altro formato per scartare tutte le righe gemelle (2/11: due commissioni presenti, otto perse). Ora è uno a uno: un movimento già abbinato non ne assorbe un altro.
- **Possibili duplicati** (`GET /banca/duplicati`): usava gli stessi 40 caratteri e, appena entrati i gemelli, li proponeva da eliminare (6 gruppi). Ora dentro un gruppo si separano le righe con codici di riferimento diversi (`_separa_per_riferimento`); restano solo le preautorizzazioni.
- Nessuna migrazione, nessun dato toccato. **Dopo il push**: ricaricare l'estratto di novembre → entrano 13 movimenti (provato su copia del DB vero: 13 nuovi, 156 doppioni, secondo giro 0).

### Test
- `tests/test_banca_import_gemelli.py` (5 casi).

### Aperto
- I mesi prima di novembre non sono stati controllati: per recuperare eventuali gemelli persi vanno ricaricati gli estratti mese per mese.

## 2026-11-26 — Prenotazioni 2.41: TRGB è la fonte, il form manda a TheFork `[core]`

Marco: «il form di inserimento dati… da ora vorrei che diventasse la nostra fonte, non inseriremo più da TheFork».

### Aggiunto
- Il form «Nuova prenotazione» riconosce la scheda da telefono o email mentre scrivi (numeri confrontati col prefisso: 0039…, +39…, spazi e punti non contano) e non lascia nascere un secondo cliente con lo stesso numero.
- Prefisso per paese accanto al telefono, coi più frequenti tra i clienti in cima; il paese propone la lingua.
- «Chi sta prenotando?»: le persone della scheda (clienti 3.51, `clienti_persone`); in Planning «Rosa Lucia · scheda Ravelli».
- Invio a TheFork delle prenotazioni prese a mano (`thefork_invio_service`): subito se l'orario è prenotabile online, altrimenti coda «da mandare» riprovata a ogni giro; modifiche e cancellazioni riportate; email di servizio per chi non ne ha una; gruppi mandati («da confermare su TheFork»). Segno sulla riga in Planning. **Nasce spento** (Impostazioni › TheFork).
- `app/utils/telefono.py` (platform): numeri in formato internazionale ed elenco dei prefissi.

### Note
- Mig 247, sistema 6.12. Non provati dal vero: endpoint, browser, invio reale, garanzia con carta.

---

## 2026-11-26 — Clienti 3.50: template di risposta ai clienti coi blocchi vivi `[core]`
Marco 25/11: «creiamo dei template di risposta alle mail (poi in futuro anche per WhatsApp); il primo è per la richiesta sul menù / prenotazione di Natale: ringrazia, espone menù e prezzo, se ho disponibilità avvisa che è possibile prenotare dando il link diretto». 26/11: fra tre strade sceglie i testi con blocchi vivi e approva le schermate.

**Aggiunto**
- Clienti › Impostazioni › «✉️ Template di risposta»: testo per la mail e versione corta per WhatsApp, con i blocchi `{nome}`, `{data}`, `{menu}`, `{prezzo}`, `{disponibilita}`, `{link_prenotazione}` che TRGB riempie quando si risponde. Ogni template può avere un'occasione (giorno, turno, «c'è posto se entra un tavolo da N persone») e un menù della libreria. Anteprima «come esce adesso» con la frase sui tavoli e gli avvisi.
- Clienti › Posta: «↩️ Rispondi con un template» su una mail di una casella del locale (testo ritoccabile, poi «Salva nelle Bozze»); nel «Rispondi» della casella del gestionale riempie il testo.
- Servizio platform `prenotazioni_posto_service.c_e_posto(data, turno, pax)`: la disponibilità vista dalla sala (fasce, limiti, motore per tavoli), per i moduli che non sono Prenotazioni.
- Connettore 1.25: `risposte_template`, `risposta_da_template` (sola lettura; la bozza resta `posta_bozza`).
- mig 246 `clienti_risposte_template` + chiave `risposte_link_prenotazione` in `clienti_impostazioni`. Sistema 6.11.

**Note**
- Nessun template nasce dal codice: il primo («Pranzo di Natale 2026») si crea dalla pagina, dopo aver messo il menù di Natale in libreria. Il link di prenotazione è vuoto finché Marco non lo scrive.
- Leggere e compilare: chi ha Clienti › Posta nella matrice Moduli; scrivere: admin.
- Provato: `tests/test_risposte_template.py` (12 casi), `c_e_posto` su una copia del DB, sintassi di backend e pagine (babel). **Non provato nel browser** né con una mail vera.

---

## 2026-11-26 — Prenotazioni 2.40: il tavolo arrivato da TheFork segue TheFork `[core]`
Marco 24/11: «perché vedo così differenza tra i tavoli assegnati su TheFork e quelli reali?» → 26/11: la priorità a TRGB «vale se è stato inserito MANUALMENTE da TRGB; ma se è nato dalla prima importazione no».

**Corretto**
- La regola del 13/11 teneva in TRGB il primo tavolo ricevuto da TheFork e scartava ogni cambio fatto dopo su TheFork (il 24/11: 7 prenotazioni, «tenuti quelli di TRGB: tavolo» nel registro). Ora `clienti_prenotazioni.tavolo_thefork` ricorda l'ultimo tavolo detto da TheFork: se quello in TRGB è ancora quello, segue TheFork; se è stato cambiato in TRGB resta.

**Note**
- Colonna al boot (`clienti_db`), nessuna migrazione numerata, sistema invariato.
- Le prenotazioni già arrivate con un tavolo diverso da quello di TheFork non si toccano (non si sa chi l'ha messo): al 24/11 le future con un tavolo erano 13.
- Provato: `tests/test_thefork_tavolo.py` 11 casi su DB in memoria. **Non provato** con TheFork vero.

---

## 2026-11-24 — Scorte & Frigoriferi 1.26: il Registro del frigo mostra tutto `[core]`
Marco: «possibile che il registro dei frigoriferi funzioni così? dovrei vedere tutto».

**Cambiato**
- Il tasto «Registro» dentro al frigo (Cucina iPhone) mostrava solo i «finiti» del regime conta: 15 righe in tutto, ferme all'8/11 da quando tutti gli articoli sono a movimenti. Ora è l'elenco di tutti i movimenti del posto, per giorno: carichi, scarichi, correzioni a mano, controlli di linea, spostamenti (da/verso), scarti, finiti, con chi e a che ora. Filtri per tipo, 30 giorni alla volta. «Finiti» resta com'era, con «Rimetti».
- `GET /cucina/scorte/movimenti/`: in più `altra_ubicazione` e `altro_ripiano` per gli spostamenti.

**Note**
- I dati c'erano già tutti (1.478 movimenti): mancava solo la schermata. Nessuna migrazione, sistema invariato.
- Provato: la query sui dati veri (Congelatore 1: 335 movimenti in 30 giorni), sintassi di backend e pagina. **Non provato nel browser.**

---

## 2026-11-24 — Backup 2.4: restore di prova settimanale e pagina di ripristino `[mixed]`
Marco, dopo il check del backup: «cosa puoi fare in merito?» → restore di prova «ok perfetto». Chiude T.7.

**Aggiunto**
- `scripts/restore_test.py`: riscarica l'ultimo giornaliero da Drive in una cartella temporanea e controlla ogni DB (integrity, righe confrontate col vivo) e ogni JSON. Non tocca i dati veri. Esito in `backups/.last_restore_test.json`, notifica se fallisce.
- `backup_db.sh` v2.4: lancia la prova dopo il daily delle 03:00, una volta a settimana. Nessun crontab da toccare.
- `check_backup_health.sh` v1.4: check 7 (prova fallita o più vecchia di 8 giorni).
- Card Impostazioni › Backup: riquadro «🧪 Restore di prova» (`/system/backup-health` → `last_restore_test`).
- `docs/ripristino_backup.md`: la procedura di ripristino che mancava (un DB, un file caricato, tutto il VPS).

**Note**
- I buchi del 1/6 e 1/8 erano il VPS spento per il rinnovo non andato sulla carta (Marco, 24/11): chiusi in `sicurezza_backup.md`.
- Provato: lo script sui 18 DB veri scaricati oggi (18/18, righe uguali al vivo) e con un DB troncato, uno svuotato e un JSON rotto (li trova tutti e tre); check 7 nei tre casi. **Non provato**: lo scarico da Drive con rclone e la card nel browser.
- Nessuna migrazione, versione di sistema invariata.

---

## 2026-11-24 — Comanda 2.4: schermo cucina in prova `[core]`
Marco: «ipotizziamo uno schermo touch per la cucina»; fra tre prove ha scelto i foglietti («deve ricordare molto il foglietto per avere una visione di tutto») e ha chiesto una modalità da provare su un iPad entrando da TRGB.

**Aggiunto**
- **Comanda › 🖥️ Schermo cucina** (`/comande/schermo`): pagina a tutto schermo con un foglietto per tavolo aperto, scritto come il foglio stampato; si aggiorna da sola, segnala «NUOVO»/«CAMBIATO» e i solleciti. Sola lettura: non segna «pronta».
- `app/services/comande_schermo.py`, `GET /comande/schermo/` (?reparto=), `tests/test_comande_schermo.py`. Nessuna tabella nuova.

---

## 2026-11-24 — Notifiche push, fase 2: le notifiche vere suonano sul telefono (mattone M.A) `[core]`
Dopo la prova sull'iPhone («funziona»: la push di prova arriva a schermo bloccato e apre TRGB), Marco sulla proposta dei tipi accesi: «ok proviamole». Nessuna migrazione numerata (una tabella al boot), sistema invariato. Connettore 1.24.

**Aggiunto**
- **Una notifica diventa push se il suo tipo è acceso.** `crea_notifica` avvisa `notifiche_push`, che manda la push a chi vede quella notifica nel campanello, su tutti i suoi dispositivi accesi. Parte in un thread: chi crea la notifica non aspetta e non si rompe se il servizio push è giù.
- **Accesi di partenza** (tabella `notifiche_push_regole`): giro osteria, risposte ai preventivi, posto liberato dalla lista d'attesa, evento confermato. Tutto il resto nasce spento: scadenze, pagamenti, turni restano solo nel campanello.
- **Impostazioni › Notifiche**: in cima il riquadro «📲 Push sul telefono», un interruttore per tipo, con a chi va e quante ne sono arrivate negli ultimi 30 giorni (`NotifichePushRegole.jsx`; `GET /notifiche/push/regole`, `PUT /notifiche/push/regole/{tipo}`, solo admin).
- **Strumento `notifica_crea` nel connettore** (platform, solo admin): una notifica nel campanello per ruoli e/o utenti, per il giro mail + WhatsApp (tipo «giro»). «admin» comprende superadmin. `notifiche_service.crea_per_destinatari` controlla tutto prima di scrivere.
- `tests/test_notifiche_push.py`: da 19 a 32 prove.

**Da sapere**
- La push segue il campanello, non lo allarga: nel campanello il ruolo si confronta per uguaglianza, quindi una notifica mandata ad «admin» un superadmin non la vede e non gli suona. Vale per gli avvisi di scadenze e per le risposte ai preventivi (ruoli da `preventivi_avviso_ruoli`). Da decidere con Marco.

---

## 2026-11-24 — Testata fuori da sotto l'orologio su iPhone e iPad (Header 6.3) `[core]`
Marco, provando le notifiche dall'iPhone: «questo è un problema noto, la parte alta resta sotto la zona dell'isola dinamica/orologio e non è accessibile». Aprendo TRGB dall'icona sulla Home la pagina arriva fin sotto la barra di stato (`viewport-fit=cover` + barra trasparente) e la testata, attaccata in cima, ci finiva sotto: campanello, menu e utente non si toccavano. Solo frontend.

**Corretto**
- `Header.jsx` 6.3: la testata scende della zona sicura in alto (`env(safe-area-inset-top)`); in Safari normale e su computer non cambia niente. Il menu dei moduli e il pannello delle notifiche (`NotifichePanel.jsx` 1.2) si fermano prima del bordo utile dello schermo, così il piede e il riquadro delle push restano a vista.
- `VediCome.jsx`: con la striscia «Vedi come» accesa la zona sicura la prende la striscia, e «Torna a me» si tocca.

**Resta**
- Le pagine che calcolano la propria altezza togliendo i 56 px della testata (Dashboard Sala, Home su schermo largo, elenchi fatture) su iPhone dalla Home possono risultare più alte dello schermo di quanto è alta la zona dell'orologio. Da guardare sul telefono.

---

## 2026-11-24 — Notifiche push sui dispositivi, fase 1 (mattone M.A) `[core]`
Marco, dal giro mail: «queste notifiche potrebbero arrivare anche sull'app?». Il campanello c'è ma non avvisa sul telefono. Tre strade proposte, scelta: «Lavoriamo la A; ma ricordiamoci che l'obiettivo è sempre C» (push dalla PWA adesso, app nativa come obiettivo); struttura approvata sul mockup. Spec: [spec_notifiche_push.md](spec_notifiche_push.md). Nessuna migrazione numerata (tabelle al boot), sistema invariato (6.10). Il backend è uscito dentro il push 85878008; il frontend è da pushare.

**Aggiunto**
- `app/services/notifiche_push.py` (platform): dispositivi di ogni utente, chiavi del locale generate da sole e cifrate con `TRGB_SECRET_KEY`, invio web push (cifratura RFC 8291 e firma VAPID con `cryptography`, nessuna libreria nuova), a canali per accogliere domani l'app nativa. Un dispositivo sparito viene tolto, dopo 5 invii falliti di fila viene spento.
- Tabelle `notifiche_dispositivi` e `notifiche_push_config` in `notifiche.sqlite3`.
- `GET /notifiche/push/stato`, `POST /notifiche/push/dispositivi`, `DELETE /notifiche/push/dispositivi/{id}`, `POST /notifiche/push/prova`: tutti i ruoli, ognuno i suoi dispositivi.
- Service worker: mostra la push e, al tocco, apre la pagina giusta di TRGB.
- Pannello del campanello: in fondo «📲 Notifiche su questo dispositivo» con **Attiva**, **Prova**, **Spegni** e l'elenco degli altri propri dispositivi (`components/NotifichePush.jsx`, `utils/push.js`).
- `tests/test_notifiche_push.py`: 19 prove, la cifratura contro l'esempio dell'RFC.

**Non ancora**
- Le notifiche vere non diventano push: arriva con la fase 2 (interruttori per tipo e destinatari). Oggi parte solo la push di prova.

---

## 2026-11-24 — Prenotazioni 2.39: formato iPhone `[core]`
Marco: «modulo prenotazioni, ottimizzazione formato iPhone… chiaramente deve rimanere ottimizzato anche per iPad». Solo frontend.

**Cambiato**
- **Planning** sotto i 640 px: schede al posto della tabella, dettaglio a tutta larghezza con «👤 Scheda cliente», intestazione del turno e barra della data che vanno a capo, tasti da pollice. Su iPad dritto le etichette vanno a capo e la colonna «Stato» non esce più dalla tabella.
- **Nuova/Modifica prenotazione**: sul telefono a tutto schermo, titolo e «Salva» sempre a vista, campi a 16 px (Safari non ingrandisce la pagina).
- **Settimana**: un giorno per riga. **Archivio**: ricerca e filtri anche sotto i 1024 px (prima mancavano), elenco a schede sul telefono. **Mappa**: riquadri sotto la sala. **Fasce**, **mini-calendario**, **Recensioni**: misure da pollice.
- Menu del telefono: «Editor Tavoli» sotto «Meglio dal computer».

**Aggiunto**
- `frontend/src/hooks/useTelefono.js` (platform): vero sotto i 640 px, per le pagine che sul telefono cambiano forma.

---

## 2026-11-24 — Ponte di stampa 1.0 (mattone M.M) + Comanda 2.3: le comande escono sulle stampanti `[mixed]`
Marco: «poi pensiamo alla stampa». Proposta sulle [tavole](https://claude.ai/artifact/9Qck2hjpJGCXwmi6PY6FuK) (come gira, due fogli, le chiamate); ha scelto il foglio «con le aggiunte» e «sulle chiamate non scrivere STORNO ma ANNULLA». Prova su carta in osteria con un kit a parte: la stampante capisce tutto, per gli accenti serve `FS .`. Poi: «il ponte è già attivo e posso testare il lancio da TRGB?». Sistema 6.10.

**Aggiunto**
- **Mattone M.M, ponte di stampa** `[core]`: `ponte/ponte.py` gira su un computer nella rete del locale, chiede a TRGB i fogli già impaginati, li porta alla stampante e riferisce l'esito. Chiama sempre lui: sul router non si apre niente. `stampa_escpos` (righe → byte ESC/POS), `ponte_service` (stampanti, tempi, token, coda, fonti), `/ponte`, `ponte.sqlite3` al boot.
- **Foglio di cucina** della Comanda (`comande_stampa`): comanda intera con la fascia nera sull'uscita che va, «VAI CON LA PREPARAZIONE», «SOLLECITO», «ATTENDI», «ANNULLA»; allergie del tavolo; «PROVA - NON PREPARARE» sui conti in prova.
- **Comanda › Impostazioni › Stampa**: stato del ponte, «Crea il token», stampanti (indirizzo, accesa), tempi, «Foglio di prova»; in Reparti «stampa su».
- **Comanda › Invii**: com'è andata la stampa di ogni invio e «Ristampa». **Tavoli e Invii**: «Stampa ferma» se una stampante è accesa e il ponte tace.
- `POST /comande/invii/{id}/ristampa`; `GET /ponte/lavori/`, `POST /ponte/lavori/esito` (token del ponte); `GET /ponte/stato/`; `GET/PUT /ponte/impostazioni/`, `POST /ponte/token/`, `POST /ponte/prova/` (admin).
- Seme `locali/tregobbi/seeds/ponte.json` `[locale:tregobbi]`: le due SOL801 (spente) e i tempi scelti da Marco (2 s, 1 min, 10 min).

**Note**
- **Le stampanti nascono spente**: dopo il push non esce niente finché non si crea il token, si avvia il ponte e si accende una stampante. Un invio fatto a stampante spenta non esce nemmeno accendendola dopo.
- Un foglio più vecchio di `scadenza_minuti` non esce più da solo: resta «non stampato» e si ristampa a mano.
- Il ponte stampa solo verso indirizzi della rete del locale. Del token TRGB tiene l'impronta, non il valore.
- **Senza internet in osteria non stampa niente** (la Comanda vive sul server). Avviso con notifica e Raspberry: da fare.
- Nessuna migrazione numerata: `ponte.sqlite3` e le colonne `comande_invii.stampa_*`, `comande_reparti.stampante` nascono al boot (solo ADD COLUMN). Mattone nuovo → sistema 6.10, comande 2.3.
- Provato: coda, token, ruoli, foglio, ristampa, scadenza e il programma del ponte vero contro una stampante finta (TestClient + server di prova); pagine in un browser; i fogli su carta col kit del 24/11 (`claude/ponte_prova/`). **Non provato:** il ponte vero contro il server vero e una stampante vera, e la stampa insieme a iPratico.

---

## 2026-11-24 — Comanda 2.2: tutto lo schermo su iPad e telefono, chi è al tavolo anche senza prenotazione `[core]`
Marco, dopo la 2.1: «ottimizza lo spazio sull'iPad e sull'iPhone nelle due versioni»; «"batti qui" è brutto, metti o i puntini oppure modifica»; «se non c'è la prenotazione dammi la possibilità di inserirla come walk-in, oppure di scegliere altro cliente, oppure di creare nuovo cliente, oppure di selezionarne uno tra gli altri prenotati; in ogni caso dovresti sistemare la cosa anche sulle prenotazioni». Sempre in prova.

**Aggiunto**
- **Chi è al tavolo, sempre**: all'apertura o dal conto si sceglie un prenotato di quel tavolo, «🚶 Walk-in», un cliente che c'è già (ricerca per nome o telefono), un «＋ Cliente nuovo» (cognome, nome, telefono) o un altro prenotato del giorno. «Nessuno» resta possibile.
- **Prenotazioni segue il conto**: un prenotato va «Seduto» sul tavolo del conto; per walk-in, cliente e cliente nuovo nasce una prenotazione di oggi, canale «Walk-in», già seduta; coperti e «Sposta» la aggiornano; «Chiudi tavolo» la segna «Completata»; «Annulla conto» e «Nessuno al tavolo» rimettono tutto com'era (la prenotazione nata dal conto si elimina, non si annulla).
- Interruttore **«Aggiorna Prenotazioni»** in Comanda › Impostazioni (`prenotazioni_aggiorna`, acceso).
- `GET /comande/clienti/?q=` (nome, ultime 4 cifre del telefono, visite, allergie); `ospite` in `POST` e `PATCH /comande/conti/`; `avviso` nella risposta quando Prenotazioni non si è aggiornata.

**Cambiato**
- **Spazio**: Tavoli senza titolo e con una sola barra, griglia più fitta (i 31 tavoli dell'osteria in una schermata di iPad, 3 colonne su telefono), mappa alta quanto lo schermo. Conto con la testata su una riga e i due pannelli alti fino in fondo, «Invia comanda» sempre a vista; su telefono le azioni del tavolo stanno in «⋯».
- **«Batti qui» non c'è più**: ogni uscita ha «⋯» con «＋ Aggiungi qui» (e «Invia sollecito» / «Attendi» su quelle andate); in alto «Si aggiunge in Uscita N».
- `prenotazioni_giorno_service` 1.1: oltre a leggere, scrive — con le funzioni del Planning (`crea_prenotazione`, `modifica_prenotazione`, `cambio_stato`, `search_clienti`), mai sul DB a mano, tranne l'eliminazione della prenotazione nata da un conto.

**Note**
- **Le scritture in Prenotazioni sono vere anche se la Comanda è in prova**: un tavolo di prova aperto con un prenotato lo segna «Seduto», un walk-in di prova entra nel Planning di oggi. «Annulla conto» rimette a posto; per provare senza toccare Prenotazioni si spegne l'interruttore.
- Al cliente non parte niente (né mail né WhatsApp), a TheFork nemmeno.
- Una prenotazione sta su un solo conto aperto. Se Prenotazioni rifiuta (turno chiuso, passaggio di stato non ammesso) il conto si apre lo stesso e lo dice; il cliente nuovo invece non si crea.
- Da verificare: i walk-in oggi arrivano da TheFork Manager; segnati anche in Comanda rischiano di comparire due volte nel Planning.
- Nessuna migrazione numerata (tre colonne al boot, solo ADD COLUMN). Versione di sistema invariata, comande 2.2.
- Provato: router col TestClient sul **codice vero del Planning** e un DB clienti con la sola forma di quello vero (walk-in, cliente, cliente nuovo, altro prenotato, cambio, annullo, chiusura, «Da confermare», turno chiuso, interruttore spento, prenotazione già seduta altrove); giro delle pagine in un browser a 1180×820, 820×1180 e 390×844 contro quel server; passaggio dello schema su una copia del DB comande vero (DB veri intatti). **Non provato:** server vero, iPad vero; sulle prenotazioni vere non è stata fatta nessuna scrittura.

---

## 2026-11-24 — Vini 4.21: tag NFC sugli scaffali della cantina `[core]`
Dopo i ripiani dei frigo, anche la cantina: un tag NFC (sotto la stessa etichetta Brother col cerchio) apre la Cantina da iPhone già sul posto. Si può etichettare **per fila** («Scaffale 3 · Fila B» mostra solo quella fila) o **per scaffale** («Scaffale 3» mostra tutte le sue file); i frigo dei vini, i posti senza file (Cantina Centrale, Bancone, Zone Matrice…) e la Matrice hanno il loro tag. Toccando una bottiglia si apre la scheda con vendita, carico, scarico e conta, e «‹» torna al posto. Nella cantina c'è il nuovo «🏷️ Tag» (admin, sommelier, capo sala): per ogni posto e ogni fila «🔗 Copia» per NFC Tools e 🖨️, più le due stampe in blocco «Per fila» e «Per scaffale». Il formato delle etichette e il Copia link stanno ora in `utils/etichetteTag.js`, usato anche dalla cucina (CucinaMobile 1.15, stesso risultato). Solo frontend, nessuna migrazione. `modulo_vini.md` riga «Cantina mobile».

## 2026-11-24 — Comanda 2.1: il tavolo si lega alla prenotazione `[core]`
Marco, dopo aver pushato la 2.0: «aggiungi già il collegamento con le prenotazioni, quindi sul tavolo posso linkare la persona che ha la prenotazione». Sempre in prova.

**Aggiunto**
- **Tavoli prenotati in vista**: un tavolo libero con una prenotazione del turno scritta sopra dice ora, nome e coperti, in elenco e in mappa (bordo indaco). Un tavolo aperto e legato mostra chi c'è seduto.
- **Chi è al tavolo**: aprendo un tavolo si sceglie la prenotazione. Se su quel tavolo ce n'è una sola possibile è già proposta, coi suoi coperti; se no sceglie chi apre. «Senza prenotazione» per i passanti, «Un'altra…» per pescare fra tutte quelle del giorno.
- **Scheda sul conto**: nome, ora, coperti prenotati, allergie in evidenza (prenotazione + scheda cliente), note, occasione, seggioloni. «Cambia» e «Togli il collegamento».
- `GET /comande/prenotazioni/` (`?data=`), `prenotazione_id` in `POST` e `PATCH /comande/conti/`, colonna `comande_conti.ospite`.
- Servizio platform `prenotazioni_giorno_service` (sola lettura): la Comanda non importa niente dal modulo Prenotazioni.

**Note**
- In Prenotazioni **non si scrive niente**: stato e tavolo della prenotazione restano quelli. Se legare deve segnare «Seduto» lo decide Marco.
- Stessi ruoli delle comande, che sono già quelli del Planning; niente telefono né email in queste risposte.
- Nessuna migrazione numerata (una colonna al boot, solo ADD COLUMN). Versione di sistema invariata, comande 2.1.
- Provato: router col TestClient (lega all'apertura, cambia, slega, prenotazione inesistente o cancellata, sposta, chiusura); scenario sulle 13 prenotazioni vere del 24/11 con una copia del DB comande (DB clienti solo letto, DB veri intatti); pagine in anteprima con un browser a 1180 e 390 px, coi nomi cambiati. **Non provato:** server vero, iPad vero.

---

## 2026-11-24 — Comanda 2.0: «vai e attendi», conto a elenco, mappa dei tavoli `[mixed]`
Marco ha mandato 83 screen di iPratico e 5 foto degli scontrini di cucina: l'osteria lavora a «vai e attendi» (la comanda parte intera, divisa per uscite, e ogni uscita si chiama). Fra le due schermate disegnate ha scelto il conto a elenco: «la tessera ha senso quando ci sono le foto dei piatti (ma io non la uso)». E: «su iPratico non c'è una mappa, è un limite». Sempre in prova.

**Aggiunto**
- **Uscite libere che vanno o attendono**: «Invia comanda» manda tutto ai reparti, la prima uscita nuova va e le altre attendono; «Vai con la preparazione» su un'uscita che attende (il reparto riceve di nuovo i suoi piatti), «Attendi» e «Invia sollecito» su una andata. `POST /comande/conti/{id}/uscite/{n}/vai|attendi|sollecita`, tabella `comande_uscite`, colonna `comande_invii.azione`.
- **Tasti rapidi con la loro uscita** (`comande_tasti_rapidi.uscita`): dal seme dell'osteria lo stuzzico cade nella 1 e il pane nella 2, dovunque si stia battendo; «Nuova uscita» le salta.
- **Mappa dei tavoli**: la piantina disegnata in Prenotazioni, una scheda per sala, tavoli colorati per stato. `tavoli_sala_service` 1.1 dà posizioni ed elementi.
- **Tavoli**: «Uscita 2 di 5 · 12 min», minuti dall'apertura (contati dal server), «sollecitata», filtro «Miei».
- **Sposta**: il conto passa a un tavolo libero (l'API c'era dalla 1.0, mancava il tasto).

**Cambiato**
- **Conto a elenco**: catalogo a sinistra (gruppi in colonna, voci in lista), comanda per uscite a destra sempre a vista; su telefono si alternano. Il catalogo non è più una finestra.
- **Invii**: la comanda è divisa per uscite con «va / attende»; le chiamate dicono cosa sono (vai, attendi, sollecito).
- **Impostazioni**: tolte le uscite fisse (quante uscite, uscita di partenza per famiglia); ogni tasto rapido ha la sua uscita. Le quattro chiavi restano nel DB, non lette.
- Le uscite si chiamano «Uscita 1», «Uscita 2»; «Subito» resta solo sui conti nati con la 1.x. `POST /comande/conti/{id}/via` resta e fa «vai».

**Note**
- Nessuna migrazione numerata: `init_comande_db()` crea `comande_uscite` e aggiunge due colonne (solo ADD COLUMN). Versione di sistema invariata, comande 2.0.
- Provato: router col TestClient (stati delle uscite, chiamate, seconda e terza comanda, limiti, sposta); una copia del DB comande di produzione portata da 1.1 a 2.0 (integrity ok, DB veri non toccati); scenario coi dati veri (506 articoli, 31 tavoli, 23 elementi di piantina); le quattro pagine montate in un'anteprima coi componenti veri di TRGB e guardate con un browser a 1180 px e 390 px, clic compresi. **Non provato:** il server vero e un iPad vero.
- Non fatto, da decidere con Marco: varianti a gruppi, nome corto per la cucina, unisci ordine, cambio cameriere.

---

## 2026-11-24 — Backup 2.3: file caricati nel backup, watchdog su tutti i DB, docs riallineate `[mixed]`
Marco: «è un po' che non controlliamo il sistema di backup… fai un check». Esito in `claude/check_backup_2026-11-24.md`; stato sul VPS verificato da Marco via ssh (healthy, 17 DB su 17, crontab corretto).

**Aggiunto**
- `backup_db.sh` v2.3: nel `--daily` entrano `/home/marco/trgb_uploads/` e `locali/tregobbi/data/uploads/` (copia additiva in `app/data/backups/uploads/` e su Drive in `TRGB-Backup/db-uploads/`, mai cancellazioni). Prima non erano in nessun backup.
- JSON di configurazione scoperti da soli (oltre ai 5 core: auth_settings, email_settings, email_caselle…).
- `check_backup_health.sh` v1.3: check 6 sulla copia dei file caricati.

**Cambiato**
- Watchdog e card Impostazioni › Backup (`/system/backup-health`): lista DB dinamica al posto dei 10 fissi di maggio (7 DB nati dopo non erano sorvegliati). Integrity check con `immutable=1`: niente più `-shm`/`-wal` in `last_known_good/`.
- Sync runbook su Drive: esclusa `locali/*/data/` (DB vivi copiati a caldo).
- `setup-backup-and-security.sh`: installa il cron vero (orario, 03:00, 18:00, watchdog 15,45).
- Docs: `sicurezza_backup.md`, `database.md` §1 (17 DB) e §15, `deploy.md` §10, `installazione_nuovo_server.md`, TODO di `problemi.md`.

**Note**
- Provato: sintassi e un giro completo (orario, daily, watchdog) in una cartella di prova con uno `sqlite3` finto. **Non provato** col vero `sqlite3` del VPS: dopo il push guardare `backup_health.log` e il daily delle 18:00 o 03:00.
- Nessuna migrazione, versione di sistema invariata.

---

## 2026-11-24 — Comanda 1.1: coperto in conto da solo, tasti «Stuzzico» e «Pane», calici dalle bottiglie in mescita `[mixed]`
Marco, dopo lo studio su come l'osteria usa iPratico ([studio_ipratico_comanda.md](studio_ipratico_comanda.md)): «mettiamo i calici così perché al momento non sono linkati col sistema; in futuro tramite TRGB selezioneremmo il calice aperto. Sistema quello che già hai capito». Sempre in prova.

**Aggiunto**
- **Coperto**: all'apertura del tavolo entra in conto da solo (quantità = coperti) e li segue se cambiano; non va a nessun reparto e non blocca la chiusura. Dal tasto dei coperti si mette in omaggio o si rimette a prezzo (`POST /comande/conti/{id}/coperto`). Nome, prezzo e acceso/spento in Impostazioni.
- **Tasti rapidi** in cima al conto: righe a 0 € che avvisano un reparto («Stuzzico ×4», «Pane e Grissini ×2»), quantità proposta dai coperti. Tabella `comande_tasti_rapidi` (al boot, nessuna migrazione numerata), gestiti da Impostazioni.
- Seme del locale `locali/tregobbi/seeds/comande.json` `[locale:tregobbi]`: coperto «Servizio, pane e stuzzico» a 5 €, tasti Stuzzico, Pane e Grissini, Pane senza glutine, Rimpiazzo Pane. Riempie solo ciò che manca; nel codice i valori sono neutri (coperto spento, nessun tasto).

**Cambiato**
- **Calici** del catalogo = le bottiglie in mescita (`BOTTIGLIA_APERTA`), qualunque vino sia, col prezzo al calice (o la regola del widget Calici se manca). Prima: solo i vini con `VENDITA_CALICE` e IPRATICO (3 articoli; oggi 9).

**Note**
- Provato: router con TestClient (apertura, coperti, omaggio, tasti, invio, impostazioni, errori), service e catalogo coi DB veri su un DB comande di prova, parse delle pagine. **Non provato** dal vivo nel browser.
- Come escono i piatti e le schermate restano come nella 1.0: si decidono con gli screen di iPratico (roadmap CO.8).

---

## 2026-11-24 — Clienti 3.49 + sistema 6.9: si risponde su WhatsApp da TRGB `[core]`
Marco, dopo la pagina «💬 WhatsApp» (3.47): «possiamo inviare messaggi da lì?» → «procedi».

**Aggiunto**
- Casella per scrivere sotto la chat: il testo parte dal numero dell'osteria via API YCloud (`sendDirectly`, `YCLOUD_API_KEY` nel `.env`) e compare anche nell'app sul telefono. Solo entro 24 ore dall'ultimo messaggio del cliente (regola di WhatsApp): la pagina dice quanto resta, poi la casella si spegne con «rispondi dal telefono».
- Mig 245 `clienti_wa_invii`: ogni invio con chi l'ha scritto, testo, esito, errore, stato di consegna; il messaggio partito entra nella chat con fonte «da TRGB (utente)» e le spunte ✓ / ✓✓ / ✓✓ blu dal webhook `whatsapp.message.updated`. Non partito → fumetto rosso con l'errore, la chat resta da rispondere.
- Sotto-modulo `clienti/whatsapp_scrivere` («WhatsApp · scrivere», admin + capo sala) separato dalla lettura.
- Impostazioni › WhatsApp: riga «Scrivere dalla pagina» (chiave presente/manca); guida § Y punto 5.

**Note**
- Costi: dal 01/10/2026 Meta fa pagare le risposte via API oltre le 1.000 gratuite al mese per numero; YCloud le scala dal credito, senza ricarichi. Dal telefono restano gratis.
- Q non scrive su WhatsApp (istruzioni del connettore).

---

## 2026-11-24 — Clienti 3.48 + connettore 1.22: i preventivi da Q, dalla creazione all'invio `[core]`
Dal giro mail del 24/11 (gruppo TheFork di Mor): Q non poteva né creare né mandare un preventivo. Marco: «facciamo da 7 a 11» della lista «cosa manca».

**Aggiunto**
- Connettore: `menu_libreria`, `preventivo_crea` (menù dalla libreria per nome corto, duplicando un preventivo, o copiando singoli menù), `preventivo_aggiorna`, `preventivo_menu` (libreria, copia, aggiungi coi piatti, prezzi singolo/doppio, sconto, togli, ordina), `preventivo_invia` (email in due tempi: anteprima con codice, poi il «manda» di Marco; WhatsApp: link + registrazione), `preventivo_stato` (col motivo nello storico), `preventivo_proroga`, `preventivo_libera_tavolo`, `preventivo_elimina`. Link alla pagina in ogni risposta, anche in `preventivo_leggi` e `preventivo_conferma`.
- `preventivi_service.duplica_menu(verso_preventivo_id=)`: copia un menù in un altro preventivo.
- `tests/test_connettore_preventivi.py` (10 test su una copia dei DB, senza rete).

**Cambiato**
- `posta_elenco`: `dove` anche come parola sola; `posta_bozze`: `stato` «tutte» o vuoto.

**Note**
- Il codice degli strumenti (tranne `menu_libreria` e i menù dalla libreria) è uscito col push 09b80c7e di Clienti 3.47.
- «Carica da template» in Nuovo preventivo non è un guasto: carica le condizioni della testata, non i menù; i menù pronti stanno nella libreria dei menù.

---

## 2026-11-24 — Clienti 3.47 + sistema 6.8: la pagina «💬 WhatsApp» e Posta/WhatsApp dalla matrice Moduli `[core]`
Marco: «costruiamo una pagina come Posta per WhatsApp», per admin + capo sala «(anche la posta)», con i flag della matrice Moduli per accendere e spegnere tutto a tutti.

**Aggiunto**
- Clienti › 💬 WhatsApp (`/clienti/whatsapp`): elenco chat Da rispondere · Chiuse dal cliente · Tutte, periodo, ricerca per nome, numero o parole; chat a fumetti con la fonte di ogni messaggio; si aggiorna da sola ogni minuto; tab col numero da rispondere.
- «✓ Gestita» (mig 244, `clienti_wa_gestite`): la chat esce da «da rispondere» finché il cliente non riscrive; vale anche per il giro (stato `gestita`, connettore 1.21).
- «💬 Apri in WhatsApp» (wa.me, TRGB non manda niente) e «👤 Scheda cliente».
- M.G 1.1: `richiede_sotto_modulo` / `ha_sotto_modulo` / `ruoli_sotto_modulo` — il backend segue la matrice Moduli come il frontend.

**Cambiato**
- Posta: da solo admin a sotto-modulo `clienti/posta` (admin + capo sala), backend e frontend; configurare le caselle resta admin. Sotto-moduli `clienti/posta` e `clienti/whatsapp` aggiunti da soli al runtime.
- Le rotte di lettura WhatsApp (`conversazioni`, `cerca`, nuove `chat/{numero}` e `…/gestita`) seguono il sotto-modulo `clienti/whatsapp`; collegamento, conservazione e chiusure restano admin.

---

## 2026-11-24 — Comanda 1.0 (in prova) + sistema 6.8: TRGB prende le comande `[core]`
Marco, dopo lo studio di fattibilità sulla cassa: il progetto si divide in tre moduli (Comanda, Cassa, Fatture in uscita) e si parte dalla Comanda. Finché non c'è la Cassa resta **in prova**: in servizio si usa iPratico.

**Aggiunto**
- Modulo nuovo `comande` (manifesto `core/moduli/comande/module.json`, DB `comande.sqlite3` creato al boot): conti aperti per tavolo con coperti, righe per uscita (Subito, 1ª…), invii ai reparti con la fotografia delle righe, «via» dell'uscita, storni con motivo, chiusura e annullo. Ruoli: admin, capo sala, sala, sommelier; impostazioni solo admin.
- Servizio platform `catalogo_vendita`: tutto ciò che si batte in sala, riletto ogni volta da carta del momento, degustazioni, piatti del giorno, Menù Business, menu template, vini (bottiglia e calice) e Carta Bevande, con gli SKU di iPratico dove esistono (0123, B0045, M0012). 500 articoli al 24/11.
- Servizio platform `tavoli_sala_service`: i tavoli di Prenotazioni per gli altri moduli.
- Pagine `/comande` (tavoli per sala), `/comande/conto/:id` (conto da telefono, catalogo con ricerca, prezzo a voce, fuori carta), `/comande/invii`, `/comande/impostazioni` (uscite, reparti cucina/sala, famiglia e gruppo → reparto). Voce «📝 Comanda» nel menu e in Home.

**Note**
- Nessuna stampa ancora: gli invii aspettano il ponte locale (prossima sessione, CO.2).
- Il seed `modules.json` non è toccato: il modulo entra nei permessi da `DEFAULT_MODULES` + `MODULI_DA_AGGIUNGERE`, senza riscrivere i ruoli scelti da Impostazioni.
- Test: logica provata con i DB veri del locale su un `comande.sqlite3` temporaneo (catalogo, apertura, doppio tavolo, righe, prezzo a voce, fuori carta, invio, via, storno, impostazioni, chiusura); router provato con TestClient (dipendenze finte: ruoli, 403, 404, 400); JSX controllati col parser Babel. Nessuna migrazione numerata.

## 2026-11-24 — Login 2.4: dopo il PIN si arriva al link aperto `[core]`
Segnalazione di Marco: aprendo un link senza essere entrati (contatto della rubrica, QR, tag NFC del frigo) compariva il PIN e poi si finiva in Home, mai sulla pagina del link; da entrati il link andava diretto.

**Causa**
- `LoginForm` dopo il PIN riportava sempre a «/» (regola del 10/07/2026: «Home, non l'ultima pagina aperta»).
- Col pass scaduto in memoria il link si perdeva ancora prima: la prima chiamata dava 401 e `apiFetch` ricaricava su `/login`.

**Risolto**
- `utils/dopoLogin.js`: il link d'arrivo si tiene per dopo il PIN se si era senza pass, o se il pass era già morto all'apertura (nessuna chiamata col pass riuscita prima del 401: passa il ricaricamento in `sessionStorage`). Dopo «Esci» (`handleLogout` riparte da «/») o se la sessione scade mentre si lavora: Home, come prima.
- Indirizzi non validi (`/`, `/login`, `/accesso-q`, altri siti) non diventano destinazioni.

**Note**
- Test: `node tests/test_dopo_login.mjs` (7 ok); JSX controllati col parser Babel. Nessuna migrazione, solo frontend.

## 2026-11-24 — Clienti 3.46: il link «TRGB» nella rubrica del telefono `[core]`
Marco aveva aggiunto il nome a un contatto «TG Agazzi» dall'iPhone: la rubrica è in sola lettura, quindi la modifica restava solo sul telefono (TRGB risponde 403) e si sarebbe persa alla prima modifica del cliente in TRGB. Scelta di Marco: niente scrittura dal telefono, un link per correggere in TRGB.

**Aggiunto**
- Ogni contatto della rubrica ha il link «TRGB» (`item1.URL` + `X-ABLabel`) alla scheda del cliente, `<app>/clienti/<id>`: si tocca, si corregge in TRGB dietro al login, e la rubrica porta la correzione su tutti i telefoni. Indirizzo da `TRGB_APP_URL` o da `locale.json` «dominio_app», vuoto = niente link (`clienti_rubrica_service._url_app`).

**Note**
- Cambiano tutte le schede: alla prima sincronizzazione dopo il push i telefoni riscaricano la rubrica intera (~4.660 contatti) e le modifiche fatte a mano sui contatti TG spariscono.
- Test: `tests/test_rubrica_vcard.py` (6 ok). Nessuna migrazione.

## 2026-11-24 — Scorte & Frigoriferi 1.25: il contenuto del pezzo si salva anche dalla scheda articolo `[core]`
Trovato inserendo gli articoli della carta Inverno 2027: creando o modificando un articolo con `contenuto_um` (g, ml, pz, porz) la risposta era sempre 422 «contenuto_um non valido: 'ml'», anche col valore giusto.

**Risolto**
- `POST /cucina/scorte/articoli/` e `PATCH /cucina/scorte/articoli/{id}`: `contenuto_um` validato da `controllo_menu.normalizza_um_contenuto` (minuscolo, vuoto = nessuno). Prima passava dalla `valida()` delle liste chiuse di Scorte, che mette i valori in MAIUSCOLO e quindi non trovava mai «ml» fra {g, ml, pz, porz}.

**Note**
- Il Controllo menu (porzioni per pezzo) scriveva il contenuto direttamente e funzionava già: il bug toccava solo chi passa dalle API degli articoli (oggi nessuna pagina manda il campo).
- Test: `python3 tests/test_contenuto_um.py` (4). Nessuna migrazione.

## 2026-11-23 — Clienti 3.45: WhatsApp tramite YCloud + chat «chiuse dal cliente» `[core]`
Il collegamento diretto a Meta non passa senza essere Tech Provider; il numero dell'osteria è stato collegato in coexistence a YCloud (provato: messaggi in arrivo, risposte dall'app e storico visibili in YCloud). TRGB ora riceve da YCloud.

**Aggiunto**
- `POST /clienti/whatsapp/ycloud` (pubblico, firma `YCloud-Signature` con `YCLOUD_WEBHOOK_SECRET`): messaggi dei clienti, risposte scritte dall'app sul telefono, storico, risposte dalla casella YCloud (contano come risposta), rubrica dell'app, avvisi su account e numero (scollegato → notifica agli admin). Stesse tabelle di prima: conversazioni, ricerca e giro non cambiano.
- Chat «chiuse dal cliente»: se dopo la nostra risposta il cliente scrive solo grazie/ok/emoji, la chat non è «da rispondere» ma in un gruppo a parte. Parole e lunghezza massima modificabili (`PUT /clienti/whatsapp/chiusura`, pagina WhatsApp).
- Pagina Clienti › Impostazioni › WhatsApp: indirizzo da mettere in YCloud (con Copia), eventi da spuntare, segreto presente/mancante, ultimo evento; il «Collega WhatsApp» di Meta compare solo se YCloud non è configurato.

**Note**
- Si parte da zero: lo storico che YCloud ha mandato al collegamento (prima che TRGB ascoltasse) non si recupera, è sul telefono (decisione di Marco).
- Dopo il push: endpoint in YCloud › Developers › Webhooks e segreto nel `.env` (guida `guida_whatsapp_meta.md` § Y).
- Connettore 1.20: `whatsapp_conversazioni` con lo stato `chiusa_dal_cliente`.

## 2026-11-23 — Vini 4.20: formato e BIO dai loro campi (mig 243) `[core]`
Dopo il grado, anche formato e biologico erano scritti a mano nella descrizione («MAGNUM», «(0,375ml)», «BIOLOGICO»), mentre i campi Formato e Biologico c'erano ma la carta non li leggeva ed erano spesso sbagliati: 133 vini bio col flag spento, Magnum segnati Bottiglia, Doppio Magnum segnati Magnum.

**Cambiato**
- Carta, calici, pagina cliente e carta bevande: dopo descrizione e grado scrivono «BIO» (flag) e il formato se non è una bottiglia, col nome della tabella Formati: «… 15,5% · BIO · Magnum 1,5 L».
- Nome iPratico, etichette (anche il collo) e inventari PDF: con BIO.
- Wizard «+ Nuovo vino»: per un'annata nuova di un vino già in cantina, formato e BIO sono proposti uguali all'ultima annata.

**Aggiunto**
- `vini_descrizione.formatta_formato`, `descrizione_carta`; `vini_repository.load_formati`; JS `descrizioneCarta`.
- Mig 243: toglie formato, BIO e il grado rimasto senza % dalle descrizioni di annate e madri, solo dove il campo dice la stessa cosa; backup `.pre-mig243`.

**Note**
- Il 23/11 i campi sono stati controllati e corretti prima della migrazione: formato in 46 vini (dubbi decisi da Marco), BIO acceso su 133 (movimenti MODIFICA di «Q»).
- Il Doppio Magnum esce come «Jéroboam 3 L»: è il nome nella tabella Formati, modificabile da Impostazioni vini.

## 2026-11-23 — Vini 4.19: il grado alcolico solo nel campo dell'annata (mig 242) `[core]`
Il grado di un vino cambia da annata ad annata, ma la carta lo prendeva dal testo della descrizione, dove era scritto a mano (import Excel) o messo dalla descrizione automatica col grado tipico del madre: correggere il campo non cambiava niente (Patrizio 2021: campo 16, carta 15). Ora il grado vive solo nel campo «Grado alcolico» dell'annata e chi stampa lo aggiunge in fondo.

**Cambiato**
- Carta vini (anteprima, PDF, Word), pagina cliente/QR, calici, carta bevande e carta-cantina: descrizione + grado dell'annata («14,5%», «14%», «0%» per gli analcolici; senza grado nel campo non compare).
- Nome dei vini nell'export iPratico, etichette con QR e inventari PDF: col grado in fondo. L'etichetta collo resta senza grado né vitigni.
- Descrizione automatica dei madri (backend `componi_descrizione`, frontend `componiDescrizione`): denominazione + nome etichetta + (vitigni), senza grado. Il grado tipico del madre resta come proposta per le annate nuove.

**Aggiunto**
- `vini_descrizione.formatta_grado`, `descrizione_con_grado`, `togli_grado` e i gemelli JS `formattaGrado`, `descrizioneConGrado`.
- Mig 242: toglie il grado scritto a mano dalle descrizioni di annate e madri (una sola % fuori dalle parentesi, tra 0 e 25; i casi dubbi restano), riempie i campi vuoti, backup `.pre-mig242`.

**Note**
- Il 23/11, prima del codice, i 464 campi «Grado alcolico» vuoti sono stati riempiti col grado del testo (movimenti MODIFICA di «Q»); nei 6 vini col campo diverso dal testo vale il campo (decisione di Marco).
- Codice e mig 242 vanno nello stesso push.

## 2026-11-23 — Scorte & Frigoriferi 1.24: tag NFC sulle porte, un ripiano al tocco `[core]`
Sulla porta di frigo e congelatori va un tag NFC per ripiano, sotto un'etichetta della Brother. Toccandolo col telefono si apre solo quel ripiano («Congelatore 1 · Ripiano 4»), con tutto quello che si fa già dal frigo: pallino, correzione, ＋ Aggiungi, scheda dell'articolo; «Vedi tutto il frigo» torna al frigo intero. Se il ripiano non esiste più, la pagina lo dice e mostra il frigo intero. Nel frigo, il nuovo «🏷️ Tag» (admin, chef, sous chef) dà per ogni ripiano «Copia link», da incollare in NFC Tools sull'iPhone per scrivere il tag, e l'etichetta 90×29: QR dello stesso link, nome del ripiano e un cerchio tratteggiato da 25 mm che segna dove sta il tag (pdfEtichetta 1.7, opzione `bersaglio`); in alto un PDF unico con le etichette di tutti i ripiani. Su iPhone il tag apre Safari: la prima volta si rifà l'accesso. Solo frontend (CucinaMobile 1.14), nessuna migrazione. `modulo_scorte_cucina.md` § Tag NFC sulle porte.

## 2026-11-21 — Clienti 3.44: «🗑 Cestina» nella Posta `[core]`
Nella pagina Posta, aprendo una mail di info@, prenotazioni@ o delle altre caselle c'è «🗑 Cestina» (con conferma). La mail va nel Cestino della casella sul server: siccome le caselle sono IMAP, la trovi nel Cestino anche in Mail sul Mac e sull'iPhone, e da lì si recupera. In TRGB esce da «Da rispondere» e risulta «cancellata da te» appena gira la casella (parte da solo subito dopo). Si cestina solo da posta in arrivo o spam; la PEC no (valore legale, dalla webmail); trgb@ resta con «Segna gestita». È la prima cosa che TRGB sposta nelle caselle su richiesta: lo fa solo dalla pagina, Q dal connettore non cestina. (`email_scrittura_service` 1.2, `email_router` 1.5, `ClientiPosta` 1.6, nessuna migrazione.)

## 2026-11-20 — Dipendenti 2.47: coperti previsti accanto al giorno nel foglio turni `[core]`
Nel Foglio settimana dei turni, sotto ogni data ci sono i coperti attesi: «☀️ ~12 · 🌙 ~19», con sotto quanti sono già prenotati; passando sopra si vede la forbice (es. tra 27 e 43), il «di solito» o il festivo. I giorni passati mostrano i coperti fatti, sotto il reparto c'è il totale della settimana. La stima unisce le prenotazioni già fatte (tolta la quota che di solito disdice, ~20%) con gli arrivi dell'ultimo momento e il solito dello stesso giorno nelle ultime 8 settimane; per Natale, Capodanno, Pasqua ecc. guarda gli stessi giorni degli anni scorsi; i turni chiusi nel calendario non si contano. Si regge sul fatto che in TheFork entrano anche i walk-in: da marzo coperti di cassa e prenotazioni coincidono. Prova all'indietro: errore medio ±6 coperti il giorno stesso, ±7 una settimana prima (con le sole prenotazioni ±16). Solo per chi scrive i turni, non va nell'immagine WhatsApp. Nuovo servizio `app/services/previsione_coperti.py` (sola lettura su clienti.sqlite3), rotta `GET /turni/previsione-coperti`, test `tests/test_previsione_coperti.py` (5). Nessuna migrazione.

## 2026-11-20 — Clienti 3.43: le risposte da TRGB entrano nella conversazione e la bozza sparisce `[core]`
Caso di Stephen Ritchie (info@, Exchange): la risposta mandata dalla pagina Posta era partita ma (1) gli header In-Reply-To/References erano codificati «=?utf-8?q?…?=» e in minuscolo, perché i Message-ID di Exchange superano i 78 caratteri, quindi il programma del cliente non la metteva nella conversazione; (2) la bozza restava nelle Bozze di info@. Ora: gli ID partono in chiaro tra < >, con le maiuscole originali (rilette dal server), e si va a capo solo tra un ID e l'altro (email_service 1.4); TRGB legge le capacità del server dopo il login (Aruba annuncia lì UIDPLUS: prima l'UID EXPUNGE non partiva mai) e, se manca, sposta la bozza nel Cestino; la mail a cui si risponde prende il flag «risposta» anche sul server (Apple Mail, iPhone); in Posta una mail risulta risposta anche solo perché la sua bozza TRGB è stata inviata. A ogni giro delle caselle (10') si tolgono dalle Bozze le bozze di TRGB già inviate o annullate negli ultimi 7 giorni: la bozza del 20/11 sparisce da sola dopo il push (email_scrittura_service 1.1, email_caselle_service 1.6). Test: `tests/test_email_intestazioni.py` (5) + `test_email_scrittura.py` (20). Nessuna migrazione.

## 2026-11-20 — Vini 4.18: «2025 in cantina» archivia l'annata vecchia `[core]`
Nel widget riordino della dashboard e in Ordini fornitori, il chip verde «➡️ <annata> in cantina · N bt» ora segna la riga dell'annata vecchia come 🗓️ «Annata esaurita»: esce dalla lista e non viene più riproposta (se era in bozza ne esce). Prima il chip apriva solo la bottiglia nuova e la vecchia restava lì. Si ripristina da Ordini › «Messi da parte». Nessuna modifica backend.

## 2026-11-20 — Home: dal «Il turno» si va al cliente e alla prenotazione (home 4.4, prenotazioni 2.38) `[core]`
Nella card «Il turno» della Home (anche Dashboard Sala) il nome del cliente apre la sua scheda, l'orario apre la prenotazione nel Planning (riga già aperta e in vista, via `?apri=<id>`) e l'etichetta «📅 Prenotazioni» porta al Planning del giorno. I link compaiono solo a chi può vedere la pagina di arrivo (Clienti › Lista per la scheda, modulo Prenotazioni per il Planning); gli altri vedono la lista come prima. `/dashboard/home` manda ora `id`, `cliente_id` di ogni prenotazione e la `data` della lista (dashboard_router 1.3). Nessuna migrazione.

## 2026-11-19 — Chiusure: un calendario solo per Turni, Prenotazioni e TheFork (dipendenti 2.46, prenotazioni 2.37, mattone M.L) `[core]`
Marco aveva chiuso in Vendite › Chiusure la cena della vigilia e di Natale, ma il foglio turni e il Planning non se ne accorgevano: i Turni leggevano solo giorno fisso e giorni interi, il Planning solo il suo «giorno di chiusura»; TheFork l'aveva chiuso a mano. Ora le chiusure stanno in un posto solo (`calendario_chiusure`, mattone M.L). Turni: servizio chiuso grigio in foglio, telefono, mese e PDF, niente turni nuovi, copia e template lo saltano. Prenotazioni: banner «Turno chiuso» nel Planning, Settimana e mini-calendario lo segnano, prenotazioni a mano bloccate sul turno chiuso (scelta di Marco: blocca, non avvisa). TheFork: si chiude solo in TRGB e TRGB chiude l'online su tutto il turno (fasce comprese); riaperto il turno, torna aperto. Il motore online non riapre più un turno chiuso. Aperture straordinarie (corrispettivi 4.15): nel calendario un clic su un mercoledì lo apre (verde), e Turni e Prenotazioni lo trattano come un giorno normale, anche contro il «giorno di chiusura» delle Prenotazioni; su TheFork il giorno va aperto a mano. Test: `tests/test_chiusure.py` (13).

## 2026-11-20 — Sistema 6.7: TRGB scrive le mail (mig 241) `[core]`
Q può preparare le risposte: finiscono nelle Bozze della casella giusta, già nella conversazione, e le apri in Mail per controllarle e mandarle. Se gli dici «manda», le manda TRGB dalla stessa casella e la copia finisce nell'Inviata. La PEC solo come bozza. Per la casella del gestionale la bozza è nella pagina Posta, col «Rispondi» già pronto. In Posta le bozze si vedono e si possono mandare o annullare.

## 2026-11-20 — Clienti 3.41: Posta, le mail messe da parte e la mail aperta sempre in vista `[core]`
Le mail che cancelli o archivi da Mail (o che leggi nel cestino) non stanno più tra quelle da rispondere: si vedono sotto «Tutte» con «🗑 cancellata da te». Quelle finite nel cestino o nello spam da sole, mai lette, restano da guardare. Aprendo una mail in fondo all'elenco il testo resta in vista, senza tornare su.

## 2026-11-20 — Posta: niente falsi «in ritardo», lo spam di Aruba con le newsletter `[core]`
Le mail vecchie lette solo al secondo giro non risultano più «arrivate in ritardo»: lo è solo una mail che il server ha ricevuto davvero tardi. Le mail che l'antispam di Aruba marca «*****SPAM*****» stanno con newsletter e notifiche, non tra quelle da rispondere.

## 2026-11-20 — Sistema 6.6: le mail di TRGB hanno la data, e le copie non sono «da rispondere» (mig 240) `[core]`
Le mail che TRGB manda (preventivi, proposte menù, intermittenti) non avevano l'intestazione con la data: chi le riceveva vedeva l'ora di arrivo e gli antispam la contano come difetto. Ora c'è. Nella Posta, le mail senza data prendono quella in cui il server le ha ricevute (anche quelle già lette), e le copie mandate da una nostra casella non compaiono più tra quelle da rispondere.

## 2026-11-19 — Clienti 3.40: la Posta con tutte le caselle `[core]`
Clienti › Posta mostra insieme le mail di tutte le caselle del locale, con un selettore per casella (Tutte, trgb@ coi preventivi, info@, marco@, prenotazioni@, la PEC). Delle altre caselle si vede se sono lette e se hanno avuto risposta (dal server), anche quelle finite in spam o nel cestino; le newsletter stanno in fondo, chiuse. trgb@ resta com'era, con «Da gestire», preventivi e «Rispondi». In Impostazioni › Email le caselle sono in un riquadro solo.

## 2026-11-19 — Le altre caselle del locale lette da TRGB (sistema 6.5, mig 239, connettore 1.17) `[core]`
Il giro della posta leggeva info@, marco@, prenotazioni@ e la PEC da Apple Mail sul Mac: col Mac addormentato non vedeva niente. Ora TRGB legge quelle caselle sul server, in sola lettura, come già faceva per la casella del gestionale: posta in arrivo, spam e cestino (le mail vere finite lì si vedono), le intestazioni dell'Inviata per sapere a cosa si è già risposto, letta/risposta dai flag del server. La PEC si apre dentro la busta (mittente vero), le ricevute sono segnate; newsletter e notifiche stanno a parte. Le caselle si aggiungono da Impostazioni › Email › «📬 Altre caselle del locale» (password cifrata, «Prova» mostra le cartelle trovate); Q le legge con `posta_elenco` e `posta_leggi`. Niente si cancella, sposta o manda.

## 2026-11-16 — Clienti 3.39: la rubrica dei clienti sul telefono (sistema 6.4, mig 238) `[core]`
Prima Marco esportava ogni tanto i contatti di TheFork su un account Gmail per riconoscere i clienti quando chiamano e averli su WhatsApp Business. Ora il telefono si abbona alla rubrica di TRGB: un account CardDAV in sola lettura (`/rubrica/`) che il telefono rilegge da solo. Entrano i clienti attivi con un telefono valido e almeno una stella TRGB (oggi circa 4.660; soglia e prefisso in Impostazioni). Sul telefono il nome è «TG Daniele Trentini ★★★★»: prefisso per distinguerli dai contatti personali, nome, somma delle stelle nere, argento e oro (i colori non si vedono, il numero sì); ordine per cognome. Nella nota: stelle, segmento, visite, ultima visita, allergie, preferenze. Niente compleanni. Un accesso per telefono, password mostrata una volta, revocabile da Clienti › Impostazioni › «📱 Rubrica telefono»; il telefono non può scrivere (PUT/DELETE → 403). Provato su copia del DB: 4.671 contatti, multiget, 401 senza credenziali e dopo la revoca. Google Contacts scartato per il tetto di 25.000 contatti.

## 2026-11-16 — Clienti 3.38: il primo ricalcolo di stelle e segmenti non partiva `[core]`
Dopo il push del 3.36 Marco vedeva 3 «Di casa» e 3 «Affezionati» invece di 34 e 215: in `clienti_profilo` c'erano solo 412 clienti su 26.000. Il thread aspetta 90 secondi dopo l'avvio e calcolava tutto solo se la tabella era vuota o vecchia di un giorno; nel frattempo la lista e le schede aperte avevano già calcolato al volo qualche cliente, e il thread ha creduto che il giro di oggi fosse fatto. Ora la fine del ricalcolo completo si segna a parte (`clienti_impostazioni.profilo_ultimo_ricalcolo`) e il thread guarda quella. Subito, senza aspettare il push: Clienti › Impostazioni › «Segmenti e stelle» › «Ricalcola adesso». File: `clienti_profilo_service.py`, `versions.jsx`.

## 2026-11-16 — Clienti 3.37: stella oro automatica per i VIP di TheFork (sistema 6.3, mig 237) `[core]`
Marco: «i VIP di TheFork hanno la stella oro in automatico». Oggi sono 37. La stella oro resta sua: può toglierla a un VIP dalla scheda e resta tolta anche se TheFork lo tiene VIP (`clienti.stella_oro_tolta`); può metterla a chiunque altro. La scheda dice da dove viene la stella (VIP su TheFork, messa a mano, tolta a mano). File: mig 237, `clienti_db.py`, `clienti_profilo_service.py`, `clienti_router.py`, `ProfiloCliente.jsx`, `ClientiImpostazioni.jsx`, `versions.jsx`, `VERSION`.

## 2026-11-16 — Clienti 3.36: stelle e segmenti nostri (sistema 6.2, mig 236) `[core]`
Il rank di TheFork resta in scheda come informazione ma non conta più: ogni cliente ha **stelle TRGB**, fino a 6. Fino a 3 **nere** per quanto viene (punti: 10 per visita degli ultimi 24 mesi fino a 60, 3 per visita più vecchia fino a 15, 15 per evento confermato da preventivo, −15 per no-show; ★ da 10, ★★ da 20, ★★★ da 40); fino a 2 **argento** per quanto spende (scontrino medio a coperto dai conti di cassa abbinati: da 75 € e da 90 €); 1 **oro** che mette solo Marco dalla scheda. I **segmenti** sono ritarati sui dati veri (gli «abituali» erano 12): Di casa, Affezionato, Nuovo, Una volta, In calo, Dormiente, Perso, Mai venuto, ognuno col suo colore e senza emoji; «Attenzione» in rosso per chi ha più no-show. Si vedono in lista (filtri e ordine per stelle, chip «★ Oro»), in testata e nel nuovo riquadro «Stelle e segmento» della scheda (col perché, voce per voce) e nel Planning accanto al nome. Tutte le soglie in Clienti › Impostazioni › «Segmenti e stelle», con conteggi e «Ricalcola adesso». Il calcolo è uno solo (`clienti_profilo_service`, tabella `clienti_profilo`, ricalcolo ogni notte): prima le regole dei segmenti erano copiate in quattro punti del router. Prenotazioni 2.36 (Planning).

## 2026-11-16 — Controllo menu 1.23: il piatto già pronto conta da solo `[core]`
Un piatto che è già un articolo in Scorte (purè, patate arrosto, spadellata, lasagnetta, coniglio) nel Controllo menu ora conta solo come pezzo pronto: non compaiono più gli ingredienti della ricetta che lo produce (per il purè: patate, burro, panna, sale).

## 2026-11-16 — Dipendenti 2.45: tutti gli stipendi scadono il 15, anche quelli dei nuovi assunti `[core]`
Caricate le buste paga di ottobre, gli stipendi di Paolo Nicoli e Giulia Spuri scadevano il 27/11 invece del 15/11 ed erano rimasti fuori dalla distinta del 13/11. È lo stesso errore corretto a maggio con la mig 118, ma allora erano stati sistemati solo i dati: nello schema la colonna `dipendenti.giorno_paga` ha ancora DEFAULT 27 e la creazione da Anagrafica non passava il campo, quindi chi è stato assunto dopo (Nicoli, Spuri, Verderio) è nato col 27 e il default 15 di Impostazioni non scattava. Ora ogni nuovo dipendente (da Anagrafica, dall'import del LUL, dai segnaposto ELAB) prende il giorno di Impostazioni › Stipendi. La mig 235 porta al 15 i tre dipendenti e sposta al 15/11 gli stipendi di ottobre di Nicoli e Spuri, senza segnarli «spostati» perché è una correzione. Decisione di Marco del 16/11: «di base tutte le buste paga le mettiamo al 15» (dipendenti 2.45, sistema 6.1).

## 2026-11-15 — Ricette 3.38: food cost, una riga che non si converte resta senza costo `[core]`
Il 14/11 la crema di mela Kissabel è passata da resa «1 L» a «6,9 kg» e il risotto che ne usava 40 ml è salito a 241 € a porzione (food cost 1342%): TRGB, quando l'unità della riga non si convertiva in quella dell'ingrediente o della resa della base, contava le unità come uguali (40 ml = 40 kg). Ora quella riga resta senza costo e lo dice: in scheda, sotto il «—», «unità non convertibile: ml → kg» (diverso da «ingrediente senza prezzo»); sotto Costo totale e TOTALE «parziale: N righe senza costo»; «base incompleta» sulle righe che usano una base a sua volta parziale. Niente densità inventate: ml ↔ g solo con la conversione dell'ingrediente, per le basi si riscrive la riga (decisioni di Marco, 15/11). Il costo di riga ora è un conto solo (`app/services/costo_ricette.py`) usato da totale, scheda, ricette per ingrediente, storico del food cost e costi del menu pranzo: la scheda ignorava le conversioni tipo «1 n = 20 g» (Tuorlo nella maionese: 18,63 € in riga invece di 0,93 €), storico e pranzo non convertivano proprio (Fondo al Valcalepio a 5.288 € nello storico invece di 5,53 €). Sul DB del 14/11 cambiano 6 ricette (12 righe da sistemare: olio, vino, panna in g su ingredienti a ml; aglio, erbe, sedano in pz su ingredienti a g/kg); 47 ricette attive su 241 risultano parziali, quasi tutte per ingredienti senza prezzo (Acqua, brodi, miele…). Connettore: `senza_costo_perche`, `base_parziale`, `costo_parziale`. Chiuso il debito del 2026-09-07: il prezzo corrente ha una copia sola (`prezzi_ingredienti`). Nessuna migrazione (ricette 3.38, pranzo 1.12, connettore 1.16).

## 2026-11-16 — Clienti 3.35: il badge «Impostazioni» si aggiorna da solo `[core]`
Dopo il riordino (in produzione la coda è passata da 3043 a 127, come previsto) il badge accanto a «Impostazioni» restava a 3043: la barra delle linguette leggeva il numero solo quando la pagina si apriva, e dentro Impostazioni non sentiva la coda che cambiava. Ora chi cambia la coda (revisione in Impostazioni, riquadro «TheFork dice» nella scheda) avvisa la barra, che si aggiorna anche a ogni cambio di pagina. File: `ClientiNav.jsx`, `DiffTheFork.jsx`, `ClientiImport.jsx`, `versions.jsx`.

## 2026-11-14 — Clienti 3.34: la coda «differenze TheFork» con regole `[core]`
Il badge 3043 sulla linguetta Impostazioni erano le differenze tra CRM e TheFork sui clienti protetti, quasi tutte arretrate: ~1970 di sole maiuscole («Sciacca» / «SCIACCA») rimaste dall'import di luglio, il resto dall'import completo del 3 ottobre. Ora ogni differenza passa da regole (Marco 13/11: «le cose descrittive sul nostro programma devono avere la priorità»): maiuscole, accenti e spazi non contano; nome, cognome e titolo restano i nostri; la lingua di TheFork vale solo se da noi c'è quella di partenza; il prefisso invertito «+93…» al posto di «+39…» e l'alias email di Apple si sistemano da soli; tutto il resto diverso davvero va in coda. Un «Ignora» viene ricordato (prima la stessa differenza tornava alla prenotazione successiva). In Impostazioni › Import, «Riordina la coda con le regole» mostra l'anteprima e poi chiude e applica (sulla copia del DB: 2772 chiuse, 144 applicate, 127 restano). Le differenze di un cliente compaiono anche nella sua scheda, riquadro «TheFork dice» (admin). Corretto anche un errore latente: ignorare due volte lo stesso campo dello stesso cliente andava in errore (UNIQUE cliente/campo/stato). Nessuna migrazione. File: `clienti_thefork_service.py`, `clienti_router.py`, `DiffTheFork.jsx` (nuovo), `ClientiImport.jsx`, `ClientiScheda.jsx`, `versions.jsx`.

## 2026-11-13 — Controllo menu 1.22: il libro mastro `[core]`
Dalla riga di ogni elemento ora si corregge tutto senza cambiare pagina: grammatura a porzione, giacenze per ripiano, porzioni per pezzo, nome e unità dell'articolo, minimi frigo/gelo/dispensa, riordino e dotazione di linea; gli elementi senza articolo si creano con «+ Crea in Scorte». Il nome dell'elemento porta alla ricetta o ai prezzi dell'ingrediente, «Articolo» alla scheda in Frigoriferi e scorte. Ogni campo si salva uscendo e il conto si rifà.

## 2026-11-13 — Controllo menu 1.21: solo admin, giacenze correggibili, ultimo controllo `[core]`
La pagina ora è solo dell'admin e da lì si corregge tutto: sotto ogni elemento ci sono i ripiani dove sta, col numero da riscrivere (o un ripiano nuovo da aggiungere); «Salva conteggio» scrive il movimento di rettifica in Frigoriferi e scorte, scala i lotti, riallinea il pallino e rivaluta task e spesa della linea. Su ogni elemento e su ogni ripiano si legge data, ora e utente dell'ultimo controllo.

## 2026-11-13 — Controllo menu: porzioni salvate sull'articolo e «dal gelo diretto» (sistema 6.0, mig 234) `[core]`
Le porzioni per pezzo scritte su un piatto ora si salvano sull'articolo, come contenuto del pezzo (25 porzioni da 20 ml → 1 pz = 500 ml): tutti gli altri piatti che usano lo stesso articolo si aggiornano da soli con la propria grammatura. Sotto il campo si legge da dove viene il numero (sull'articolo, solo per questo piatto, dalla grammatura in ricetta). Nuova spunta «dal gelo diretto» per ciò che va dal congelatore alla pentola, come i casoncelli: il gelo conta già nel numero «subito».

## 2026-11-13 — Cucina: «✅ Controllo menu», quante porzioni si possono fare (sistema 5.99, mig 233) `[core]`
Nuova pagina in Gestione Cucina (admin, chef, sous chef): per ogni piatto con ricetta della carta in corso dice quante porzioni si fanno con quello che c'è in Frigoriferi e scorte. Due numeri: **subito** (frigo, cella, dispensa) e **con il gelo** (aggiungendo il congelatore); sotto, l'elemento che ferma il piatto, quanti dati mancano e il semaforo di linea di oggi. Aprendo il piatto si vedono gli elementi della ricetta con la giacenza e si scrive **quante porzioni dà un pezzo** (vale per quel piatto); dove non è scritto e le unità si parlano (kg e grammi, litri e ml, pezzi e pezzi) il conto viene dalla grammatura. Gli elementi senza dato non fermano il numero ma il piatto li segnala; «non limita» (sale, olio) vale per tutti i piatti. Ogni piatto è contato da solo. Sola lettura sulle scorte: la pagina non muove niente.

## 2026-11-13 — Prenotazioni 2.35: da TheFork arrivano le cose importanti, il resto lo tiene TRGB `[core]`
La sincronizzazione con TheFork non cancella più quello che si scrive in TRGB. Da TheFork passano sempre giorno, ora, coperti, canale, conto, garanzia, menù e i cambi di stato veri (cancellata, no-show, rifiutata, arrivato, seduto, andato); nota dello staff, occasione, tavolo, allergie e seggioloni restano quelli di TRGB, e lo stato «In opzione» o «Lista d'attesa» (o seduto/andato segnato in sala) non torna «prenotata» quando TheFork non ha niente di nuovo da dire. Così «In opzione» si usa anche sulle prenotazioni arrivate da TheFork, come quelle del cenone del 31/12 in attesa di risposta sul menu.

## 2026-11-13 — Prenotazioni 2.34: «⏳ In opzione» e «🕰️ Lista d'attesa» (sistema 5.98, mig 232) `[core]`
Per le pre-prenotazioni (richieste di tavolo e preventivi in attesa) due stati nuovi, solo TRGB. **In opzione**: tocca al cliente, il tavolo resta tenuto fino a una data («tenuto fino al», proposta in Impostazioni, prorogabile dalla riga del Planning); i suoi coperti si vedono a parte («48 coperti + 12 in opzione») in Planning, Home, Lavagna e vista settimana; alla scadenza il tavolo NON si libera da solo: arriva l'avviso nel campanello e decide Marco. **Lista d'attesa**: non occupa tavoli; quando nello stesso turno si libera un posto arriva l'avviso con chi è in attesa. Il preventivo guida la prenotazione collegata: inviato → In opzione (con la sua scadenza), confermato → Confermata, rifiutato o scaduto → Cancellata. Gli stati e i passaggi permessi stanno ora in tabella (prima erano copiati a mano in una decina di file): nel Planning compaiono solo i pulsanti dei passaggi permessi (sparito il «Seduto» su «Da confermare», che dava errore), il form sceglie lo stato di partenza, la mappa mostra il tavolo in opzione tratteggiato.

## 2026-11-13 — Menu template dei preventivi su iPratico (sistema 5.97, mig 231) `[core]`
Marco: i prezzi battuti in cassa devono essere quelli dei preventivi. Ora ogni menu template con «Va su iPratico» acceso (default) entra nello stesso «Genera Export» di vini e bevande, nella categoria «Degustazioni» (modificabile in Clienti › Impostazioni › Menu Template), con codice nello SKU: `M0012`, e col doppio prezzo un secondo articolo separato `M0012V` «… con vino» (niente varianti, per non confondersi in cassa). TRGB comanda: nome e prezzo si aggiornano a ogni export; template spento o cancellato → nascosto in iPratico. Gli articoli nuovi vanno senza Id.
Fix dopo il primo export (clienti 3.33): i menu uscivano con Family «beverage» perché prendevano i default dei vini; ora Family e reparti si copiano da un articolo che c'è già nella categoria.

## 2026-11-13 — Clienti 3.29: la pagina «📥 Posta» `[core]`
La posta letta dalla casella del gestionale ora si vede tutta in Clienti › Posta (solo admin), anche le mail che non c'entrano con un preventivo: prima si vedevano solo quelle collegate, dentro la scheda del preventivo, e il resto lo leggeva solo Q. Filtri per da gestire / gestite, con preventivo / non collegate, periodo e ricerca; la mail si apre a destra col testo, gli allegati elencati e il preventivo collegato; «Segna gestita» e «Leggi adesso». Sistemate anche le lettere accentate storte (es. nelle ricevute PEC di Aruba). Nessuna migrazione.

## 2026-11-13 — Posta in arrivo: TRGB legge la casella del gestionale (sistema 5.96, mig 230) `[core]`
Le risposte dei clienti ai preventivi arrivavano in trgb@tregobbi.it e nessuno le leggeva. Ora TRGB legge la casella ogni 5 minuti via IMAP, in sola lettura (non cancella, non sposta, non segna come lette) e con le stesse credenziali dell'invio: nessuna password nuova e nessuna password in giro. Ogni mail si collega al preventivo giusto (risposta a un invio, numero PRE nell'oggetto, o indirizzo del cliente), scrive un passo nello storico, suona il campanello ai ruoli dei preventivi e segnala gli indirizzi nuovi in copia senza toccare il cliente. Nella scheda del preventivo ci sono «Invii di questo preventivo» e «Risposte ricevute» (con «Segna gestita»), nella lista il contatore delle risposte da gestire. Q le legge dal connettore (`posta_trgb_elenco`, `posta_trgb_leggi`, `posta_trgb_segna_gestita` solo col sì di Marco) e trova i preventivi da sollecitare (`preventivi_senza_risposta`). Nessuno strumento manda mail.

## 2026-11-13 — Connettore 1.12: Q modifica le prenotazioni `[core]`
La prenotazione 34363 (Irina du Bois, 15/11) andava corretta in ora (19:30 → 19:00), coperti (30 → 35), nota staff, richiesta del cliente, occasione e allergie: dal connettore non si poteva, il connettore sapeva solo leggere e creare, e Q doveva passare dal browser. Ora c'è `prenotazione_aggiorna`, che chiama lo stesso `PUT /prenotazioni/{id}` del «✏️ Modifica» del Planning — nessuna logica parallela: cambia solo i campi passati (data, ora, coperti, tavolo anche unito «1+2+0», canale, nota staff che sostituisce o `aggiungi_nota` che aggiunge una riga datata, richiesta del cliente, occasione, allergie, seggioloni, stato), ricalcola il turno se cambia l'ora, torna la prenotazione nel formato di `prenotazioni_giorno` con l'elenco «prima → dopo», l'avviso del motore per tavoli quando i coperti non entrano (avvisa, non blocca, come la pagina) e l'avviso per le prenotazioni TheFork (giorno, ora e persone vanno cambiati anche in TheFork Manager). Non manda niente al cliente, come la creazione; ruoli admin, sala, sommelier, capo sala come il router. Nessuna migrazione.

## 2026-11-12 — Connettore 1.11: Q legge tutto il gestionale e conferma i preventivi `[core]`
Q non riusciva a confermare il menù «Quadri» di Ferraro: dei preventivi vedeva solo gli invii, non i menù, e la conferma non aveva strumento. Ora: `preventivi_elenco`, `preventivo_leggi` (tutti i menù per nome coi piatti), `preventivo_conferma` (lo stesso «Conferma evento» della pagina: prenotazione col menù, campanello a sala e cucina, messaggio pronto per i gruppi WhatsApp; solo dopo il sì di Marco), `preventivo_testo_cliente` (testo + link wa.me). E il lettore generale `trgb_mappa` / `trgb_leggi`: tutte le 476 letture del gestionale, con i permessi di chi è collegato, IBAN coperti. Nessuna migrazione.

## 2026-11-08 — Clienti 3.27: il preventivo si collega alla prenotazione `[core]`
Un preventivo creato da Preventivi › Nuovo restava scollegato dalla prenotazione fino alla conferma (caso PRE-2026-013, Schintu 15/11): niente ⏳ nel Planning, niente «Libera tavolo» alla scadenza. Ora al salvataggio si aggancia da solo alla prenotazione del cliente in quel giorno (se nessun altro preventivo la tiene) e nella scheda c'è «🔗 Collega prenotazione» / Cambia / Scollega. Endpoint `GET /preventivi/{id}/prenotazioni-candidate`, `PUT /preventivi/{id}/prenotazione`. Nessuna migrazione.

## 2026-11-08 — Scorte cucina 1.18: «🔗 Collega i prodotti» `[core]`
In Scorte, admin e chef hanno «🔗 Collega» con il numero dei prodotti che non sanno ancora cosa sono. Si apre l'abbinamento guidato: i sicuri si confermano in blocco (si può togliere la spunta), i dubbi uno a uno (proposta, alternativa, o «Altro…»), quelli senza proposta si cercano a mano. Nel «Collega» della scheda gli ingredienti vengono prima delle ricette e la ricerca va per parole. Nessuna migrazione (due soglie nuove in config).

## 2026-11-08 — Scorte cucina 1.17: «È: …», Collega, Elimina, Non serve `[core]`
Nella scheda del prodotto si vede cos'è: la ricetta che lo produce o l'ingrediente che si compra, con il link; «Collega» cerca fra ricette e ingredienti (o «Non-food»). Admin e chef hanno «🗑 Elimina prodotto» (lo disattiva, la storia resta). Nella Spesa da iPhone ogni riga ha «🗑 Non serve». Nessuna migrazione.

## 2026-11-08 — Scorte cucina 1.16 + Lista spesa 1.1: 🖨️ Stampa `[core]`
Bottone 🖨️ Stampa nel frigo (ripiano per ripiano, con quello che dice TRGB e una colonna vuota per contare a penna; con «Solo mancanti» stampa solo rossi e gialli) e nella Lista spesa, da iPhone e da computer (solo da comprare, per fornitore, urgenti in cima). Foglio A4 dalla stampa del browser. Nessuna migrazione.

## 2026-11-08 — Scorte cucina 1.15: tutto a movimenti (mig 229, sistema 5.95) `[core]`
Un solo modo di seguire le scorte: tutti gli articoli a movimenti. Il tap sul pallino resta e scrive il numero (rosso = 0, giallo = al minimo, verde = conferma; se non basta chiede «Quanti ce ne sono?»), con l'annulla. Nuovo flag «Da riordinare» nella scheda: su «no» un articolo finito non va in Lista spesa. Sparisce la scelta semaforo/conta/movimenti.

## 2026-11-08 — Scorte cucina 1.14: ↔️ Sposta per tutti i regimi `[core]`
Nella scheda articolo il bottone Sposta c'è anche per gli articoli a semaforo e a conta: cambia posto tutto insieme (quantità, pallino, date, ripiano di casa) e lascia una riga «Spostato · da X a Y» nei movimenti. A movimenti resta lo spostamento di una quantità. Endpoint `POST /cucina/scorte/sposta/`. Nessuna migrazione.

## 2026-11-08 — Pranzo 1.11: tolto «Pubblica il menu sul sito» (FTP) `[core]`

Nessuna migrazione. Il bottone caricava il PDF del pranzo via FTP in `/privata/` (mattone M.J, 2026-08-03), ma l'FTP non è mai stato configurato e dal 2026-10-24 il sito legge il menu da `GET /pranzo/public/settimana/` (pranzo 1.9): il bottone restava grigio con l'avviso «FTP non configurato». Tolti `GET /pranzo/menu/{settimana}/pubblicazione/`, `POST /pranzo/menu/{settimana}/pubblica/`, il blocco in `PranzoMenu.jsx` e la chiave `menu_pranzo` da M.J. M.J resta per la carta vini (`ViniImpostazioni`).

## 2026-11-07 — Vini 4.12–4.14: etichette su DK-22211, etichetta collo bottiglia `[core]`

Nessuna migrazione. **4.12**: «🏷️ Etichetta» nel piede di `SchedaVino`, quindi anche nella scheda aperta dentro Cantina (prima c'era solo nella pagina a sé e nella scheda mobile). La pagina `/vini/etichette` stampa ora un **PDF della misura esatta** (`utils/pdfEtichetta.js`, come le gift card) invece di `window.print()`. Il rotolo montato è il **DK-22211** (pellicola 29 mm continua). **4.13**: etichetta QR 29×47, QR al minimo leggibile (14 mm, correzione L) e testi grandi. **4.14**: nuova **«Etichetta collo bottiglia»** 29×47 **senza QR** (denominazione, descrizione su 2 righe, produttore, annata, #id), predefinita. Margini 2,5 mm a sinistra e 4,5 mm a destra, perché la Brother sul continuo sposta la stampa verso la coda e taglia a destra (prova di Marco). Pagina rinominata «Etichette vini». `pdfEtichetta` v1.6: `ecc`, `destra`, etichetta senza QR, `margineDxMm`. Sul Mac di Marco: carte personalizzate «Vini 29x40»/«Vini 29x47» e preset di stampa «Vini QR 29x47» per la QL-820NWB (scala 100%); il preset «Etichetta 29x90» resta per le gift card.

## 2026-11-06 — Vini 4.11: fix vendita al calice in Vini › Vendite `[core]`

Nessuna migrazione. Dopo il passaggio a `useRegistraVenditaVino` (vini 4.10) il tasto «Registra» di Vini › Vendite passava l'evento del click come modalità: la modalità diventava un oggetto, la pagina andava in errore (`MODALITA[modalita].icon`), la vendita veniva registrata con nota `[[object Object]]` e, al calice, senza modale «Decidi prezzo calice» né apertura della mescita. Fix: `onClick={() => submitVendita()}` e il hook (v1.1) accetta solo BOTTIGLIA/CALICI. La Home sommelier («Vendi o apri») non era toccata.

## 2026-11-06 — Home 4.3: «I miei turni» in tutte le Home `[core]`

Nessuna migrazione. Il riquadro «🗓️ I miei turni» (oggi + 6 giorni, Buste paga, Tutto il mese) esisteva solo nella Home della cucina. Marco: «è un widget molto comodo che terrei». Ora è `components/widgets/MieiTurniCard.jsx` ed è anche nella Home admin/capo sala (colonna destra), nella dashboard sala (sotto i calici) e nella Home sommelier (al centro). Fuori dalla cucina sparisce se l'utente non è collegato a un dipendente, invece di mostrare l'avviso.

## 2026-11-05 — Dipendenti 2.43: un calendario per reparto `[core]`
Chi lavora in più reparti (Marco: cucina e sala) in «I miei turni › 📅 Calendario» trova un abbonamento per reparto: il feed `/turni/calendario/{token}.ics?reparto=CUCINA|SALA` tiene solo i turni di quel reparto (dal tipo, `turni_tipi.ruolo`), col nome «Turni Cucina · …» e il colore del reparto come suggerimento per Calendario Apple. Sul telefono diventano due calendari, ognuno col suo colore (il colore del singolo evento negli abbonamenti iPhone/Google non esiste). Ferie e permessi solo nel calendario del reparto principale. Chi ha un reparto solo non vede niente di nuovo. Nessuna migrazione. File: `turni_calendario_service.py`, `turni_router.py`, `CalendarioTelefono.jsx` (v1.1).

## 2026-11-05 — Home sommelier + «Vendi o apri» (vini 4.10, home 4.2) `[core]`

Nessuna migrazione. Il ruolo **sommelier** ha una Home sua (`HomeSommelier.jsx`, come la sala con DashboardSala): in testa i tasti, a sinistra **🍾 Vendi o apri** e i **🥂 calici aperti**, al centro **📦 da riordinare** e **🚚 ordini in arrivo**, a destra **🧾 fatture da abbinare**, **📑 listini**, **📉 esauriti in carta** e il to-do; «Mostra tutti i moduli» apre la Home completa. **Vendi o apri:** cerchi o scansioni il QR, scegli da dove, poi «Vendi bottiglia» o «Apri per calici»; sotto le ultime vendite. È la stessa registrazione di Vini › Vendite: la logica è stata spostata in `hooks/useRegistraVenditaVino.js` (e la griglia in `components/vini/MatriceCelleVendita.jsx`) e la usano tutti e due; in Vendite gli avvisi di validazione arrivano nel messaggio del form invece che in una finestrella. **Backend:** `GET /vini/multifornitore/fatture/conteggi/` (solo numeri, senza i suggerimenti lenti); tasti di default del sommelier nuovi in `home_actions_defaults.py` (si applicano con «Ripristina» in Impostazioni › Home per ruolo). `CaliciDisponibiliCard` v1.3: si ricarica dopo una vendita e ogni 3 minuti, senza lampeggiare.

## 2026-11-05 — Home 4.1: numeri di cassa solo ad admin e capo sala, pulizia `[core]`

Nessuna migrazione. Decisioni C ed E della revisione (`docs/revisione_home_2026-11-04.md`). **Incasso ieri e Coperti del mese** nella Home li vedono solo admin e capo sala (Marco 2026-11-05): `/dashboard/home` manda `mostra_numeri_cassa` e per gli altri ruoli (contabile, sommelier, viewer) i due campi tornano vuoti; le card dei moduli a pagina 2 restano com'erano. **Preventivi in attesa** (clienti 3.26): Proroga e Libera tavolo si confermano dentro la card, con i giorni da scrivere e un tasto di conferma, esiti ed errori in toast; niente più finestrelle del browser. **Home per ruolo** (`home_actions_router.py` v1.1): le scritture e `/all/` usano M.G `solo_admin()` al posto del controllo scritto a mano. **Archiviati** come `_legacy.jsx` (da cancellare in R7): SelezioniCard, MacellaioCard, SalumiCard, FormaggiCard, non più usati da nessuna pagina.

## 2026-11-04 — Home 4.0: card unica «Il turno» `[core]`

Nessuna migrazione. Proposta B della revisione (`docs/revisione_home_2026-11-04.md`). **Pagina 1 della Home:** in testa una striscia con le azioni rapide e, su iPad/desktop, Incasso ieri e Coperti del mese; sotto, a sinistra la card **«Il turno»**, a destra Preventivi in attesa e Le mie cose da fare. «Il turno» mette insieme Prenotazioni, La Lavagna e Selezioni del giorno, che prima ripetevano gli stessi dati in tre card: coperti del turno, tab Pranzo/Cena **aperto sul turno in corso** (prima sempre su Pranzo), nota del turno e campo per scriverla, frase del turno, lista prenotazioni a sinistra e tavoli notevoli, selezioni (chip cliccabili verso la selezione), chi è in turno e task a destra, eventi in fondo. Su telefono: azioni, turno, preventivi, to-do, numeri. **DashboardSala:** stessa card (Lavagna in sola lettura) con Calici e To-do. **Ricarica automatica** ogni 3 minuti e quando l'iPad torna in primo piano (Home, sala, cucina, preventivi). **Backend:** `/dashboard/home` non calcola più le selezioni (le porta `/dashboard/lavagna`, campi lasciati vuoti per compatibilità) e con `?lieve=1` salta i trigger di alert engine, linea e scheduler; la Lavagna dà la `chiave` di ogni selezione. File: `TurnoCard.jsx`, `AzioniRapideStrip.jsx`, `KpiMini.jsx`, `useAutoRefresh.js` (nuovi), `Lavagna.jsx` (spezzata in pezzi riusabili, card intera invariata per HomeCucina), `Home.jsx`, `DashboardSala.jsx`, `HomeCucina.jsx`, `PreventiviInAttesaCard.jsx`, `useHomeWidgets.js`, `useLavagna.js`, `dashboard_router.py`, `lavagna_service.py`.

## 2026-11-04 — Vini 4.9: Listini dei fornitori (VMF.4) `[core]`

Migrazione 228 (`vini_listini`, `vini_listini_righe`, tre settings). Nuova pagina **Vini › Listini**: scegli il fornitore, carichi il PDF del listino, TRGB legge le righe e propone per ognuna il vino della cantina (il produttore deve tornare, poi nome, annata e formato; ogni vino prende una riga sola). Le righe sicure arrivano già spuntate; le altre si cambiano con la ricerca o si tolgono con «Non interessa». Confermando, il prezzo diventa il **listino di quel fornitore** con la data del listino (scheda vino › Prezzi › Fornitori): è un riferimento, il costo in carta resta l'ultimo pagato (D5). Le righe confermate fanno da memoria per il listino successivo dello stesso fornitore. Il PDF resta archiviato e si riapre dalla pagina. Provato su copia del DB con i listini 0,75 10/2026 e Marenzi 11/2026. File: `vini_listini_service.py`, `vini_multifornitore_router.py`, `ListiniVini.jsx`, `ViniNav.jsx`, `App.jsx`, `228_vini_listini.py`.

## 2026-11-03 — Vini 4.8: Fatture, ricerca del vino come in Vendite `[core]`

Nessuna migrazione. In Vini › Fatture la casella «Cerca un altro vino» cerca mentre scrivi (come in Vendite) su produttore, nome, denominazione e annata: devono comparire tutte le parole («michael pinot 2024»), entrano anche le annate a 0 bottiglie e non c'è più il limite a 15 risultati (cercando «corne» mancavano dei vini). Ordine: produttore, vino, annata più recente. File: `vini_fatture_service.cerca_vini`, `vini_multifornitore_router.py`, `FattureVini.jsx`.

## 2026-11-03 — Vini 4.7: Fatture, le righe uguali seguono subito `[core]`

Nessuna migrazione. Abbinando (o togliendo con «Non è in cantina») una riga di fattura, le altre righe ancora da abbinare dello stesso fornitore con la stessa descrizione seguono subito la stessa scelta; prima succedeva solo ricaricando la pagina, e sembrava che la riga non sparisse (Sogegross ha 19 righe identiche «PINOT NERO A.A.DOC CL.75 S.MICHELE A»). File: `vini_fatture_service.applica_a_uguali`, `vini_multifornitore_router.py`, `FattureVini.jsx`.

## 2026-11-03 — Vini 4.6: fatture, «CT» che è una bottiglia sola `[core]`

Nessuna migrazione. Balan fattura a volte una bottiglia con unità «CT»: con il cartone da 6 presunto, Le Cerrate 2023 (fattura 833/1) risultava 1,90 € invece di 11,39 €. Ora, se il cartone non dice quante bottiglie, TRGB sceglie la lettura (6 o 1) più vicina al prezzo registrato. Il caso è stato corretto a mano (pagato Balan 11,39 € del 23/03/2026). File: `vini_fatture_service.py`.

## 2026-11-03 — Conti iPratico: varianti delle righe (il «Piatto pranzo» dice quale piatto è) `[core]`

Corrispettivi 4.13, nessuna migrazione numerata: due colonne nullable `varianti` e `note` in `cassa_conti_righe`, aggiunte al boot se mancano. In sala il «Piatto pranzo» si batte con una variante che dice quale piatto è: finora TRGB salvava solo il nome della riga. Lo scarico ora legge ogni campo della riga che contiene «variant»/«modifier» e le note. **Cucina › Piatti che vanno:** nel tipo Pranzo i piatti si separano per variante («Piatto Pranzo · Casoncelli»). **Scheda cliente:** nello scontrino e in «Prende di solito» la variante sta accanto al nome. **Impostazioni Vendite › iPratico Cloud › conti di un giorno:** varianti in verde e note in arancio. I giorni già scaricati non hanno le varianti finché non si riscaricano (da quella pagina, «Scarica» un periodo). Per controllo: `GET /cassa/ipratico/grezzo/?data=AAAA-MM-GG&cerca=pranzo` (admin) mostra le righe come arrivano da iPratico.

## 2026-11-03 — Statistiche › Servizio: arrivi prenotati accanto alla cassa `[core]`

Statistiche 1.6, nessuna migrazione. Nei grafici degli arrivi (pranzo e cena) ci sono due barre per mezz'ora: **Prenotati** (coperti delle prenotazioni che si sono presentate, per ora del pasto) e **In cassa** (coperti per apertura del conto, walk-in compresi). Sotto, i minuti che passano di solito fra l'ora prenotata e l'apertura del conto, sulle prenotazioni abbinate a un conto (mediana; ultimi 3 mesi: 2 minuti a pranzo, 6 a cena). Le prenotazioni si leggono da `clienti.sqlite3` in sola lettura, come per la linguetta Sito.

## 2026-11-03 — Home: widget «⏳ Preventivi in attesa» `[core]`

Clienti 3.25, nessuna migrazione. Nella Home, sotto le Selezioni, i preventivi che aspettano la conferma del cliente dalla scadenza più vicina: cliente, data, coperti, numero e il chip «tra N gg» (giallo entro i giorni di avviso), «scade oggi» o «scaduta da N gg». Tocco = apre il preventivo; per admin ⏳ Proroga e, a scadenza passata col tavolo ancora tenuto, 🔓 Libera tavolo. Lo vedono i ruoli avvisati (Impostazioni › Preventivi: admin, capo sala) e admin; se non c'è niente in attesa non compare. API `GET /preventivi/in-attesa`.

Correzione (stesso giorno): su iPad/Mac la pagina 1 della Home aveva altezza fissa e il widget finiva tagliato sotto le Selezioni. Ora la pagina 1 scorre in verticale; la lista prenotazioni di oggi resta contenuta (scorre dentro la sua card). Il widget era andato in produzione dentro db30c70d (push di un'altra sessione).

## 2026-11-03 — Preventivi: scadenza della conferma col tavolo + staff in CC nelle email `[core]`

Sistema 5.93, clienti 3.24, prenotazioni 2.30, **mig 227** (`clienti_preventivi_storico`; `clienti_preventivi_invii.cc/reply_to`; `clienti_prenotazioni.motivo_cancellazione`). **Scadenza:** un preventivo nuovo nasce con la scadenza di conferma a oggi + N giorni (Impostazioni › Preventivi, 10), modificabile; in scheda «tra N giorni», «⏳ Proroga scadenza» (giorni proposti in Impostazioni, scritto nello storico) e «🔓 Libera tavolo» (cancella la prenotazione collegata col motivo «preventivo scaduto», preventivo «scaduto»; al cliente non parte niente; se è TheFork ricorda di cancellarla anche in TheFork Manager). X giorni prima (2) e il giorno della scadenza, se il preventivo è ancora in attesa: campanello ai ruoli scelti (admin, capo sala) + email all'indirizzo staff con cliente, data, coperti e i link a preventivo e Planning, una volta sola per scadenza; il controllo gira ogni ora da solo (non serve aprire la Home). Confermato o rifiutato prima: niente avvisi, la prenotazione resta. Nel Planning ⏳ sulla riga e «In attesa di conferma preventivo — scade il …» nella riga aperta con «Libera tavolo». «🕓 Storico» nella scheda: stati, scadenze, proroghe, avvisi, tavolo. **Email:** lo staff va in **CC visibile** sulla stessa email (precompilato e modificabile nel pannello), con **Rispondi a** configurabile; il registro invii salva cc e reply-to; chi è già in CC non riceve più la copia separata (una sola email allo staff). WhatsApp: copia separata come prima. Impostazioni › Preventivi riunisce indirizzo staff, Rispondi a, giorni e ruoli. Decisione di Marco: alla scadenza solo avviso + «Libera tavolo» a mano (niente liberazione automatica).

## 2026-11-03 — Vini › Fatture: i prezzi pagati arrivano dalle fatture (VMF.3) `[core]`

Vini 4.5, sistema 5.92, **mig 226**. Nuova pagina **Vini › Fatture**: le righe BEVANDE › VINO delle fatture elettroniche dal 2026 diventano i prezzi pagati dei vini. **Chi emette la fattura decide il fornitore** (Marco 02/11): un distributore (0,75 dal suo magazzino, Marenzi…) oppure una cantina, e allora l'acquisto è «Diretto» anche se l'ordine è passato da un agente. Ogni emittente si classifica una volta. Per ogni riga TRGB propone il vino (produttore, nome, annata, formato), «✓ Abbina i sicuri» li fa in blocco, e ogni abbinamento si ricorda per le fatture successive. Prezzo netto a bottiglia anche dai cartoni («0,75X6»; cartone senza numero = 6 presunte, da verificare). Confronto col prezzo registrato al carico/ordine o col costo che c'era: entro ±2% vale la fattura e sostituisce anche il fornitore, oltre finisce in «Da verificare» con «Vale la fattura» / «Vale il registrato». **I prezzi pagati sono netti**: `EURO_LISTINO` resta il listino della scheda (netto ÷ (1 − sconto)); la mig 226 ha portato al netto i pagati già scritti. Nel carico il €/bt proposto è ora il netto. Servizio platform nuovo `fatture_righe_service` (lettura fatture per gli altri moduli). Setting `vmf_fatture_dal`.

## 2026-11-02 — Pratiche 1.2: sezioni, debiti, «in attesa di mezzi» `[core]`

Pratiche 1.2, sistema 5.91, connettore 1.9. Nessuna migrazione numerata: `pratiche.sqlite3` si aggiorna al boot (v1.1, idempotente, con copia `pratiche.sqlite3.bak-v11-*` prima delle colonne nuove). **Sezioni** scelte da Marco (`pratiche_sezioni`; partenza: Agenzia Entrate, Riscossione (ADER), Enti e fondi, Tributi locali, Fornitori e recupero crediti, Legale): chip con conteggi in /pratiche, filtro, residuo della sezione, modale «Sezioni e atti». **Campi del debito**: tipo d'atto col gradino (comunicazione di irregolarità → avviso bonario → cartella → avviso di intimazione → pignoramento, `pratiche_tipi_atto`), riferimento dell'atto, periodo, dovuto, residuo; il primo valore si scrive, ogni cambio resta nella storia «da → a» (`pratiche_passi.modifiche`). **In attesa di mezzi**: flag (lo stato non cambia), fuori da scadute e ferme, torna «da rivedere» ogni 30 giorni (`pratiche_config.giorni_revisione`), bottone «Rivista, ancora senza mezzi»; gruppo «da rivedere» nell'avviso `pratiche_termini` e nella card Home. **Rate**: una pratica collegata a una spesa fissa (`controllo_gestione/spesa_fissa`) mostra pagate, in distinta non abbinate in banca, scadute; `GET /controllo-gestione/spese-fisse/{id}/piano-rate` porta anche distinta e data originale. MCP: `pratiche_riepilogo` (per il giro), `pratica_correggi`, sezione e campi del debito in `pratiche_elenco`/`pratica_crea`/`pratica_passo`, rate in `pratica_leggi`. ⚠️ Il backend è andato in produzione dentro d7530b53 (push.sh di un'altra sessione con `git add -A`); la scheda nuova e i doc vanno con questo push. File: `pratiche_db.py`, `pratiche_service.py`, `pratiche_router.py`, `alert_engine.py`, `dashboard_router.py`, `controllo_gestione_router.py`, `connettore/server.py`, `PraticheElenco.jsx`, `PraticaScheda.jsx`, `PraticheCampi.jsx` (nuovo), `praticheUtils.js`.

## 2026-11-02 — Vini 4.4: Fornitori con lo stile della scheda `[core]`

Nessuna migrazione. La sezione Fornitori (scheda vino › Prezzi) e «Da chi arriva» (Movimenti › Carico) usano gli stessi elementi delle altre linguette: tabelle con intestazione grigia, pill per preferito/origine/tipo, campi del form Movimenti, pulsanti `Btn` («⭐ Rendi preferito», «Togli», «Scarta»), riquadro «Costo in uso». Nello storico prezzi i cambi del multi-fornitore compaiono come «Ultimo pagato». File: `FornitoriVino.jsx`, `CaricoFornitore.jsx`, `SchedaVino.jsx`.

## 2026-11-02 — Vini multi-fornitore (VMF.1 + VMF.2) `[core]`

Vini 4.3, sistema 5.90, **mig 225**. Un vino si può comprare da più fornitori: scheda vino › Prezzi › **Fornitori** con ⭐ preferito (quello degli ordini), per ogni annata l'ultimo prezzo pagato e di listino presso ciascun fornitore, prezzo a mano, storico e «scarta». Regola del costo decisa da Marco: **il costo è l'ultimo prezzo pagato**, da chiunque; un listino resta solo riferimento. Nel **carico** compare «Da chi arriva»: l'ordine aperto (il carico lo chiude e vale il prezzo dell'ordine) oppure la tendina dei fornitori del vino con l'ultimo usato in cima e «➕ aggiungi». Quando il costo cambia passa dallo storico prezzi e il prezzo in carta si ricalcola col markup (non se «forza prezzo»). Dati di oggi: il distributore di ogni vino diventa il suo primo fornitore e il costo attuale un pagato «storico». Nuova soglia `vmf_soglia_fattura_pct` (2%) per le fatture (VMF.3, da fare). Spec `docs/spec_vini_multifornitore.md`.

## 2026-11-02 — Statistiche › Servizio (dai conti di cassa) `[core]`

Statistiche 1.5, nessuna migrazione. IP.1 parte 2. Nuova linguetta **Servizio** (`/statistiche/servizio`, solo admin) che rende fissa e sempre aggiornata l'analisi dei conti del 28/10: per 30 giorni, 3 mesi o 12 mesi, con il confronto sul periodo prima della stessa lunghezza — incasso, coperti, spesa a coperto, coperti a servizio, durata media (pranzo e cena); **giorni e turni** (media per servizio di coperti, incasso e spesa a coperto, colore più pieno dove ci sono più coperti); **arrivi** a pranzo e a cena per mezz'ora (dall'apertura del conto); **sale**; **tavoli per numero di persone** (spesa a coperto e durata); **mese per mese**. I conti senza coperti (eventi, fatture, banco) contano nell'incasso ma non nella spesa a coperto. API `GET /statistiche/servizio/?giorni=N` (o `dal`/`al`), servizio `vendite_conti_service.servizio_riepilogo`.

## 2026-11-02 — WhatsApp del locale in sola lettura per il giro `[core]`

Clienti 3.23, sistema 5.89, **mig 224**, connettore MCP 1.8. Il giro del mattino non vedeva WhatsApp. Con la «coexistence» ufficiale di Meta il numero resta sull'app WhatsApp Business del telefono e una copia dei messaggi arriva a TRGB: webhook firmato `GET/POST /clienti/whatsapp/webhook` (messaggi in arrivo, messaggi scritti dall'app, storico di 6 mesi, rubrica, avvisi di scollegamento con notifica agli admin), archivio in `clienti_wa_*` con cancellazione automatica dopo 90 giorni (configurabile), pagina Clienti › Impostazioni › WhatsApp («Collega WhatsApp» con l'Embedded Signup di Meta, stato, chat recenti con «da rispondere»). Strumenti MCP in sola lettura: `whatsapp_conversazioni`, `whatsapp_cerca`, `preventivi_inviati`. Nessun invio ai clienti. Media non scaricati, gruppi esclusi (limite Meta). Chiavi solo nel `.env`; il token del collegamento non si salva. Guida per il pannello Meta in `docs/guida_whatsapp_meta.md`. File: `clienti_whatsapp_service.py`, `clienti_whatsapp_router.py`, `preventivi_service.py`, `connettore/server.py`, `main.py`, `ClientiWhatsApp.jsx`, `ClientiImpostazioni.jsx`, `core/moduli/clienti/module.json`, mig 224.

## 2026-11-02 — Note di credito collegate alla fattura `[core]`

Gestione Acquisti 3.4, sistema 5.88, **mig 223** (roadmap A.1 fase 3). Una nota di credito si collega alla fattura dello stesso fornitore che storna, dal pannello **Note di credito** nel Riepilogo del dettaglio fattura (compare se il fornitore ha note ancora da usare): la sua cifra conta come pagata su quella fattura, come un secondo bonifico. Caso d'origine: Orobica 206649/FTM da 7.625,93 € pagata con RiBa da 7.621,12 € + NC 101745/NCV da 4,81 € → prima restava «parziale» per sempre, ora è pagata. Se la NC arriva prima del pagamento la fattura resta parziale e il bonifico del resto la chiude; se la NC storna tutta la fattura, la fattura è chiusa senza bonifico. Una nota si può dividere su più fatture finché ne resta; si scollega con ✕. Sul dettaglio della nota si vedono le fatture che storna e quanto ne resta. Una NC non collegata continua a contare solo nel conto economico (fase 2). Il collegamento automatico dai dati della fattura elettronica (DatiFattureCollegate) non c'è ancora. File: `note_credito_service.py`, `fe_import.py`, `banca_router.py`, `fatture_stato_service.py`, `NoteCreditoPanel.jsx`, `FattureDettaglio.jsx`, mig 223.

## 2026-11-01 — Calendario turni: la Sala Cena col suo orario `[core]`

Dipendenti 2.42, nessuna migrazione. Marco: «mi sono iscritto al mio calendario turni, ma vedo solo la cucina e non la sala». Il feed conteneva già tutti i turni, ma la Sala Cena finisce alle «24:00» (orario del reparto Sala): `time(24, 0)` andava in errore e il turno usciva come evento di tutto il giorno, che sull'iPhone finisce nella fascetta in alto. `turni_calendario_service`: gli orari si leggono in minuti (24:00 = fine giornata) e il turno che passa la mezzanotte va al giorno dopo. Il telefono rilegge il feed da solo (REFRESH 1h).

## 2026-10-31 — Prenotazioni: il 4 si divide anche quando è occupato `[core]`

Prenotazioni 2.32, nessuna migrazione. Marco: «è sparita la possibilità di dividere il 4, infatti vedi una prenotazione che "non ha posto" ma in realtà c'è» (sabato 31, cena: Pavoni 2 persone sul «4», Buquicchio 2 persone senza posto). Le metà del 4 si chiamano «4C» e «4»: «4» scritto valeva sempre il tavolo intero. Ora nel motore (`_contesto` → `ambigui`, `risolvi`) «4» da solo con coperti che stanno nella metà «4» occupa solo quella metà, e il 4C resta libero (suggerito). `POST /tavoli/divisioni` accetta un tavolo occupato se la sua metà ha lo stesso nome e chi c'è sopra ci sta; in mappa «✂️ Dividi» c'è anche nella scheda della prenotazione (prima solo nel menu del tavolo libero).

## 2026-10-30 — Nuovo ruolo «Capo Sala» `[core]`

Sistema 5.86, mig 221. Il livello che finora si chiamava Sommelier è in realtà il Capo Sala: nasce `capo_sala` con gli stessi permessi del sommelier di oggi (vini, prenotazioni, clienti, selezioni, chiusura turno, ricette in lettura, food cost) e le stesse azioni in Home. Il sommelier invece ha ora tutto il modulo Vini (vini 4.2): Anagrafiche, Impostazioni e iPratico Sync. Le operazioni di massa (import/reset, ricalcolo di tutti i prezzi, locazioni, backup) restano agli admin.

## 2026-10-29 — Linea cucina: scorta di dispensa, e il «+» fra parentesi non spezza la voce `[core]`

cucinaScorte 1.13, sistema 5.85, mig 220. Marco: «mettiamo la dispensa». Nuovo `cucina_articoli.scorta_min_dispensa` (riempito dal `scorta_minima` degli articoli SECCO: riso 10 kg, fusilloni 5, pasta mista 3, pipe 5); con un minimo la partita ha la voce `SCORTA_DISPENSA`, contata sui ripiani DISPENSA/SCAFFALE come frigo e gelo (conferma = rettifica per ripiano; sotto il minimo → Lista spesa «da confermare»). «Minimo dispensa» e giacenza in dispensa nella scheda Linea delle ricette. File: mig 220, `cucina_scorte_db`, `cucina_scorte_router`, `cucina_scorte_service` (FAMIGLIE_LINEA), `linea_checklist`, `linea_esiti`, `tasks_schema`, `tasks_router`, `CucinaMobile.jsx`, `InstanceDetail.jsx`, `LineaTab.jsx`. Dati: create via UI-API le ubicazioni «Banco frigo 1» (3 sportelli × 2 ripiani, S1-1…S3-2), «Banco frigo 2» (2 sportelli × 3 ripiani + 2 cassettoni, S1-1…S2-3, C1, C2) e «Dispensa» (1 ripiano).

Inoltre, senza migrazione: Nella dotazione di linea il «+» spezza in più voci solo fuori dalle parentesi: «Filetto di manzo — 6 porzionati (+ 1 intero in cella)» usciva in due righe monche; ora è una riga sola col numero 6 (`services/linea_checklist._parti_linea`, `cucina_scorte_db.numero_dotazione`).

## 2026-10-29 — Mappa: «Stacca» anche da un'unione occupata `[core]`

Prenotazioni 2.31 (fix, nessuna migrazione). Un'unione su cui c'è una prenotazione (anche solo su uno dei suoi tavoli) al clic apre la scheda della prenotazione, non il menu del tavolo: «✂️ Stacca» non si raggiungeva (segnalato da Marco con 10+8 sotto la Manenti). Ora c'è anche nella scheda della prenotazione.

## 2026-10-29 — Prenotazioni: la sala si sposta durante il servizio `[core]`

Prenotazioni 2.31, sistema 5.84, mig 219. Marco: «mi permette anche di trascinare e spostare i tavoli per quel servizio; quando vado in assegnazione posso editare la sala». Nella mappa del turno, in assegnazione o con «✋ Sposta», i tavoli e le tavolate unite si trascinano (scatto di 5 px; un tocco senza trascinare resta un clic). La posizione vale solo per quel giorno e turno (`tavoli_posizioni_turno`, chiave = id del tavolo, «11A», «Lu<id>» per un'unione, «Lp<id>» per i tavoli di una prenotazione) e non tocca la piantina dell'Editor. `PUT /prenotazioni/tavoli/posizioni-turno/sposta`, `DELETE /prenotazioni/tavoli/posizioni-turno/{data}/{turno}` («↺ Sala com'era»: le unioni restano). Una tavolata spostata a mano resta dove l'hanno messa.

**Più tavoli da TheFork** (Marco: «se gli arriva questa info da TheFork deve già creare secondo quella info, unendo, senza prolunghe»): `thefork_service._sincronizza_prenotazione` chiama `tavoli_srv.unione_da_prenotazione(pid)` → unione del turno coi tavoli di TheFork (nomi → id, metà comprese), `creato_da = thefork:<id>`, senza prolunghe; tavoli cambiati = unione rifatta, prenotazione cancellata = tolta. Anche nel recupero periodico, una volta, per quelle di oggi in poi già arrivate. «Stacca» su un'unione da TheFork la segna `staccata` (mig 219) invece di cancellarla, così non torna; la mappa non la ridisegna unita.

## 2026-10-29 — Prenotazioni: tavolate per lungo in mappa `[core]`

Prenotazioni 2.30, nessuna migrazione. Marco (screenshot della Manenti su 7+9+4+8+10 disegnata in verticale e «non ci sta»): «la nostra sala va per lungo non per largo, quindi il 10 devi girarlo… se stai in quello spazio sei giusto». `_unisci_in_mappa`: la tavolata corre nel verso della sala (`prenotazioni_config.verso_tavolate`, default orizzontale), ogni tavolo col lato lungo nella fila, spessore del tavolo più largo; si piazza il più vicino possibile a dove stanno i suoi tavoli senza toccare altri tavoli né elementi (bancone, colonne). Se il disegno non ha posto resta sopra (il disegno non è in scala); «non ci sta» solo se è più lunga della sala, finché non arrivano le misure vere.

## 2026-10-29 — Prenotazioni: la sala cambia mentre unisci i tavoli `[core]`

Prenotazioni 2.29, sistema 5.83, mig 218. Marco: «vorrei che la sala cambiasse dinamicamente in base a come unisci il tavolo». Nella mappa del turno «🔗 Unisci» (anche durante «assegna», dove diventa «Unisci e assegna»), si toccano i tavoli, prolunghe facoltative → `POST /prenotazioni/tavoli/unioni` crea l'unione per quel giorno e turno (`tavoli_unioni`). In mappa i tavoli diventano un rettangolo unico: parte dal tavolo più grande, lungo il suo lato lungo, verso gli altri (+16 px a prolunga finché non ci sono le misure vere); se finisce sopra un altro tavolo della sala o fuori dal disegno è rosso «non ci sta (…)». Lo stesso disegno per una prenotazione scritta su più tavoli. Menu del rettangolo: aggiungi prenotazione, «✂️ Stacca» (`DELETE /tavoli/unioni/{id}`). Posti: quelli della combinazione salvata se è la stessa (corretti per le prolunghe), se no la regola di Marco (2 di capotavola + posti del tavolo meno 1, minimo 2 + 2 a prolunga); `PUT /tavoli/unioni/{id}` per correggerli. Il motore per tavoli usa l'unione intera (o una combinazione più grande che la contiene), mai un suo tavolo da solo. Unire una metà (4C) divide il 4 per il turno. Gli «assetti» fissi provati prima sono stati scartati: non pubblicati.

## 2026-10-29 — Prenotazioni: prolunga facoltativa `[core]`

Prenotazioni 2.28, sistema 5.82, mig 217. Marco: «se la collego la prolunga aggiunge 2 posti, se non mi serve posso non metterla». Una combinazione si salva con tutte le prolunghe montate; il motore per tavoli la usa anche con meno prolunghe (fino a nessuna, se i tavoli sono almeno due), togliendo `posti_prolunga` (2, Impostazioni) posti per ognuna, e conta solo le prolunghe davvero usate contro «Prolunghe che avete». Non servono più le stesse unioni salvate con e senza prolunga. Una prenotazione scritta su un'unione con prolunghe usa la variante più piccola dove sta.

## 2026-10-29 — Prenotazioni: il motore per tavoli al lavoro, online automatico `[core]`

Prenotazioni 2.27, sistema 5.81, mig 216. Chiesto da Marco dopo il doppione del 29/10 («lavoriamo per sistemarlo da oggi»).
- **Planning:** nella colonna Tavolo, per chi non ce l'ha, il tavolo suggerito dal motore («→ 0+1», clic = assegna; tratteggio giallo = solo sotto il minimo del tavolo); «non entra» in rosso; tavolo scritto su un tavolo già occupato a quell'ora = ⚠️. Nell'intestazione del turno: «🔴 N non entrano», «⚠️ tavoli doppi», «🪑 Assegna i suggeriti». Il planning porta `motore.{pranzo,cena}` (`piano_sicuro`).
- **Form:** sotto data/ora/persone «🪑 Entra: tavolo suggerito X» con «Usa», oppure «🔴 non c'è un tavolo». La tendina del tavolo accetta anche le unioni («0+1»).
- **Sito:** un orario si vende solo se il motore trova un tavolo (gruppi in richiesta esclusi); coi tavoli in mappa la capienza in coperti non conta più (era quella che sbagliava col doppione).
- **Online automatico** (`prenotazioni_online_auto_service.py`): fascia per fascia l'online resta aperto finché entra un tavolo da `soglia_online_tavolo` (6) e la fascia non è piena; se no si chiude, anche su TheFork, e si riapre quando si libera. Modalità in Impostazioni: spento / in prova (default: calcola e mostra nel pannello Fasce «il motore chiuderebbe», non tocca niente) / attivo. Le fasce cambiate a mano (✋) il motore non le tocca finché non si preme «torna automatico». Ricalcolo dopo ogni scrittura su /prenotazioni, dopo un evento TheFork, dopo una prenotazione dal sito, e ogni 10 minuti, per `online_automatico_giorni` (14) giorni. Motivo nel registro delle fasce.
- **Metà dei tavoli dividibili:** in Editor Tavoli si scrivono i nomi delle due metà (`tavoli.nomi_meta`, es. «4, 4C»). Il motore usa il tavolo intero o, se conviene, una metà; le metà si mettono nelle combinazioni (id «11A»/«11B»); scrivere una prenotazione su «4C» divide il 4 per quel turno (la mappa mostra 4 e 4C). «4» scritto vale il tavolo intero, o la metà se quel turno qualcuno è sul 4C.
- Le prenotazioni «andate» (LEFT) liberano il tavolo per il motore.
- Prova sullo storico (1/8–28/10, tavoli tolti, 4 = 4 + 4C): 1.097 su 1.109 trovano posto; la cena del 10/10 passa da 5 a 2 fuori.

## 2026-10-29 — Gift card «in bianco» per le scatoline di Natale `[core]`

Clienti 3.22, nessuna migrazione (stato nuovo `in_bianco`, colonne già esistenti). «+ Lotto in bianco» crea N codici di fila (es. 20, B126-359 …) senza prezzo, con una scadenza fissa per tutto il lotto (es. 25/12/2027) o vuota (allora parte dalla vendita). Non sono spendibili e non contano nel valore in circolazione né negli avvisi. Dal filtro «In bianco» si stampano tutte le etichette in un PDF solo (una per pagina, rotolo 29×90). Alla vendita: Scansiona o codice → «Vendi» → prezzo (o esperienza) e intestatario; la card diventa attiva con data di emissione = vendita. Chi inquadra una card non ancora venduta legge «non ancora attivato»; Scarica la rifiuta. Una card in bianco annullata e riattivata torna in bianco, non attiva. Endpoint: `POST /clienti/giftcard/in-bianco`, `POST /clienti/giftcard/{id}/vendi`. File: `clienti_giftcard_router.py`, `ClientiGiftCard.jsx` (ModaleInBianco, ModaleNuova in modalità vendita), `EtichettaGiftCard.jsx`, `utils/pdfEtichetta.js` (v1.3, più pagine), `Regalo.jsx`.

## 2026-10-29 — Prenotazioni: motore per tavoli (passo 2, backend) `[core]`

Prenotazioni 2.26, nessuna migrazione. Service nuovo `prenotazioni_tavoli_service.py`, sola lettura: per un giorno e turno mette ogni prenotazione senza tavolo sul tavolo o sulla combinazione che fa stare tutti col minor spreco di posti (sale aperte, tavoli divisi e bloccati, durata 90/120, gruppi da 10 tutto il turno, prolunghe disponibili), tenendo fermi i tavoli già scritti. Un tavolo sotto il suo minimo si usa solo se serve e viene segnato «forzato». Endpoint `GET /prenotazioni/motore/piano` (tavolo suggerito per prenotazione) e `GET /prenotazioni/motore/verifica` (una prenotazione nuova di N persone alle HH:MM entra senza lasciare fuori nessuno? dove?). Provato sulle 141 serate e pranzi dal 1° agosto al 28 ottobre togliendo i tavoli scritti: 1.105 prenotazioni su 1.122 trovano posto da sole; restano fuori i gruppi grandi su unioni non salvate (7+8+9+10, 4+5+7+8+9…) e la cena del 10 ottobre, piena oltre i tavoli con 120 minuti. Nessuna schermata ancora: arrivano nel Planning e nel form.

**Fix doppione** («Tieni quella TheFork, elimina questa»): ora passano alla prenotazione tenuta anche il preventivo collegato (`preventivo_id`, e `clienti_preventivi.prenotazione_id`), il menù dell'evento e la richiesta del cliente; prima si perdevano. La risposta dice `clienti_diversi` quando TheFork ha creato un suo cliente: quello va unito a mano in Clienti.

## 2026-10-29 — Prenotazioni: prolunghe nelle combinazioni `[core]`

Prenotazioni 2.25, sistema 5.80, mig 215. Una combinazione di tavoli può usare le prolunghe: una coppia allungata («0+1 + prolunga») o anche un tavolo solo («4 + prolunga»). In Editor Tavoli › Combinazioni, accanto ai posti, c'è il campo «prolunghe»; il nome si aggiorna da solo e le combinazioni con prolunga hanno 🔧. Si cambia anche dopo, cliccando sui posti. In Impostazioni si scrive quante prolunghe ha il locale: il motore per tavoli (passo 2) non ne userà più di quante ce ne sono nello stesso turno.

## 2026-10-28 — Statistiche dai conti di cassa + Cucina › «Piatti che vanno» `[core]`

Ricette 3.37, statistiche 1.4, nessuna migrazione numerata (tabellina `statistiche_conti_config` creata al volo in foodcost.db). IP.1, chiesto da Marco. **Statistiche:** da novembre 2026 i mesi non si importano più dal `.xls` di iPratico: si calcolano dai conti di cassa (servizio platform nuovo `vendite_conti_service`, sola lettura su `cassa_conti.sqlite3`) e si scrivono nelle stesse tabelle `ipratico_categorie`/`ipratico_prodotti`, così Dashboard, Prodotti, trend e «Cosa consuma un coperto» continuano uguali. Si aggiornano da sole (al massimo ogni 10 minuti, quando si apre una pagina di Statistiche) o con `POST /statistiche/conti/aggiorna/`; il mese in corso cresce giorno per giorno. Un `.xls` caricato a mano per un mese vince sui conti. Provato su settembre 2026: categorie e quantità tornano con l'export `.xls` (Primi 561 contro 564 porzioni, totale entro l'1%); la riga «no_name» della cassa (totale del conto) non si conta, le righe senza categoria vanno in «BATTUTA SINGOLA» come nell'export, sconti spalmati sulle righe. **Cucina › Piatti che vanno** (`/cucina/piatti`, linguetta nella nav Cucina e voce di menu; admin, chef, sous chef): porzioni per tipo (degustazione, pranzo, antipasti, primi, secondi, contorni, dolci, fuori carta) per ieri, 7 giorni, 30 giorni o 3 mesi, pranzo e/o cena; per ogni piatto la freccia rispetto al periodo prima a parità di servizi; riquadri «In crescita», «In calo», «Non usciti più»; tocco su un piatto = andamento giorno per giorno. Solo porzioni, niente euro. API `GET /cucina/vendite/piatti/` e `/cucina/vendite/piatto/` (router nuovo `cucina_vendite_router`, modulo ricette).

## 2026-10-28 — Prenotazioni: sale aperte, capienza dai tavoli, combinazioni `[core]`

Prenotazioni 2.24, sistema 5.79, mig 214. Primo passo della disponibilità **per tavoli** (decisione di Marco). Ogni sala ha un'apertura di default (Impostazioni › Capienza & Turni › Sale: Dehor non più usato, Veranda solo col bel tempo) e dal Planning si apre o chiude per quel giorno e turno coi bottoni accanto a «🕒 Fasce». La capienza del turno è la somma dei posti massimi dei tavoli delle sale aperte (tolti i bloccati), non più il 50 fisso; vale anche per il sito. In Editor Tavoli c'è il pannello «Combinazioni» per sala: nuova (spunti i tavoli, posti min–max), «Proponi i tavoli vicini» (coppie vicine sulla piantina, da scegliere e correggere), elimina. I posti della combinazione li decide Marco (0+1 coi capotavola = 6): la somma dei tavoli è solo il punto di partenza e si cambia anche dopo, cliccando sui posti. Durata del tavolo: il pranzo di sabato e domenica dura come la sera (giorni e minuti in Impostazioni) e dai 10 coperti in su il tavolo resta occupato tutto il turno; la barra «in sala» del Planning lo usa già.

## 2026-10-28 — Prenotazioni: modifica dal Planning `[core]`

Prenotazioni 2.23. Nella riga aperta del Planning c'è «✏️ **Modifica**»: si apre lo stesso form della nuova prenotazione con i dati già dentro (giorno, ora, persone, tavolo, canale, occasione, allergie, note, seggioloni, anche il cliente) e si salva. Prima una prenotazione si poteva solo cambiare di stato o di tavolo. Per quelle arrivate da TheFork il form avvisa che giorno, ora e persone vanno cambiati anche in TheFork Manager, altrimenti al prossimo aggiornamento tornano come lì. Lato server `PUT /prenotazioni/{id}` ora chiede il ruolo (sala, sommelier, admin), accetta il cambio cliente e rifiuta stati non validi.

## 2026-10-28 — Preventivi: «Confermato» che non resta muto `[core]`

Clienti 3.21. Marco ha confermato un preventivo con cinque menù proposti e «non è successo nulla». Per confermare serve sapere quale menù ha scelto il cliente: se la scheda non aveva ancora i menù dal composer, la conferma partiva senza scelta e il server la rifiutava con un messaggio che spariva in 3 secondi. Ora la scheda rilegge i menù dal server e chiede quale («Quale menù ha scelto?»), anche se il rifiuto arriva dal server; su telefono e iPad la barra in basso ha «✅ Confermato» (prima mostrava solo «→ In attesa»); gli errori restano visibili 7 secondi. Nel riquadro del menù scelto («Il cliente ha scelto …») c'è ora «✅ Conferma l'evento»: segnare il menù scelto non conferma l'evento, era questo il passo che mancava.

## 2026-10-27 — Chiusura turno: preconto senza tavolo non si perde più `[core]`

Corrispettivi 4.12, nessuna migrazione. Un preconto con l'importo ma senza il tavolo veniva scartato in silenzio, sia dalla pagina sia dal server, anche quando si correggeva una chiusura già salvata. Ora si salva col tavolo «—». Solo le righe vuote (niente tavolo, niente importo) restano scartate. File: `ChiusuraTurno.jsx`, `chiusure_turno.py`.

## 2026-10-27 — Gift card: lo staff scansiona dall'app `[core]`

Clienti 3.20, nessuna migrazione. Nella pagina Gift Card, accanto a «Verifica», c'è **«📷 Scansiona»**: si inquadra il QR dell'etichetta e la card compare nel riquadro del banco con Scarica. Funziona anche dall'app sulla schermata Home e non dipende dal login di Safari. La pagina `/regalo` mostra ora sempre e solo la vista del cliente: la vista staff col login del browser è tolta (decisione di Marco). Riusa `components/QrScanner.jsx` (lo stesso delle Vendite vini) e `GET /clienti/giftcard/qr/{token}`. File: `ClientiGiftCard.jsx`, `Regalo.jsx`.

## 2026-10-26 — Gift card: «Buono non riconosciuto» leggibile `[core]`

Clienti 3.19, nessuna migrazione. Sulla pagina `/regalo`, con un QR che non corrisponde a nessuna card (o con un errore di rete) il riquadro restava bianco: il testo era avorio su fondo avorio. Ora prende il bordeaux come il resto. File: `Regalo.jsx`.

## 2026-10-26 — Gift card: etichetta sul rotolo 29×90 `[core]`

Clienti 3.18, nessuna migrazione. Il rotolo nella Brother è 29×90 (non 29×62): l'etichetta è ora 90×29, con QR e testo centrati, e sta nel riquadro 122×36 del buono. Il PDF esce in piedi 29×90, nel verso del rotolo: nel dialogo di stampa carta «29x90mm», niente rotazione né riduzione. Provata in stampa da Anteprima. `utils/pdfEtichetta.js` v1.2: opzioni `ruota` e `centra`.

## 2026-10-25 — Gift card: etichetta in PDF 62×29 e «Prenota il tavolo» `[mixed]`

Clienti 3.17, prenotazioni 2.22, nessuna migrazione. L'etichetta non si stampa più come pagina web: Safari ignorava la misura 62×29 e mandava un A4 alla stampante predefinita con intestazioni. Ora esce un PDF della misura esatta (`utils/pdfEtichetta.js`, vettoriale, senza librerie) che si apre in una scheda: Stampa → Brother; funziona anche da iPad via AirPrint. Dopo «Emetti» si apre la card con «🏷️ Etichetta QR». Sulla pagina `/regalo` del cliente, se il buono è valido, c'è «Prenota il tavolo»: widget TRGB con la nota «Gift card <codice>» già scritta, oppure TheFork (`locale.json → prenota_esterno`, `[locale:tregobbi]`) finché il widget TRGB è spento.

## 2026-10-25 — Gift card: etichetta QR sul buono `[mixed]`

Sistema 5.78, clienti 3.16, **mig 213**. Il buono stampato ha un riquadro per un'etichetta: dalla pagina Gift Card (🏷️ sulla riga, «Etichetta QR» nel dettaglio, e da sola dopo l'emissione) si stampa sulla Brother QL-820NWB un'etichetta 62×29 (DK-11209) con QR, codice e scadenza. Il QR non porta il codice (si indovina in sequenza) ma una chiave casuale (`clienti_giftcard.token_pubblico`, assegnata anche alle card già emesse) e apre `/regalo/<chiave>`: chi non è loggato vede cosa gli hanno regalato, se è valido e fino a quando, **mai l'importo**; un telefono loggato in TRGB vede la card completa con **Scarica** a due tocchi. Endpoint nuovi: `GET /public/regalo/{token}` (pubblico), `GET /clienti/giftcard/qr/{token}`, `GET /clienti/giftcard/{id}/etichetta`. `[locale:tregobbi]`: colori della pagina in `branding.json → giftcard` (bordeaux del buono). Il QR SVG è ora `components/QrSvg.jsx`, condiviso con le etichette vini. Doc: `modulo_clienti_crm.md` §16.6b.

## 2026-10-25 — Voci «qb» nella modifica ricetta `[core]`

Ricette 3.36, nessuna migrazione. Le ricette importate con voci «qb» (quanto basta: sale, pepe, olio a crudo) si modificano di nuovo dalla pagina: la tendina delle unità ha «qb (quanto basta)», anche per le righe nuove e nella pagina Nuova ricetta; con qb il campo quantità è vuoto e disattivato. Una riga con ingrediente ma senza quantità ora blocca il salvataggio con un messaggio invece di sparire in silenzio; un'unità fuori elenco (es. «porzione») resta visibile. Le voci qb restano elencate e negli allergeni e sono fuori dal food cost anche quando l'ingrediente non ha prezzo (non rendono più la ricetta incompleta); in scheda la loro riga costo è «—». Un solo riconoscimento di «qb» per import, validazione, costo e storico (`app/services/ricette_qb.py`). File: `VoceQuantita.jsx` (nuovo), `RicetteModifica.jsx`, `RicetteNuova.jsx`, `ricette_qb.py` (nuovo), `foodcost_recipes_router.py`, `foodcost_history_service.py`.

## 2026-10-25 — Food cost dei piatti del pranzo `[core]`

Sistema 5.77, ricette 3.35, pranzo 1.10, **mig 212**. I piatti del pranzo di lavoro non hanno un prezzo loro (si paga il Menù Business) e il loro food cost era «n/d». Ora in Impostazioni → Menu Pranzo c'è «Valore vendita piatto (food cost)», default 10 €: il food cost di un piatto del pranzo senza prezzo suo si calcola su quel valore. Se il piatto ha un prezzo suo (es. sta anche in carta) vince quello, e la scheda mostra in più il food cost «pranzo». Ovunque compare il valore del pranzo c'è l'etichetta «PRANZO» (archivio, dashboard Food Cost, scheda ricetta); vale anche per lo storico del food cost, il widget Home («senza prezzo») e il connettore. Il prezzo della ricetta non viene toccato. File: `foodcost_prezzo_service.py` (nuovo), mig 212, `pranzo_repository.py`, `pranzo_router.py`, `foodcost_recipes_router.py`, `foodcost_history_service.py`, `dashboard_router.py`, `connettore/server.py`, `PrezzoVendita.jsx` (nuovo), `PranzoSettingsPanel.jsx`, `RicetteArchivio/Dashboard/Dettaglio.jsx`.

## 2026-10-25 — Claude in cucina: ricette e ingredienti dal connettore `[core]`

Connettore MCP 1.7, ricette 3.34, nessuna migrazione. Otto strumenti nuovi per Claude, sopra le funzioni della pagina Ricette: cercare, leggere e completare ricette (`ricette_cerca`, `ricetta_leggi`, `ricetta_aggiorna`), importarne di nuove con anteprima e correzione degli abbinamenti (`ricetta_importa`, ferma i doppioni), cercare e completare gli ingredienti (`ingredienti_cerca`, `ingrediente_aggiorna`, `ingrediente_prezzo_aggiungi` col fornitore per nome, `ingrediente_unisci`). Valgono anche per le pagine: gli allergeni di un ingrediente ora arrivano a tutte le ricette che lo usano e ai piatti che usano quelle basi (prima restavano vecchi); le ricette con voci «qb» si salvano di nuovo dalla modifica; l'elenco ricette dice quante voci ha ogni ricetta. `VERSION` riallineato a 5.76.

## 2026-10-24 — Menu pranzo pubblico per il sito `[core]`

Pranzo 1.9, nessuna migrazione. Nuovo `GET /pranzo/public/settimana/` (pubblico, senza login): il menu pranzo della settimana corrente con testata, prezzi del Menù Business, note di servizio e piatti per categoria, nello stesso ordine del PDF. Serve alla sezione «Pranzo» di `tregobbi.it/menu/`, la pagina del QR, che lo legge dal browser del cliente: il menu salvato in TRGB compare sul sito senza PDF e senza rilanciare il build. CORS `*` solo su questo endpoint (dato pubblico, niente credenziali), cache 5 minuti, sempre 200 (`disponibile:false` senza menu). Non escono recipe_id, note interne delle righe, autore, food cost. Il vecchio `/privata/pranzo.pdf` resta aggiornabile col bottone «Pubblica sul sito» ma il QR non ci punta più.

## 2026-10-23 — Riconciliazione: stipendi, affitti e rate pagati in più bonifici `[core]`

Flussi di Cassa 1.23, sistema 5.76, **mig 211**. Un'uscita senza fattura (stipendio, affitto, rata, spesa fissa) pagata in parte da un bonifico ora accetta il secondo: prima la Riconciliazione rispondeva «Uscita già collegata o non trovata» (limite noto, `modulo_banca.md` §6.5). Ogni bonifico tiene la sua quota in `banca_uscite_link`; l'uscita resta «parziale» finché la somma non arriva al totale, poi è pagata. Scollegando un bonifico successivo l'uscita torna parziale con quel che resta; il primo si stacca solo dopo gli altri. Suggerimenti e ricerca mostrano le uscite parziali con l'importo ancora scoperto, così il secondo bonifico le trova. Caso d'origine: stipendio di gennaio di E. Beretta, 3.339,46 € in due bonifici da 1.669,73 € (17/02 e 22/10). File: `banca_router.py`, `controllo_gestione_router.py` (scollega / paga in contanti o carta tolgono le tranche), mig 211, `versions.jsx`, `modulo_banca.md` §6.5.

## 2026-10-23 — Visite del sito in TRGB `[core]`

Sistema 5.75, statistiche 1.3, **mig 210**, modulo nuovo **sito**. Il sito (www.tregobbi.it) manda a TRGB una «vista» per ogni pagina aperta e un «clic» sui contatti segnati (`data-obiettivo`: Prenota, telefono, WhatsApp, email, PDF menu e vini, mappa) con `POST /public/sito/evento` (pubblico, risponde sempre 204). Niente cookie, niente IP né browser salvati: servono solo al momento per scartare i bot, limitare gli invii e contare i visitatori del giorno con un codice che cambia ogni giorno. Domini ammessi e pagine escluse (`/nuovo/`) in `locale.json` › `sito`. Nuova linguetta **Statistiche › Sito** (solo admin): viste al giorno contro il periodo prima, pagine, lingue, provenienze, mobile/desktop, clic per obiettivo e i clic su Prenota accanto alle prenotazioni fatte dal sito (widget TheFork e widget TRGB). Gli eventi grezzi restano 13 mesi, i totali per giorno per sempre. Strumento MCP `visite_sito_riepilogo` (sola lettura). Snippet per il sito: `docs/snippet/sito_visite.js` (con `?nonconto=1` per escludere il proprio browser). Doc: `modulo_sito.md`.

## 2026-10-23 — Prezzi a pezzo dalle fatture `[core]`

Ricette/food cost: le unità «a pezzo» come le scrivono i fornitori — PEZZI (Milesi), N., NR, NUM., PCS, EA, CAD — valgono come «pz» (`UNIT_TO_BASE` e famiglia pz in `foodcost_recipes_router.py`). Prima un prezzo a pezzo verso un ingrediente a pezzi veniva scartato e la riga restava da abbinare (basilico, insalatine, lamponi, erbe di Milesi). CF e CT restano fuori: lì serve il fattore della confezione. Lo stesso giorno, via API: fornitori, ingredienti e prezzi collegati dalle fatture (vedi sessione.md).

## 2026-10-23 — Linea cucina: dagli esiti al lavoro `[core]`

Sistema 5.74, cucinaScorte 1.12, **mig 209**. Quello che si segna nelle checklist di linea diventa lavoro. Rosso («manca la merce») o scorta confermata sotto il minimo: se è una preparazione nasce il task «Produrre: Crema di zucca · quantità» con il link alla ricetta (rosso = urgente, con avviso nel campanello a chef e sous chef); se è un componente comprato entra nella Spesa come «proposta dalla linea · da confermare», col fornitore (il preferito dell'ingrediente se l'hai segnato con ☆ nella pagina prezzi, altrimenti l'ultimo da cui hai comprato) e quanto manca, e diventa da ordinare quando la confermano Marco, lo chef o il sous chef («Confermo, da ordinare» / «Non serve»). Il giallo non crea niente, salvo se la checklist scade ancora gialla («Rifornire la linea»). Un task resta finché non è risolto (torna a oggi se è di ieri) e si chiude da solo quando la scorta torna sopra il minimo o la linea torna verde; un esito agisce una volta sola, quindi un task chiuso a mano non rinasce.

## 2026-10-23 — Linea cucina: il semaforo come lo usa la cucina `[core]`

Tasks 1.9, cucinaScorte 1.11, sistema 5.73, **mig 208**. Davanti al frigo: **verde** = a posto (voce fatta, e il numero è la dotazione piena); **giallo** = vado a prendere e controllare, la voce resta aperta con «da riprendere» e ci si torna per chiuderla in verde; **rosso** = non ho la merce, la voce resta segnata «manca merce». Con giallo e rosso si dice quante ce ne sono in linea e il gestionale mostra quante ne mancano («ne hai 2, mancano 4»). La dotazione come numero (`cucina_linea_elementi.linea_qta_num`) è stata ricavata dal testo dove era una cosa sola («6 scongelate» → 6); per gli altri si mette nella scheda Linea («dotazione n°»), vuoto = non si conta. Una dotazione con «+» («1 sifone pronto + 1 busta scongelata», «GN 1/9 + 1 pentolino») diventa una voce per pezzo, ognuna col suo semaforo e il suo numero; dentro il piatto le voci dello stesso articolo stanno sotto il suo nome (Crema di zucca › 1 sifone pronto, 1 busta scongelata, scorta gelo). Barrare il piatto segna tutte le sue voci di linea in verde e conferma le scorte col numero proposto quando il dato è affidabile; le scorte senza dato affidabile restano da contare. Lo stato lo decide il server dal colore. In prova da oggi solo la linea antipasti «dal menu» (Pranzo e Sera), accesa insieme alle vecchie a mano.

## 2026-10-22 — Linea cucina: le checklist di linea si scrivono dal menu `[core]`

Sistema 5.72, cucinaScorte 1.10, tasks 1.8, **mig 207**. Le checklist «Linea Antipasti/Primi/Secondi/Contorni · Pranzo/Sera» le scrive il gestionale: piatti della carta in corso → ricette → articoli che hanno una riga di linea nella partita. Ogni articolo ha la sua voce sotto ogni piatto che lo usa (spunta condivisa), più una voce di scorta frigo e/o gelo per partita; le righe segnate «in Generale» e le voci extra stanno nel gruppo Generale. Se cambia un piatto o una riga di linea, la checklist cambia da sola; le voci che escono restano solo nello storico. Nella Cucina iPhone › Oggi la voce di linea si segna col semaforo (verde, giallo = quasi finito, rosso = finito) e la scorta si conferma col numero proposto da Frigoriferi e scorte o si conta ripiano per ripiano: la conferma scrive anche nel frigo (rettifica, con utente e ora). La prima volta che un articolo non è in nessun frigo si sceglie dove sta. Le checklist nuove nascono spente; quando Marco dà l'ok si accendono e le vecchie a mano si spengono (`POST /cucina/scorte/linea/attiva`). Nel TemplateEditor le voci delle checklist «dal menu» sono in sola lettura. Dati, 2026-10-22: travaso dei parametri di primi, secondi e contorni (27 articoli nuovi, 21 esistenti collegati, alcuni rinominati); 23 articoli in linea con un minimo passati a regime CONTA. Spec `spec_linea_cucina.md` §5.

## 2026-10-22 — Preventivi: copia a prenotazioni@ e avviso ai gruppi all'invio `[core]`

Clienti 3.15, sistema 5.71, mig 206. Quando un preventivo parte verso il cliente (email o WhatsApp) arriva una copia col PDF a **prenotazioni@tregobbi.it** (l'indirizzo si cambia in Clienti › Impostazioni › Luoghi preventivi; vuoto = nessuna copia) e, chiuso il pannello d'invio, si apre il messaggio «📨 Preventivo inviato» per i gruppi WhatsApp di sala e cucina (giorno, ora, cliente, persone, menù proposti col prezzo, «in attesa di conferma»), da condividere come quello della conferma.

## 2026-10-20 — Q nel browser `[core]`

Login 2.3. Claude può lavorare nelle pagine del gestionale come **Q**: chiede al connettore un link d'accesso (strumento `accesso_browser`, solo superadmin), valido due minuti e una volta sola, e lo apre nel browser. Si entra come «Q», superadmin, senza PIN nella sezione Dipendenti; la sessione dura 8 ore e non si allunga. Nessuna password: niente passa in chat. Q non compare fra i profili del login e non si può creare come utente. Doc: `connettore_mcp.md` §3.

## 2026-10-20 — Prenotazioni dal sito su prenota.tregobbi.it `[core]`

Prenotazioni 2.21. I clienti prenotano su un indirizzo tutto loro, **prenota.tregobbi.it**: lì c'è solo la pagina di prenotazione, mai la schermata di accesso al gestionale, e il server risponde solo alle richieste della prenotazione (tutto il resto «non trovato»), quindi l'indirizzo del gestionale non compare da nessuna parte. È anche l'unico indirizzo che il sito può mostrare dentro le sue pagine; app.tregobbi.it resta chiuso. Configurazione nginx in `deploy/sites/prenota.tregobbi.it/`, passi in deploy.md.

## 2026-10-20 — Prenotazioni dal sito `[core]`

Prenotazioni 2.20, sistema 5.70, mig 205. Nuova pagina pubblica **/prenota** (italiano e inglese), da linkare col bottone «Prenota» del sito o da incollare dentro il sito (codice in Impostazioni › Dal sito). Il cliente sceglie persone, giorno (il calendario mostra solo i giorni liberi; chiusi e pieni non si scelgono) e orario (le fasce aperte online e non piene, tenendo conto di TheFork e della capienza), poi lascia nome, telefono, email, allergie e note. Fino a 6 persone la prenotazione è confermata subito; da 7 a 35 arriva nel Planning come «NUOVA» da accettare o rifiutare; oltre si chiede di telefonare. Il cliente riceve le email (conferma, richiesta, accettata o rifiutata, promemoria il giorno prima, annullamento) con il link per annullare da solo. Sala e admin ricevono un avviso per ogni prenotazione, richiesta e annullamento; nel Planning le prenotazioni dal sito hanno l'icona 🏠. Il cliente viene riconosciuto dal telefono o dall'email. Finché le prenotazioni dal sito sono spente in Impostazioni la pagina dice «non attive», ma chi è entrato nel gestionale come admin la vede in anteprima e può provarla.

## 2026-10-20 — Prenotazioni: nome col solo cognome `[core]`

Prenotazioni 2.19. Nel Planning alcune prenotazioni TheFork comparivano come «—» anche se avevano un nome: il cliente aveva solo il cognome (TheFork Manager spesso salva «Agazzi», «Locatelli» senza nome) e la riga si costruiva partendo dal nome. Ora basta il cognome o il solo nome; lato server un nome vuoto del cliente non copre più quello della prenotazione (`NULLIF` nel planning, nella mappa e nei doppioni).

## 2026-10-20 — Preventivo confermato: prenotazione col menù + avvisi a sala e cucina `[core]`

Sistema 5.69, clienti 3.14, prenotazioni 2.18, **mig 204** (`clienti_prenotazioni.menu_evento`, `preventivo_id`). Nella scheda preventivo «→ Confermato» ora: salva; se ci sono più menù chiede quale ha scelto il cliente; scrive il menù scelto (nome, prezzo vino escluso/incluso, portate) sulla prenotazione — quella da cui è nato il preventivo, oppure quella del cliente in quel giorno (anche TheFork), oppure ne crea una — e porta il preventivo a «prenotato»; manda l'avviso nel campanello a sala, sommelier e brigata di cucina; apre il messaggio pronto per i gruppi WhatsApp di sala e cucina (modificabile; dall'iPad «Condividi» e si spuntano i due gruppi insieme). Se coperti od ora della prenotazione non tornano col preventivo, lo segnala. «📣 Avvisa sala e cucina» rilancia tutto. Nel Planning 🍽️ sulla riga e il menù in verde nella riga aperta. Ponte tra i due moduli nel servizio platform `evento_confermato_service.py`. Provato su copia del DB con Locatelli: trovata la prenotazione TheFork del 24/10, menù Quadri scritto, preventivo «prenotato».

## 2026-10-20 — Preventivo da una prenotazione `[core]`

Clienti 3.13, prenotazioni 2.17, nessuna migrazione (la colonna `clienti_preventivi.prenotazione_id` c'era già, mai scritta). Nel Planning, aprendo una prenotazione, c'è **«📋 Preventivo»**: apre il preventivo nuovo già impostato con cliente (o un cliente nuovo coi dati dell'ospite se la prenotazione non è collegata all'anagrafica), titolo («Cena Locatelli — 24/10», o l'occasione), data, ora, coperti e nelle note interne allergie e note della prenotazione; il preventivo resta collegato alla prenotazione e in scheda c'è «📅 Nato dalla prenotazione… — apri il Planning». Se quella prenotazione ha già un preventivo, il tasto apre quello. Il tasto lo vede solo chi vede Gestione Clienti › Preventivi ed è admin/superadmin (creare preventivi è admin lato backend).

## 2026-10-20 — Preventivi: WhatsApp in due passi `[core]`

Clienti 3.12, nessuna migrazione. Provando dall'iPad col WhatsApp dell'osteria, la condivisione «PDF + testo» faceva scegliere solo tra le chat esistenti: il numero di un cliente nuovo non c'era, e il testo non partiva col PDF. Ora nel pannello «📨 Invia al cliente» › WhatsApp: **1 · Apri la chat di {numero} col messaggio** (wa.me, si preme invia in WhatsApp) e poi **2 · Allega il PDF** (condivisione del solo PDF: la chat del cliente è la prima delle recenti; sul Mac «Scarica il PDF» da trascinare). Il messaggio resta modificabile sopra i due tasti.

## 2026-10-20 — I miei turni: calendario sul telefono `[core]`

Dipendenti 2.41, mig 203, sistema 5.68. In «I miei turni» il bottone «📅 Calendario» apre un pannello: iPhone (abbonamento `webcal://`, si aggiorna da solo), Android (Google Calendar «aggiungi da URL», aggiorna con qualche ora di ritardo), «Scarica file .ics» (fotografia, non si aggiorna), «Copia link», «Cambia link». Il feed `GET /turni/calendario/{token}.ics` è pubblico con token segreto per dipendente (tabella `dipendenti_calendario_feed`); contiene turni confermati e opzionali («da confermare») e ferie/permessi, non la malattia. Finestra 30 giorni indietro / 90 avanti (`dipendenti_settings`). Nuovo helper platform `locale_info()` / `locale_timezone()` in `app/utils/locale_data.py`. Provato su copia del DB (69 eventi, orari giusti in UTC).

## 2026-10-20 — Dipendenti → «Area personale» per i ruoli non admin/contabile `[core]`

Dipendenti 2.40, nessuna migrazione. Il titolo del modulo dipende dal ruolo (`titleStaff` + `menuTitle()`/`menuFor()` in `modulesMenu.js`): Home, menu, nav di sezione e blocco PIN. Route invariate.

## 2026-10-20 — Linea cucina, fase L1: parametri di linea su articoli e ricette `[core]`

cucinaScorte 1.9, mig 202, sistema 5.67. Primo pezzo del nuovo sistema «dal menu alla checklist agli ordini» ([spec_linea_cucina.md](spec_linea_cucina.md)). Gli articoli di Frigoriferi e scorte possono essere collegati alla ricetta che sono, e hanno minimo frigo, minimo gelo e quantità da produrre/ordinare. Nuova dotazione «in linea» per partita (stesso articolo in due linee con dotazioni diverse) e voci di linea che non sono articoli. Nella ricetta, nuova scheda «Linea»: l'articolo della ricetta e quelli dei suoi elementi, con giacenze frigo/gelo lette da Scorte e «Crea articolo» dove manca. Nessun travaso dei dati delle checklist attuali (rinviato). Provato su copia del DB.

## 2026-10-20 — Vini: tolta la pagina «Sommelier» `[core]`
Marco: la vista sommelier (`/vini/carta-staff`, `CartaStaff.jsx` v2.0) non è usata e non le abbiamo dato il senso giusto. Tolta tab in `ViniNav`, voce in `modulesMenu.js`, bottone «🥂 Vista sommelier» in `CartaVini.jsx`; la route redirige a `/vini/carta/vini`. `CartaStaff.jsx` resta su disco non importato (eliminazione in R7); endpoint `GET /vini/magazzino/carta-staff/` lasciato, senza chiamanti FE. Vini 4.0 → 4.1, nessuna migrazione.

## 2026-10-19 — Checklist: voci collegate alle ricette, spunta condivisa `[core]`

Task Manager 1.7, mig 201, sistema 5.66. Ogni voce di checklist può avere una «Ricetta collegata» (campo nell'editor dei template). Se due checklist dello stesso giorno e servizio hanno voci con la stessa ricetta (gremolada di ossobuco e rognone, taragna di antipasti e contorni), spuntarne una spunta anche l'altra; togliere la spunta la toglie da entrambe. Dalla voce 📖 apre la scheda ricetta. Il nome arriva da un servizio platform di sola lettura (`ricette_lookup`). Provato su copia del DB. Create da UI 25 ricette base del menu Autunno 2026 (bozze, `is_base`, resa segnaposto 1).

---

## 2026-10-19 — Conti del servizio: walk-in senza nome + prenotazioni mai segnate arrivate `[core]`

Corrispettivi 4.11, nessuna migrazione. Alla Chiusura turno › 🧾 Conti del servizio: (1) un conto abbinato a un walk-in di TheFork senza nome ha il bottone «🚶 Walk-in, senza nome» — resta collegato alla prenotazione, nessun cliente, esce da «senza nome»; (2) nel «Scegli» compare «Mai segnate arrivate» con le prenotazioni RECORDED del turno: collegandone una la prenotazione diventa «andati» (LEFT); in fondo, «Prenotazioni senza conto» le mostra con «mai segnata arrivata». L'abbinamento automatico resta solo sulle prenotazioni arrivate/sedute. Caso reale: cena 19/10, Bellistrì (tav 2) non segnata seduta, conto finito su Tavolo 00. File: `app/services/abbinamento_conti_service.py`, `frontend/src/components/cassa/ContiServizio.jsx`.

## 2026-10-19 — Preventivi: messaggio WhatsApp asciutto e modificabile `[core]`

Clienti 3.11, nessuna migrazione. Anche su WhatsApp il messaggio è quello corto dell'email: saluto, evento, menù col prezzo a persona, «nel PDF allegato trovate le portate e tutti i dettagli», firma (`preventivi_service.messaggio_breve`, `GET /preventivi/{id}/testo` di default `tipo=breve`). Nel pannello «📨 Invia al cliente» il messaggio WhatsApp è un campo modificabile, con «↺ Testo proposto» per tornare a quello generato; condivisione e chat usano il testo modificato.

## 2026-10-19 — Preventivi: messaggio WhatsApp senza mini-markup + email corta `[core]`

Clienti 3.10, nessuna migrazione. Il testo per WhatsApp ed email riportava le condizioni così come scritte (`# DOLCI`, `@dolci_carta | …`, `== 25 | …`, `**…**`). Ora vengono tradotte (`preventivi_pdf.testo_da_markup`): titoli in grassetto, voci a punto elenco, i dolci della carta con la spiegazione di quelli indicati, prezzo «25 € menù bambini». Trovato provando l'invio email del preventivo di prova PRE-2026-007. **Email più corta:** il testo proposto ora è saluto, una riga sull'evento, l'elenco dei menù col prezzo a persona e «nel PDF allegato trovate le portate e tutti i dettagli»; oggetto «Proposta menù — sabato 24 ottobre · Osteria Tre Gobbi» (niente più numero e titolo interno).

## 2026-10-19 — Preventivi: PDF nello stile del menù gruppi `[mixed]`

Clienti 3.10, nessuna migrazione. Il PDF del preventivo (quello che va al cliente, anche su WhatsApp ed email) ricalca il menù gruppi stampato: A5, Bodoni Moda + Courier Prime, copertina col logo e «Proposta menù per {cliente}», una pagina per menù col prezzo a persona in fondo (50/55 vino escluso/incluso), pagina «Extra» solo se ci sono, pagine «Dolci» (presi in automatico dalla carta in corso con `@dolci_carta`, servizio platform `carta_in_corso_service`), «Menù bambini» e «Note» scritte nelle condizioni con un mini-markup (`# TITOLO`, `## VOCE`, `== 25 | nota`, `**grassetto**`), retro col logo. Il vecchio foglio A4 resta con `?stile=scheda`. Niente riepilogo né totale, né nel PDF né nel messaggio WhatsApp/email: il totale resta solo in scheda. Il testo per WhatsApp ora toglie «Menù gruppi» dal nome («Opzione A — Quadri»). `[core]`: `preventivi_pdf.py`, template, font OFL in `static/fonts/` (Bodoni Moda; Courier Prime che serviva già al PDF del pranzo e ora c'è davvero). `[locale:tregobbi]`: `locali/tregobbi/assets/pdf/logo.svg`. Doc: `modulo_preventivi.md` §8.

## 2026-10-19 — Preventivi: «📨 Invia al cliente» su WhatsApp (testo + PDF) e via email `[core]`

Clienti 3.9, sistema 5.65, **mig 200** (`clienti_preventivi_invii`). Nella scheda preventivo «📨 Invia al cliente» salva e apre un pannello con due strade. **WhatsApp:** «📤 Condividi PDF + testo» allega il PDF vero col testo completo (iPhone/iPad: si sceglie la chat del cliente; il testo è anche copiato, se WA tiene solo il PDF); dove la condivisione non c'è (Mac) «💬 Apri chat col testo» + «📥 Scarica PDF» da trascinare. **Email:** dalla casella del locale (M.D) col PDF allegato; destinatario, oggetto e testo proposti e modificabili; avviso se la casella non è configurata. Ogni invio va nel **registro** (canale, a chi, quando, chi, esito, anche le email non partite) mostrato nel pannello; il primo invio riuscito porta **bozza → inviato**. Generazione PDF spostata nel service (`preventivi_service.genera_pdf`), endpoint PDF invariato. Chiude CL.4. Doc: `modulo_preventivi.md` §8.1.

## 2026-10-19 — Lista clienti rifatta (redesign, bozzetto A) + scontrino per tipo + archivio prenotazioni in Prenotazioni `[core]`

Clienti 3.8, prenotazioni 2.16, nessuna migrazione. Secondo passo del redesign ([`redesign_clienti_prenotazioni.md`](redesign_clienti_prenotazioni.md)). La lista clienti ha una ricerca grande in alto, i filtri rapidi a bottoni con i numeri (Tutti, Abituali, VIP, Nuovi, In calo, Persi) e «Altri filtri» chiusi (rank, etichetta, ordine, con email/telefono, inattivi). Le righe sono compatte (nome, visite, ultima volta); su iPad e Mac il tocco apre la scheda a destra senza lasciare la lista, su iPhone apre la scheda. Copia email/telefoni, CSV e WhatsApp uno per uno stanno in «Esporta e contatta». Nascoste le voci senza nome (`GET /clienti/?con_nome=true`). Clienti si apre sulla lista; nel menu «Anagrafica» diventa «Clienti» e «Dashboard» diventa «Statistiche». Il rank (Gold, Silver, Bronze) e la frequenza (abituale, in calo, perso…) sono pillole colorate, con un filo del colore del rank a sinistra; toccando «Cliente», «Visite» o «Ultima» si ordina (di nuovo = verso opposto). **Scheda cliente:** lo scontrino di ogni visita è diviso in *Mangiato* (degustazione, antipasti, primi, secondi, contorni, dolci) e *Bevuto* (vini, birre, amari e distillati, acqua bibite e caffè), riga per riga con quantità e prezzo e il totale di ogni parte; il codice di cantina davanti ai vini sparisce. «Prende di solito» mostra i piatti per tipo (i 3 più presi per tipo) e il bere (bottiglie prima dei calici). **Archivio prenotazioni** spostato da Clienti a **Prenotazioni › Archivio** (prenotazioni 2.16, API `GET /prenotazioni/archivio/`); il vecchio indirizzo `/clienti/prenotazioni` rimanda lì. **Scheda › Altro uniformata:** ogni parte (Anagrafica, Preferenze e allergie, Etichette, Spesa e piatti, Recensioni, Doppioni) è una card bianca col titolo come «Da sapere in sala»; tutti i campi hanno la stessa etichetta piccola in grassetto (non più maiuscolo) e i vuoti in grigio chiaro; anagrafica in tre blocchi (chi è, contatti, indirizzo su una riga), lingua e paese in italiano, date TheFork leggibili; VIP/Newsletter/Attivo e le etichette sono pillole (attiva = verde pieno con ✓, da aggiungere = «+»); Spesa e piatti senza l'elenco visite doppione (sta in «Visite»). **Linguette della scheda** spostate subito sotto Chiama/WhatsApp/Prenota e rinominate: **Anagrafica** (si apre qui: «Da sapere in sala», dati, preferenze e allergie, etichette, doppioni), **Visite**, **Acquisti** («Prende di solito» + spesa e piatti), **Preventivi**, **Note**, **Recensioni** (TheFork).

## 2026-10-19 — Login: il tastierino usa la lunghezza vera del PIN `[core]`

Platform/auth, nessuna migrazione. Il tastierino di login decideva le cifre dal ruolo (admin/contabile 6, altri 4) e inviava da solo alla 4ª cifra: un dipendente con PIN a 6 cifre non riusciva più a entrare. Ora `users.json` salva `pin_len` (la lunghezza, non il PIN) al cambio PIN, alla creazione utente e a ogni login riuscito; `/auth/tiles` la espone e il tastierino mostra quei pallini. Se non è ancora nota (utenti vecchi) stima dal ruolo **senza invio automatico**: si arriva fino a 6 cifre e si conferma col tasto verde. Stessa cosa nel blocco PIN di sezione (`SezionePinGate`, lunghezza salvata al login). **Fix sicurezza:** `PUT /auth/users/{u}/password` usava `is_admin` (la funzione, sempre vera) invece di `is_admin_user` → per i non-admin il PIN attuale non veniva mai verificato; ora sì.

## 2026-10-19 — Scheda cliente rifatta (redesign, bozzetto A) `[core]`

Clienti 3.7, prenotazioni 2.15, nessuna migrazione. Primo passo del redesign di Clienti e Prenotazioni ([`redesign_clienti_prenotazioni.md`](redesign_clienti_prenotazioni.md)). La scheda cliente ha una fascia verde petrolio con iniziali, nome e tre numeri (visite, spesa media, ultima volta); sotto, tre bottoni grandi **Chiama**, **WhatsApp**, **Prenota** (apre il form prenotazione col cliente già scelto); poi **«Da sapere in sala»**: allergie (in rosso se ci sono), prossima prenotazione, piatti e vino che prende, preferenze, ultima nota. Quattro linguette che stanno su iPhone: **Visite** (linea del tempo con prenotazione e conto insieme, piatti compresi), Note, Preventivi, **Altro** (anagrafica, preferenze, etichette, spesa e piatti, recensioni, unione doppioni). Fix: «ultima visita» non conta più le prenotazioni future; i piatti preferiti non mostrano più le righe «no_name» della cassa.

## 2026-10-18 — Scheda cliente: «Cosa ha mangiato» `[core]`

Clienti 3.6, nessuna migrazione. Nella scheda cliente nuova scheda **«Cosa ha mangiato»**: visite con conto, spesa totale, media a visita e a coperto, dal-al; **piatti che prende** (quante volte) e **da bere** (per spesa, così i vini vengono prima dell'acqua); ogni visita si apre con i piatti e gli importi. Legge i conti di cassa collegati al cliente o alle sue prenotazioni (`GET /clienti/{id}/consumi`, servizio platform). Le proposte non confermate valgono ma sono segnate «da confermare». L'unione di due clienti sposta anche i conti. Storico da settembre 2024 (scaricato il 18/10).

## 2026-10-18 — Conti iPratico Cloud riga per riga + abbinamento ai clienti alla Chiusura turno `[core]`

Corrispettivi 4.10, sistema 5.64, nessuna migrazione numerata (DB nuovo `cassa_conti.sqlite3` creato al boot). TRGB scarica dalla cassa iPratico i **conti chiusi**: tavolo, sala, coperti, ora di apertura e chiusura, totale, pagamenti e ogni riga (piatto, categoria, portata, prezzo, invio in cucina). I conti alla romana diventano un conto solo con tutti i piatti. Scarico ogni notte (default 05:30, ultimi 2 giorni) e storico a richiesta (iPratico lo ha da settembre 2024). Pagina **Impostazioni Vendite › 🧾 iPratico Cloud** (solo admin): stato, «Prova l'accesso», «Scarica» un periodo con avanzamento, ultimi scarichi, controllo dei conti di un giorno. Legge l'API interna del back office iPratico (non ufficiale): credenziali solo nel `.env`. **Abbinamento ai clienti alla Chiusura turno:** nuova card «🧾 Conti del servizio» (sala, sommelier, admin): scarica i conti del turno appena finito e li collega da sola alle prenotazioni per tavolo, ora e coperti (anche tavoli uniti e conti alla romana). Chi chiude vede solo cosa resta: ❓ proposte da confermare con un tocco, 👤 conti senza prenotazione («Chi era?»: prenotazione libera, cliente cercato, nuovo cliente, di passaggio), walk-in senza nome. Facoltativa, non blocca il salvataggio; quello che resta si sistema da Impostazioni › iPratico Cloud, dove ci sono anche i tavoli della cassa (alias) e la tolleranza sull'ora. Provato sui dati veri di sabato 17/10: 15 conti su 23 abbinati da soli, 4 proposte, 3 walk-in, 1 al banco (K.15). Doc: [`analisi_ipratico_cloud.md`](analisi_ipratico_cloud.md), `modulo_vendite.md` §12.

## 2026-10-18 — Connettore MCP: incassi `[core]`

Connettore 1.4, nessuna migrazione. Strumento `incassi_riepilogo` (sola lettura, admin e contabile): ieri con la variazione % sulla media dello stesso giorno della settimana (come la Home), mese in corso dal 1° a ieri con la variazione % sugli stessi giorni dell'anno prima. Lo usa la pagina di Q (q.carminati.org) nel brief dell'osteria.

## 2026-10-18 — Task Manager: Registro attività `[core]`

Tasks 1.6, nessuna migrazione. Nuova pagina «👥 **Registro attività**» (Task Manager › Registro, `/tasks/registro`) per vedere chi ha fatto cosa e quando: in alto una scheda per persona (quante voci, checklist e task, dalle-alle; tocco = filtra), sotto l'elenco per giorno con ora, persona, voce, esito e valore (temperature fuori soglia in rosso). In «Tutto» le voci della stessa checklist spuntate dalla stessa persona diventano un blocco («17 voci di Linea Antipasti · Sera, alle 19:17») che si apre; «Voci», «Checklist chiuse» e «Task» filtrano. Periodo: oggi, ieri, 7 o 30 giorni o date a scelta (max 92). Legge `completato_da`/`completato_at` che TRGB salvava già. Ruoli come il Report HACCP: admin, chef, sous_chef.

## 2026-10-19 — Dipendenti: «Le mie buste paga» nella nav della sezione `[core]`

Dipendenti 2.39, nessuna migrazione. Entrando in Dipendenti un dipendente vedeva solo il tab «Turni»: le sue buste paga erano raggiungibili solo da «I miei turni». Ora la nav della sezione ha per ogni ruolo i tab «🗓️ I miei turni» e «📄 Le mie buste paga», e la pagina delle buste paga ha la nav della sezione in testa. Gli altri tab restano filtrati per ruolo come prima.

## 2026-10-18 — Dipendenti protetta dal PIN `[core]`

Dipendenti 2.38, sistema 5.63, mig 199. Sull'iPad del ristorante l'app resta loggata: ora chi entra nella sezione **Dipendenti** (tutte le pagine `/dipendenti/*`, e anche «Le mie buste paga») deve ridigitare il PIN dell'utente loggato. Dentro la sezione si naviga senza richiederlo; si richiude uscendo, ricaricando la pagina o dopo 5 minuti senza toccare lo schermo (Impostazioni › 🔒 Blocco PIN, 0 = solo uscendo). Il PIN lo controlla il backend (`POST /auth/verifica-pin`, stesso blocco anti-tentativi del login, PIN errato = 403 così non butta fuori). Il tastierino del login è diventato un componente condiviso (`components/PinPad.jsx`), usato da login e blocco. «I miei turni» resta libero.

## 2026-10-18 — Le mie buste paga: archivio self-service + presa visione `[core]`

Dipendenti 2.37, sistema 5.62, mig 198. Nuova pagina «📄 **Le mie buste paga**» (`/mie-buste-paga`, bottone in «I miei turni» e nel widget turni di Home Cucina): il dipendente collegato al proprio utente vede le SUE buste per anno, con il netto, e scarica il PDF. Il backend risolve l'utente loggato sul suo `dipendente_id` (come `/turni/miei-turni`): le buste degli altri non si vedono né si scaricano (404). Al **primo** download del dipendente la busta si segna letta (`buste_paga.letta_il`, `letta_da`); in Dipendenti › Buste Paga ogni cedolino ha il chip «✓ letta» (data e ora nel tooltip) o «non letta». I download dell'admin non segnano nulla. Riallineato `VERSION` (era fermo a 5.57) con `sistema.version`.

## 2026-10-17 — Spalmatura per categoria anche sulle spese fisse `[core]`

controlloGestione 2.29, nessuna migrazione. Le regole 📆 di Impostazioni › Categorie valgono ora anche per le spese fisse non mensili (una tantum, trimestrali, annuali): ogni pagamento si divide in N quote dal suo mese, come le fatture. Esempio: spese condominiali a 12 mesi. Restano fuori le spese mensili, i prestiti, le rateizzazioni, gli stipendi e gli F24 paghe; la spalmatura messa a mano sulla spesa fissa vince sempre.

## 2026-10-17 — Recensioni TheFork in TRGB `[core]`

Prenotazioni 2.14, clienti 3.5, sistema 5.61, mig 197. Nuovo tab «⭐ **Recensioni**» in Prenotazioni (admin e sala): medie degli ultimi 30 e 90 giorni (globale, cibo, servizio, ambiente), filtri «da rispondere», «nuove», «voto basso», ricerca per nome o parola. Ogni recensione mostra voti, prezzo/attesa/rumore, il commento e la prenotazione collegata (ora, pax, tavolo); il nome apre la scheda cliente, che ora ha anche il tab «Recensioni». Gli admin rispondono da TRGB e la risposta va su TheFork (passa dalla loro moderazione; se ne vede lo stato). Le nuove arrivano da sole ogni ora; lo storico si scarica dalla pagina. Una recensione nuova sotto il voto impostato in Impostazioni (default 8/10) manda una notifica agli admin.

## 2026-10-16 — Prenotazioni: giorno di chiusura e permessi admin `[core]`

Prenotazioni 2.13, nessuna migrazione. In Impostazioni il giorno di chiusura mostrava «Martedì» per il mercoledì, e salvarlo dalla pagina avrebbe scritto giovedì: ora la select usa la stessa codifica del server (ed esiste davvero «Nessuno»). Il valore in uso era già giusto. Configurazione, Editor Tavoli, layout e combinazioni erano riservati agli admin solo nell'interfaccia: ora il server rifiuta (403) chi non è admin.

## 2026-10-16 — Mappa tavoli: tavoli dividibili `[core]`

Prenotazioni 2.12, sistema 5.60, mig 196. In Editor Tavoli un tavolo si segna «Dividibile in due» (all'osteria il 4 e il 10). Nella mappa serale, cliccandolo, oltre ad «Aggiungi» e «Blocca» c'è «✂️ **Dividi in due**»: per quel turno il tavolo diventa 10A e 10B, metà posti ciascuno, e si assegnano due prenotazioni. Cliccando una metà libera c'è «🔗 Riunisci», che funziona solo se le due metà sono libere. TheFork non ha questa funzione: è solo di TRGB.

## 2026-10-16 — Prenotazioni: fasce orarie del servizio, online anche su TheFork `[core]`

Prenotazioni 2.11, sistema 5.59, mig 195 (backend già andato col push della 2.10). Nel Planning, «🕒 **Fasce**» sull'intestazione di ogni turno (o clic sulla timeline) apre la copia di «Andamento per fascia oraria» di TheFork Manager, per quel giorno: interruttore per chiudere la fascia (anche al telefono), coperti arrivati / massimo, «🌐 **Disattiva online**» che chiude la fascia anche su TheFork, online arrivati / massimo, tasti per chiudere o riaprire l'online di tutto il turno, «🔍 Cosa vede il cliente su TheFork» e il registro di chi ha cambiato cosa. I default dei limiti per fascia stanno in Impostazioni. Nel form di nuova prenotazione gli orari chiusi sono barrati, quelli pieni in rosso, e compare un avviso se la fascia è chiusa o si supera il limite (non blocca). I limiti valgono in TRGB: l'API TheFork permette solo di aprire o chiudere l'online.

## 2026-10-16 — Mappa tavoli: aggiungi prenotazione e blocca tavolo `[core]`

Prenotazioni 2.10, sistema 5.58, mig 194. Nella mappa serale il clic su un tavolo libero apre il menu come in TheFork Manager: «➕ **Aggiungi una prenotazione**» apre il form col tavolo e il primo orario del turno già scelti; «🚫 **Blocca questo tavolo**» lo rende non disponibile per quel giorno e turno (motivo facoltativo). Il tavolo bloccato resta in grigio tratteggiato, non si assegna e nel form compare «BLOCCATO»; si sblocca dallo stesso menu. Possono bloccare sala, sommelier e admin. Il blocco vale solo in TRGB. Fix: i tab «Planning» e «Settimana» rimandavano alla Home (mancava la rotta senza data); ora aprono la giornata/settimana di oggi.
## 2026-10-16 — Connettore MCP: scadenze dipendenti, scadenziario, prenotazioni `[core]`

Connettore MCP 1.3 (mattone M.K), nessuna migrazione, nessuna rotta cambiata. Q e Claude da claude.ai possono ora: leggere, creare e correggere le **scadenze dei documenti dei dipendenti** (`scadenze_dipendenti_elenco`, `scadenza_dipendente_crea`, `scadenza_dipendente_aggiorna`; dipendente per id o per nome, errore se ambiguo; niente cancellazione); leggere lo **scadenziario** dei pagamenti (`scadenziario`: periodo con totali, scadute, da verificare, senza IBAN) e segnare pagata un'uscita come «Segna pagate» (`uscita_segna_pagata`); leggere le **prenotazioni** di un giorno o di un periodo (`prenotazioni_giorno`, `prenotazioni_periodo`) e crearne una come «+ Nuova» del Planning (`prenotazione_crea`, autore «Q» o «claude (utente)», non manda niente al cliente). Ogni gruppo esiste solo se il suo modulo è attivo, con i ruoli del suo router. Le descrizioni chiedono riepilogo e sì di Marco prima di creare o pagare. Doc: `connettore_mcp.md` §4.

---

## 2026-10-16 — Prenotazioni: risolvere il doppione TheFork / a mano `[core]`

Prenotazioni 2.9, nessuna migrazione. Unire due clienti non unisce le loro prenotazioni: nella riga aperta della prenotazione inserita a mano, sotto «⚠️ Possibile doppione», c'è il bottone «**Tieni quella TheFork, elimina questa**». Copia sulla prenotazione TheFork la nota staff (in coda), le allergie, il tavolo, il cliente, l'occasione e i seggioloni se lì mancano, poi elimina quella a mano (senza annullarla, così non conta come cancellazione del cliente).

---

## 2026-10-16 — Spalmatura di default per categoria `[core]`

Sistema 5.55, mig 191, fatture 3.3, controlloGestione 2.28. In Acquisti › Impostazioni › Categorie ogni categoria e sottocategoria ha un chip 📆 per dire «nel Conto Economico spalma su N mesi» (es. VINO → 3 mesi), valido per le fatture da un mese scelto in poi, così i mesi già chiusi non cambiano. La regola vale per riga: in una fattura Sogegross si spalma solo la parte di vino, il resto resta nel suo mese. La sottocategoria vince sulla categoria («1 mese» = non spalmare) e la spalmatura messa a mano sulla fattura vince sempre. Nel dettaglio fattura il gruppo di categoria interessato mostra «📆 N mesi».

## 2026-10-16 — F24 paghe nello Scadenzario `[core]`

Sistema 5.54, mig 190, controlloGestione 2.27, dipendenti 2.36. L'import «ELAB / F24» (Dipendenti › Buste paga) ora mette gli F24 paghe nello Scadenzario: una rata della spesa fissa «F24 paghe» per ogni pagina con saldo finale > 0, alla data stampata sul modello, col PDF apribile dalla riga (📄). Le pagine a saldo 0 sono compensazioni e non generano rate; un F24 tutto compensato lascia una rata da 0 € chiusa. Gli F24 non paghe (IVA, ravvedimenti, rate ADER) restano da inserire a mano in Spese Fisse. Il parser F24 legge debito e credito dalla colonna del modulo e il saldo finale dal riquadro EURO: prima alcuni crediti (1631, 1701) erano contati come debiti e i totali per sezione in Costi mensili erano sbagliati. Nel Conto Economico l'F24 paghe resta fuori dalla competenza (è già nel costo ELAB) e in cassa conta solo quando è pagato.

## 2026-10-16 — Prenotazioni: affidabilità del cliente e riconferma WhatsApp `[core]`

Prenotazioni 2.8, nessuna migrazione. Nel Planning, accanto al nome, il badge rosso «**N no-show**» se il cliente ne ha già fatti (nella riga aperta anche le cancellazioni). Nella riga aperta, «💬 **Riconferma su WhatsApp**» apre il messaggio del template «reminder» (Impostazioni → Template Messaggi) e segna la prenotazione come riconfermata (✓💬); l'intestazione del turno conta quelle «da riconfermare». La data nei messaggi WhatsApp ora è gg/mm/aaaa.

---

## 2026-10-16 — Piantina dei tavoli come TheFork Manager `[mixed]`

Prenotazioni 2.7, sistema 5.57, mig 193. Editor Tavoli e Mappa Tavoli hanno le **sale come schede** (Osteria, Dehor, Veranda), il tavolo a **rombo** e gli **elementi non prenotabili** (bancone, colonne, scale, fioriere) da aggiungere, spostare, colorare. Nuovo «**Importa piantina**» da file JSON: la piantina dell'osteria copiata da TheFork Manager (31 tavoli, 23 elementi) è in `locali/tregobbi/seeds/piantina_tavoli.json`; importata, disattiva i 3 tavoli di prova. I tavoli liberi sono verde salvia come in TheFork. Corretto anche l'Editor, che non riceveva posizione e misure dei tavoli.

---

## 2026-10-16 — Planning: scheda cliente aperta dentro la pagina `[core]`

Prenotazioni 2.6. Nel Planning il nome del cliente apre la scheda **dentro la pagina** (come fatture e vini), con «← Torna al planning»; si può modificare o unire un doppione e tornare al giorno senza perdere il posto. Al ritorno il planning si ricarica.

---

## 2026-10-16 — Clienti: la ricerca trova nome e cognome insieme `[core]`

Clienti 3.4, nessuna migrazione. La ricerca clienti (elenco, «Unisci con…») cercava la frase intera dentro un solo campo: «christina petersen» o «christina da» non trovavano niente. Ora ogni parola deve comparire in un campo qualsiasi (nome, cognome, email, telefono, note…).

---

## 2026-10-16 — TheFork: recupero automatico ogni 15 minuti `[core]`

Prenotazioni 2.6, nessuna migrazione. Oltre agli avvisi in tempo reale, ogni 15 minuti TRGB rilegge da TheFork le prenotazioni modificate ieri e oggi e corregge solo quelle diverse: un avviso perso mentre il backend si riavvia (TheFork non lo rimanda) si sistema da solo entro 15 minuti. Intervallo da `.env` (`THEFORK_RECUPERO_MINUTI`, default 15, 0 = spento). In Impostazioni → TheFork si vede l'ultimo giro: quante controllate e quante corrette.

---

## 2026-10-16 — Prenotazioni: bollino cliente, timeline della sala, doppioni TheFork / a mano `[core]`

Prenotazioni 2.5, sistema 5.56, mig 192. Idee prese da TheFork Manager:
- **Bollino cliente** accanto al nome nel Planning: «Prima visita», «Occasionale», «Frequente», contando le visite fatte prima di quel giorno. La soglia di «Frequente» (5) si cambia in Impostazioni → Capienza & Turni.
- **Timeline della sala** sopra ogni turno: per ogni orario, coperti in sala sul totale (con colore verde/arancio/rosso), tavoli e arrivi. Usa le durate medie di pranzo e cena.
- **Clienti TheFork collegati a quelli inseriti a mano**: se un cliente nuovo da TheFork ha lo stesso telefono o la stessa email di un solo cliente del CRM senza id TheFork, viene collegato a quello invece di crearne un doppione. I numeri esteri arrivati da TheFork non prendono più un «39» davanti.

Doppioni: Quando la stessa prenotazione è segnata a mano in TRGB e anche in TheFork Manager, il Planning mostra «DOPPIONE?» su tutte e due (stesso giorno e stesso telefono, email o nome). Se arriva dal webhook una prenotazione nuova che sembra già inserita a mano, gli admin ricevono una notifica. Niente viene unito o cancellato da solo.

---

## 2026-10-16 — TheFork: orario delle prenotazioni corretto `[core]`

Prenotazioni 2.4, nessuna migrazione. TheFork manda l'ora del pasto in UTC, non nell'ora del ristorante come dice la sua documentazione: la prima sincronizzazione (pasti dal 09 al 16/10) aveva salvato le prenotazioni 2 ore prima (19:30 → 17:30). Ora l'ora si converte sempre nel fuso del locale. Le prenotazioni già scritte si sistemano rilanciando «Recupera un periodo» sullo stesso intervallo.

---

## 2026-10-16 — Prenotazioni TheFork in tempo reale (webhook B2B API) `[core]`

Prenotazioni 2.3, sistema 5.53, mig 189. TheFork Manager avvisa TRGB a ogni prenotazione o cliente creato o modificato (`POST /prenotazioni/thefork/webhook?token=…`): TRGB rilegge i dettagli dall'API B2B e aggiorna agenda e CRM con le stesse regole dell'import Excel (clienti protetti, differenze in revisione, tag VIP) e gli stessi id, quindi nessun doppione con lo storico. Ogni avviso finisce in un registro (`prenotazioni_thefork_eventi`); se l'API non risponde o le credenziali non ci sono ancora, l'avviso resta in sospeso e si rielabora da **Impostazioni Prenotazioni → 🍴 TheFork**, dove ci sono anche «Prova connessione» e «Recupera un periodo». Token e credenziali solo nel `.env` del server; finché manca il token il webhook risponde 503. La logica di scrittura dell'import XLSX è passata in `app/services/clienti_thefork_service.py`, condivisa: import provato identico al precedente. Dettagli in `modulo_prenotazioni.md` §12.

## 2026-10-16 — Sicurezza: /uploads pubblico solo per le foto della carta `[core]`

Nessuna migrazione, nessun cambio di versione. Fino a oggi l'indirizzo `/uploads/…` del backend serviva **senza login** tutta la cartella degli upload: documenti dei dipendenti (nomi prevedibili `documenti_dipendenti/<id>/<AAAAMMGG>_<nome>`), export iPratico e, appena usati, CV dei candidati e allegati delle pratiche. Ora è pubblico solo `/uploads/menu_carta/` (foto dei piatti nella carta pubblica); il resto risponde 404 e si scarica solo dagli endpoint col login, che c'erano già (documenti e CV solo admin). Nessuna pagina del frontend usava link diretti, quindi niente cambia per chi usa il gestionale. Provato su copia dei dati: foto carta 200, documenti/CV/export/«..» 404, download documento da admin 200, senza login 401, da sala 403.

---

## 2026-10-16 — Dipendenti: sezione Candidati `[core]`

Dipendenti 2.35, sistema 5.52, mig 188. Nuovo tab **📝 Candidati** (solo admin) per i CV ricevuti: riquadri Nuovi / Da sentire / Colloquio / In prova che filtrano, ricerca anche per telefono, reparto, archivio di scartati e assunti. Su computer tabella e scheda a destra, su telefono card con «📞 Chiama» e «→ stato successivo». «📎 Carica CV» apre il nuovo candidato con il file già allegato. **Assumi → Anagrafica** crea il dipendente con i dati già noti e copia il CV nei suoi documenti. Un candidato fermo da più di 12 mesi ha il bollino «CV di 12 mesi»; nessuna cancellazione automatica, «Elimina» toglie record e file. Q e claude.ai vedono e scrivono i candidati dal connettore (`candidati_elenco`, `candidato_crea`, `candidato_aggiorna`). Script `scripts/importa_candidati_sb.py` per i 5 CV del second brain (prova a vuoto di default). Provato su copia dei dati: API, assunzione, permessi, strumenti MCP, build e pagina nel browser.

---

## 2026-10-16 — Lista preventivi: filtri visibili, default «Prossimi» `[core]`

Clienti 3.3, nessuna migrazione. In Clienti › Preventivi i filtri ora si vedono anche su iPad in verticale e telefono (prima la sidebar spariva sotto i 1024 px) e il periodo parte da **«Prossimi»**: eventi da oggi in poi più i preventivi senza data. Prima il filtro fisso sull'anno corrente nascondeva gli eventi del 2027. «Tutti» o un anno si scelgono dal menu Periodo; il mese si sceglie solo con un anno. L'API senza `periodo` funziona come prima (tab Preventivi della scheda cliente invariato). I preventivi compilati ma mai confermati con «Crea preventivo» (bozze automatiche con un titolo vero) ora compaiono in lista col badge **«non salvata»** e, aperti, avvisano di premere «Salva modifiche»; prima erano invisibili.

---

## 2026-10-16 — Preventivi: menu «a corpo» e menu gruppi di stagione `[core]`

Clienti 3.2, sistema 5.51, mig 187. Ogni menu di un preventivo ha la modalità di prezzo **Somma piatti** (come prima, default per tutti i menu esistenti) o **A corpo**: prezzo a persona scritto a mano, con **doppio prezzo** opzionale vino escluso / vino incluso (es. 50/55) e la scelta di quale dei due entra nel totale. A corpo i piatti restano come portate: niente prezzo, al suo posto la portata (Antipasto, Primo, Secondo, Dolce). Con più menu si segna **quello scelto dal cliente**; finché non sceglie, scheda, PDF e messaggio mostrano il totale **«da X a Y €»**. I **menu template** salvano anche modalità e prezzi a corpo e hanno una **stagione** («Autunno-Inverno 2026») con filtro; in «Carica template» se ne spuntano più d'uno e diventano menu alternativi, uno per tab. Nuovi «💬 WhatsApp» e «📋 Copia testo» in scheda: menu, portate e prezzo a persona, mai i prezzi dei singoli piatti. Corretti due bug che rendevano la libreria template inutilizzabile (403 a tutti sulle scritture, 500 sulle letture). Provato su copia del DB: PRE-2026-001 e PRE-2026-002 invariati, preventivo con 2 menu a corpo doppio prezzo + 1 extra e PDF.

---

## 2026-10-10 — Push di nuovo veloce: riavvio backend con limite di 5 s `[locale:tregobbi]`

Dal connettore MCP (8/10) ogni push restava fermo circa un minuto e mezzo a «Push → VPS», con il gestionale irraggiungibile nel frattempo: al riavvio il backend aspettava che claude.ai chiudesse il collegamento `/mcp`, che resta sempre aperto. Sul VPS il servizio ora chiude il collegamento dopo 5 secondi (claude.ai si ricollega da solo). Solo configurazione del server, nessun codice: [deploy.md §5](deploy.md#backend-trgb-backendservice).

---

## 2026-10-10 — Vini su iPratico: codice anche nello SKU `[core]`

Vini 4.0. Il numero del vino resta in testa al nome (in sala lo leggono), ma l'export lo scrive anche nella colonna **SKU** (`0123`). Upload ed export riconoscono il vino prima dallo SKU, poi dal nome: se qualcuno ritocca a mano il nome in iPratico il collegamento resta e TRGB rimette il nome giusto. Chip «SKU agg.» nell'esito. Provato sull'export iPratico delle 14:53: al primo giro cambia solo lo SKU dei 1.391 vini abbinati, bevande invariate. Nessuna migrazione.

---

## 2026-10-10 — Bevande su iPratico: codice nello SKU `[core]`

Vini 3.99. Il codice delle bevande (B0123) non sta più nel nome del prodotto iPratico ma nella colonna **SKU**: sul tablet resta solo «produttore nome». I prodotti già importati con il codice nel nome vengono riconosciuti, ripuliti e lo SKU compilato (provato sull'export iPratico delle 14:44: 98 bevande, cambiano solo Name e SKU, stessi Id, nessuna riga nuova). Se iPratico perdesse lo SKU, le bevande si riconoscono dal nome nelle loro categorie. Nessuna migrazione.

---

## 2026-10-10 — Carta Bevande su iPratico `[core]`

Vini 3.98, sistema 5.50, mig 186. Le voci della Carta Bevande diventano prodotti iPratico uno a uno, come i vini: codice **B0123** davanti al nome, corto per il tablet: solo produttore e nome (`B0108 Marolo Grappa di Barolo 9 anni`, `B0001 Beer In PERU PISTUM`). Passa tutto da **iPratico Sync**: con lo stesso export dei vini TRGB aggiorna nome, categoria, prezzo Ristorante e visibilità delle bevande e aggiunge quelle mancanti. Categorie nuove per sezione (Aperitivi, Birre, Amari della casa, Amari e liquori, Tisane, Tè) e i Distillati divisi per tipo (Grappe, Whisky, Rum, Gin, Vodka, Cognac e Armagnac); si rinominano dal riquadro «🥃 Carta Bevande su iPratico». La categoria «Alcolici» coi generici a fascia di prezzo non si tocca. Voce disattivata in carta → nascosta su iPratico. Provato sull'export reale del 10/10: 98 voci aggiunte, seconda passata 98 abbinate e 0 aggiunte, Alcolici intatti.

---

## 2026-10-10 — Carta Bevande: IVA del calcolo prezzo al 10% `[core]`

Vini 3.97. Il calcolo prezzo usava di default l'IVA al 22%, ma la somministrazione al tavolo è al 10% anche per gli alcolici (in iPratico tutto è in «Rep. 1 (10%)»): il default ora è 10. Distillati e Amari & Liquori, già attivati da mig 183/185 con 22, si correggono da «🧮 Parametri prezzo». Nessuna migrazione.

---

## 2026-10-10 — Carta Bevande: calcolo prezzo anche su Amari & Liquori `[core]`

Vini 3.96, sistema 5.49, mig 185. Il riquadro «🧮 Calcolo prezzo» (costo, accisa, formato, dose → suggerito e incidenza) c'è anche nella sezione **Amari & Liquori**, con gli stessi default dei distillati (25%, 70 cl, 4 cl). Il pulsante «🧮 Parametri prezzo» ora compare in tutte le sezioni per admin e sommelier: il calcolo si accende da lì su qualsiasi altra sezione, senza codice.

---

## 2026-10-10 — Carta Bevande: campo accisa nel calcolo prezzo `[core]`

Vini 3.95, sistema 5.48, mig 184. Nel riquadro «🧮 Calcolo prezzo» c'è il campo **Accisa €** accanto al costo bottiglia: il fornitore la mette su una riga a parte della fattura e ora si inserisce così com'è, il calcolo somma da solo bottiglia + accisa (il totale compare sotto il costo a dose). Riservata come il costo: admin, sommelier e sala, mai in carta. Provato su copia del DB.

---

## 2026-10-10 — Carta Bevande: calcolo prezzo dei distillati dal costo bottiglia `[core]`

Vini 3.94, sistema 5.47, mig 183. Nella sezione **Distillati** il form voce ha il riquadro «🧮 Calcolo prezzo»: si inserisce il costo della bottiglia IVA esclusa (accisa compresa), il formato e la dose (vuoti = 70 cl e 4 cl, o la dose della tipologia) e si vedono costo a dose, prezzo suggerito, incidenza del prezzo attuale e margine; «Usa questo prezzo» lo copia nel campo. Il suggerito rispetta un'incidenza obiettivo (25% di default) sul prezzo IVA esclusa, arrotondato a 0,50. Per il Gin c'è anche il suggerito del G&T (5 cl + costo tonica, da impostare). In tabella colonna «Costo dose» rossa sopra obiettivo e filtro «Sopra obiettivo». Parametri per sezione dal pulsante «🧮 Parametri prezzo» (admin/sommelier). Il costo lo vedono admin, sommelier e sala; agli altri ruoli la API lo toglie, e non va mai in carta. Logica in `bevande_prezzi_service.py`. Provato su copia del DB (migrazione due volte, calcolo, permessi per ruolo). UI non provata nel browser.

---

## 2026-10-09 — Dipendenti: l'inattivo libera il colore `[core]`

Dipendenti 2.34. Disattivare un dipendente dalla scheda (spunta «Dipendente attivo» tolta + Salva) ora azzera il colore come già faceva il tasto Disattiva: prima il colore restava occupato. Nella palette dell'anagrafica i colori degli inattivi non risultano più «già usati», quindi si possono riassegnare subito (vale anche per i 6 inattivi che oggi in DB hanno ancora un colore). Nessuna migrazione.

---

## 2026-10-08 — Connettore MCP di claude.ai (mattone M.K) `[core]`

Sistema 5.46, pratiche 1.1. TRGB diventa un **connettore personalizzato di claude.ai** su `https://<dominio>/mcp`: da qualsiasi chat (web, desktop, iPhone) Claude legge e scrive le pratiche. Si entra con OAuth 2.1, la pagina di autorizzazione chiede utente e PIN di TRGB (stesso blocco dopo i tentativi sbagliati del login) e accetta solo admin e superadmin. Accesso di un'ora, rinnovo di trenta giorni che ruota; un codice o un rinnovo riusato chiude l'autorizzazione. Se l'utente viene tolto o perde il ruolo, il token smette di funzionare alla chiamata dopo. Quattro strumenti: `pratiche_elenco`, `pratica_leggi`, `pratica_crea`, `pratica_passo`, che chiamano `pratiche_service` (nessuna logica copiata); i passi scritti dalla chat hanno autore `claude (<utente>)`. Prima di creare o chiudere Claude chiede conferma. Stesso processo del backend, DB `connettore.sqlite3` con schema al boot, dipendenza nuova `mcp==2.3.0`; se il pacchetto manca il gestionale parte lo stesso, senza `/mcp`. Revoca: `scripts/connettore.py`. Modello: il connettore del brain. Doc: [`connettore_mcp.md`](connettore_mcp.md).

---

## 2026-10-08 — Pratiche: modulo nuovo `[core]`

Pratiche 1.0, sistema 5.45. Nuovo modulo **📂 Pratiche** (`/pratiche`, solo admin e superadmin) per gli scambi formali con enti, fornitori, studi e creditori che aspettano un esito. Tre stati: **tocca a me**, **tocca a loro**, **chiusa** (con esito obbligatorio). Un termine facoltativo: oltre il termine la pratica si mostra «scaduta» ma resta nel suo stato; senza termine e senza passi da 30 giorni è «ferma». La storia è fatta di **passi** che non si modificano né si cancellano: ogni cambio di stato o di termine è un passo datato, anche retrodatato, con un allegato facoltativo (PDF o immagine, max 20 MB). Collegamenti a mano verso altri moduli (uscite, fatture, dipendenti…). Elenco in tre gruppi (Scadute / Tocca a me / Tocca a loro) più le chiuse con ricerca; scheda con riquadro «Nuovo passo» pensata per l'iPhone. Avviso M.F `pratiche_termini` (scadute + in scadenza entro 3 giorni + ferme, una notifica sola, anti-doppione 24 ore) e card in Home «N aperte · M scadute». DB separato `pratiche.sqlite3`, schema creato al boot: nessuna migrazione numerata. Logica tutta in `pratiche_service.py`, pronta per il connettore MCP. Provato su DB temporaneo (service e router). Doc: [`modulo_pratiche.md`](modulo_pratiche.md).

---

## 2026-10-06 — Vini: scarico da fotocamera in Vendite `[core]`

Vini 3.93. In **Vendite → Registra vendita** c'è «📷 Scansiona QR»: si apre la fotocamera posteriore, si inquadra l'etichetta della bottiglia e il vino è selezionato; se la bottiglia è in un solo posto la locazione è già impostata, resta da premere «Registra». QR non TRGB o vino inesistente → messaggio d'errore; giacenza 0 → avviso. Lo scanner è un componente riusabile (`components/QrScanner.jsx`): BarcodeDetector dove il browser lo ha, altrimenti jsQR copiato in repo (iPhone/Safari). Provato in Chromium con fotocamera simulata.

---

## 2026-10-06 — Vini: etichette QR per le bottiglie `[core]`

Vini 3.92. Nuova pagina **🏷️ Etichette QR** (`/vini/etichette`) per la Brother QL-820NWB: ogni etichetta ha un QR che apre la scheda mobile della bottiglia (`/vini/cantina-mobile/{id}`), più denominazione, nome, produttore, annata e #id. Due formati: 29×62 fustellata (DK-11209) e 62 continuo × 40 mm (DK-22205). Si apre dalla scheda mobile («Stampa etichetta QR») o dalla scheda gestionale («Etichetta QR»); nella pagina si cercano altri vini per stampare un lotto, con le copie per vino (anche una per bottiglia in giacenza). QR generato in locale, nessun servizio esterno, nessuna modifica backend. Prima parte di V.13 (inventario con QR).

---

## 2026-10-04 — Checklist: voci padre con sotto-voci `[core]`

Task Manager 1.5, mig 182, sistema 5.44. Nelle checklist una voce può avere una **voce padre** (es. «Rosa di zucca» → «6 rose scongelate in linea», «scorta gelo min 18», …): il padre si spunta da solo quando le sotto-voci sono tutte fatte, toccandolo le spunti tutte (o le togli). Campo «Voce padre» nel TemplateEditor; raggruppamento in dettaglio checklist e nel tab Oggi della Cucina iPhone. Oggi: le checklist scadute non si possono più spuntare (prima davano «HTTP 400» senza spiegazione). Duplica template ora copia anche il collegamento al frigo. Provato su copia del DB (crea, duplica, genera istanza). Nuovi template «Linea Antipasti · Pranzo» (entro 12:30) e «· Sera» (entro 23:59) creati da UI.

---

## 2026-10-04 — Menu Carta «Autunno 2026» in carta `[locale:tregobbi]`

Caricato il menu ottobre-novembre-dicembre dal PDF `menu-ott-nov-dic-2026-web.pdf` (mig 180, sistema 5.43). «Estate 2026» archiviata. 46 voci + 2 degustazioni (Prima volta 60, Fidati dell'oste 75). Nuovi: Rosa di zucca, Battuta porcini e nocciola, Risotto stracchino all'antica e mela Kissabel, Pasta mista e fagioli gialèt, Pipe rigate e bisque, Anatra barbabietola rosa canina e caffè, Rognone trifolato, «Lucia di Lammermoor», Torta di nocciole. Rientrano formaggi italiani/francesi, Lasagnetta (al ragù bianco dei Tre Gobbi), Filetto alla Donizetti (nuova ricetta in carta). Ossobuco 26 → 28. Le traduzioni delle voci rimaste identiche sono copiate dall'Estate; quelle delle voci nuove le carica la **mig 181** (EN/FR/ES/DE/UK, 140 righe, `rivisto = 0`, da rivedere e approvare dal tab Traduzioni): sorgenti in `locali/tregobbi/seeds/sorgenti_menu_ott_dic_2026/`, seed generato `menu_traduzioni_ott_dic_2026.py`. Provate 180+181 su copia del DB: 46/46 voci tradotte in tutte le lingue, rilancio della 181 = 0 righe. I tag dietetici del cartaceo (8 codici, legenda tradotta) stanno ora nel seed come dato separato (`tag`), pronti per il campo dedicato. Allergeni dei piatti nuovi da verificare.

---

## 2026-10-04 — Scorte a movimenti: zero su un ripiano ma presente altrove = esce `[core]`

Se un articolo a movimenti arriva a 0 su un ripiano ma ce n'è ancora su un altro, la riga vuota esce da sola: non è finito, è solo da un'altra parte. Succede qualunque sia il gesto (correzione a mano, scarico, conta), non solo con lo Sposta. Il caso: il pancotto in Congelatore 1, rip. 2 a 0 e rip. 3 a 7 dopo due correzioni al posto dello Sposta. Quando il totale arriva a 0 resta in rosso e va in Lista spesa, come prima. Annullare un movimento rimette la riga se era uscita.

Nella correzione a mano («Quanti ce ne sono?»), confermare **0 quando era già 0** ora viene registrato (prima la finestra si chiudeva senza salvare). Così una riga vuota rimasta da prima si toglie con un tocco.

---

## 2026-10-04 — Scorte: a regime «conta», finito = esce dal ripiano `[core]`

Gli articoli a regime **conta** che alla conta risultano a **0** non restano sul ripiano in rosso: escono e finiscono nel **registro dei finiti** (cosa, dove, quanto c'era prima, chi e quale conta). Il registro lo vedono chef e sous chef. Semaforo e movimenti non cambiano: lì il finito resta sul ripiano in rosso. Vale anche per il **pallino**: portare a rosso un articolo a regime conta lo toglie dal ripiano, lo scrive nel registro e lo mette in Lista spesa (con l'annulla a 8 secondi che lo rimette). Il registro è il terzo tab in ogni frigo/congelatore (**Tutti i ripiani · Solo mancanti · Registro**), visibile a chef e sous chef; ogni riga ha **↩︎ Rimetti**, che riporta l'articolo al suo posto.

---

## 2026-10-03 — Frigo e congelatori: «Sposta» tutto = cambia ripiano `[core]`

Se con **↔ Sposta** si porta via **tutta** la quantità, l'articolo sparisce dal ripiano di partenza invece di restarci a zero (rosso «finito»). Prima, spostando il brasato e rimettendolo a posto, risultava su tutti e due i ripiani. Se se ne sposta solo una parte, resta su entrambi, con le quantità giuste.

---

## 2026-10-03 — Lavagna: «In turno» per reparto del turno, via «Nessuna prenotazione» `[core]`

- **In turno:** chi lavora compare sotto il reparto del **turno** di quel giorno (Sala Cena → Sala), non sotto il suo reparto principale. Prima Marco, che ha Cucina come principale, risultava in cucina anche quando era di sala. Anche pranzo/cena si legge dal tipo di turno; l'orario resta solo come ripiego. I turni non di lavoro (ferie, riposo) non compaiono.
- **Apertura:** quando non ci sono prenotazioni la riga «Nessuna prenotazione per la cena» non compare più (anche nel testo WhatsApp).

---

## 2026-10-03 — «Le mie cose da fare»: una lista personale in Home `[core]`

Ogni persona ha in Home il riquadro **📝 Le mie cose da fare**: scrive una riga e preme +, la spunta quando è fatta, la cancella con ×, tocca il testo per correggerlo e la sposta su o giù con ▲▼ — ognuno se la organizza come vuole. È personale: ciascuno vede solo la propria. Non sono i compiti del Task Manager (quelli si assegnano e hanno scadenze): è il foglietto in tasca. Le righe chiuse restano visibili una settimana, poi escono dalla vista.

Il superadmin ha in più **«Board di tutti →»**: una pagina con una colonna per persona, quante cose ha da fare e quelle chiuse di recente (sola lettura).

C'è nella Home di tutti: cucina, sala, admin.

---

## 2026-10-03 — La Lavagna più pulita `[core]`

Dalla Lavagna spariscono le righe **«Prenotazione oggi — …»** (le prenotazioni entrate in giornata) e l'avviso **«fatture da registrare»**. Le **Selezioni del giorno** ora si vedono tutte, non più solo le prime due per tipo. Restano i coperti del turno in apertura e le disdette di oggi.

---

## 2026-10-03 — Aiuto cuochi: solo la lettura dei menu; Lista spesa scrivibile; via i dati di prova `[core]`

- **Commis (aiuto cuoco):** niente più Selezioni del giorno, gestione del Menu Pranzo e del Menu Carta, né dalla Home, né dai menu, né aprendo l'indirizzo a mano (il server risponde «non autorizzato»). Al loro posto due tasti per **leggere** i menu: **Menu del pranzo** (la settimana corrente, solo piatti, senza prezzi né costi) e **Menu alla carta** (la stessa pagina che vede il cliente col QR).
- **Lista spesa:** in cima c'è un campo per scrivere a mano cosa serve, con quantità facoltativa e «⚡ urgente».
- **Dati di prova tolti:** la «[DEMO] Dispensa secco», i 18 articoli [DEMO] e le loro righe in lista spesa.

---

## 2026-10-03 — «Cucina iPhone» diventa «Gestione Frigoriferi e scorte» `[core]`

La sotto-app da telefono ora si chiama **Gestione Frigoriferi e scorte** e in basso ha solo due tab: **Frigo** e **Scorte**. **Oggi** (checklist e compiti del giorno) e **Lista spesa** sono pagine a sé, con il loro tasto nella Home della cucina. I tasti della Home cucina sono: Oggi, Gestione Frigoriferi e scorte, Lista spesa, Ricette, Menu Carta, Selezioni. Anche nel menu di Gestione Cucina le voci sono «Oggi» e «Frigoriferi e scorte».

---

## 2026-10-03 — Cucina: i tasti della Home e le Selezioni anche agli aiutocuochi `[core]`

Nella Home della cucina i tasti ora sono cinque, uguali per cuochi e aiutocuochi: **Cucina** (la sotto-app da iPhone), **Lista spesa**, **Ricette**, **Menu Carta**, **Selezioni**. Sous chef e commis possono ora aprire le Selezioni del giorno (macellaio, salumi, formaggi, pescato) in lettura, come la sala; modificarle resta ad admin e chef.

---

## 2026-10-03 — iPhone: il Logout si raggiunge sempre `[core]`

Su iPhone il tasto Logout in alto a destra poteva finire fuori dallo schermo quando il nome della sezione era lungo. Ora il nome della sezione si accorcia con i puntini e il Logout resta al suo posto; in più **«Esci (logout)»** c'è anche in fondo al menu delle sezioni.

---

## 2026-10-03 — Home della cucina: turni, Lavagna e tasti `[core]`

Cuochi e aiutocuochi (ruoli chef, sous chef, commis) entrando nel gestionale trovano una Home loro:

- **🗓️ I miei turni** — oggi, domani e i cinque giorni dopo, con gli orari di pranzo e cena (riposo e chiusura scritti chiari); «Tutto il mese →» porta alla pagina completa;
- **La Lavagna** — il briefing di servizio di sempre, in sola lettura;
- **i tasti** — Cucina iPhone, Frigo e congelatori, Lista spesa, Ricette, I miei turni (lo chef anche Selezioni del giorno). Si cambiano da Impostazioni → Home per ruolo.

Non vedono più l'incasso del giorno prima, i coperti del mese, la lista delle prenotazioni né le fatture: spariscono dalla pagina e il server non glieli manda proprio.

---

## 2026-10-02 — Conto economico: le note di credito riducono i costi `[core]`

Le note di credito ora contano nel **Conto Economico** col segno meno, nella categoria del fornitore (o delle righe) e nel **mese della loro data**, come fa il commercialista. Se una va spostata, si usa la competenza della singola nota di credito, come per le fatture. Effetto sul 2026: −929,67 € di costi (gennaio −381,60, febbraio −75,61, luglio −421,97, settembre −50,49). Stesso criterio nel riquadro «Dove appare nel Conto Economico» del dettaglio fattura e nei totali acquisti della dashboard Controllo Gestione.

Le statistiche di Acquisti (per fornitore, per categoria) e lo scadenzario restano come prima.

---

## 2026-10-02 — Rateizzazioni: la fattura d'origine si aggancia davvero `[core]`

Creando una rateizzazione dal wizard «Rateizza fatture», le fatture scelte non venivano agganciate alla rateizzazione: così, a rate finite, la fattura non si chiudeva mai e restava «pagata a mano» tra le uscite da riconciliare (è successo con Orobica Pesca 203567/FTM, divisa in 2 rate già pagate). Ora la fattura viene agganciata subito e risulta «rateizzata»; quando l'ultima rata è pagata, si chiude da sola. Per le rateizzazioni già create c'è un comando per agganciare le fatture dopo.

---

## 2026-10-02 — Docs e versioni rimessi in pari (sistema 5.42) `[core]`

Nessun cambio di codice. La versione di sistema era ferma a 5.41 dal 1° settembre nonostante 10 migrazioni (170→179): ora **5.42** in `VERSION` e `versions.jsx`. `roadmap.md` era ferma al 19 maggio: aggiunte/chiuse le voci di giugno–ottobre (M.G, M.J Pubblicazione web, carta di credito, pagamenti parziali, Intermittenti, Scorte & Frigoriferi, Cantina mobile, Ordini fornitori, Menu multilingua, omaggi, utenze, formaggi); l'ID M.J era doppio, l'Housekeeping diventa **HK**. `readme.md`: tolta la tabella versioni ricopiata (era ferma a Vini 3.8 / Sistema 5.3), Ubuntu 24.04, moduli nuovi in §9. Intestazione di `sessione.md` riscritta (era una riga da 15.000 caratteri di «DA PUSHARE» già in produzione). Sessioni e rilasci di maggio–giugno spostati in `archive/*_archivio_2026-06.md`. Nuove regole in `CLAUDE.md`: quando si alza la versione di sistema, aggiornare la roadmap, ripulire l'intestazione della sessione.

## 2026-10-02 — Note di credito: ora arrivano da Fatture in Cloud `[core]`

Il confronto con l'esportazione FIC del 2026 ha trovato tutte le fatture, ma **nessuna delle 8 note di credito** (1.126,30 €): il sync chiedeva a FIC solo le spese. Ora scarica anche le note di credito e le mostra in Acquisti → Fatture con il badge **NC** (filtro «Note credito», chip in alto, intestazione «NC» nel dettaglio).

Per ora **non cambiano i numeri**: le note di credito restano fuori da totali, conto economico, scadenzario, dashboard, statistiche per categoria, matching ingredienti, alert scadenze e candidati di riconciliazione, e non hanno uno stato di pagamento. Contarle in negativo nei costi e collegarle alla fattura che stornano sono i passi successivi (roadmap A.1).

---

## 2026-10-02 — Scadenzario: chiuso lo storico prima degli estratti bancari `[core]`

Il riquadro «da riconciliare» dello Scadenzario contava circa 1.300 uscite pagate a mano senza movimento bancario: quasi tutte fatture e rate del 2024-2025, precedenti al primo estratto del conto caricato in TRGB, che non si potranno mai collegare. Ora sono **chiuse come pagate**, con la nota «storico anteriore agli estratti bancari» (migrazione 179). La data limite è quella del primo movimento del conto, ricavata dai dati. Restano da riconciliare solo le uscite recenti, circa 70.

---

## 2026-10-02 — Cucina iPhone: la scheda dell'articolo su una pagina sola `[core]`

Niente più «✏️ Modifica» da aprire: la scheda di un articolo si legge scorrendo — in alto quanti ce ne sono, poi i tasti (Scarico, Carico, Scarto, Sposta), dove si trova e i lotti, poi i **dettagli** (nome, unità, confezione, come lo seguiamo, scorta minima, cos'è) già modificabili lì, e in fondo la storia dei movimenti. Se cambi un dettaglio compaiono «Salva modifiche» e «Annulla».

---

## 2026-10-02 — Riconciliazione: ora si vedono tutti i movimenti `[core]`

La pagina Riconciliazione mostrava solo i **500 movimenti più recenti**, senza avvisare. Il 2 ottobre voleva dire che tutto quello prima del 7 luglio 2026 non compariva: 1.212 movimenti su 1.712, di cui **227 ancora da riconciliare**. Ora la pagina carica tutti i movimenti; i filtri per data e importo funzionano come prima.

---

## 2026-10-02 — Rateizzazioni: due rate nello stesso mese `[core]`

Quando un piano rate (Abaco, Agenzia Entrate, PagoPA) ha due scadenze nello stesso mese, lo scadenziario ne creava una sola, e nei mesi senza rata inventava un'uscita all'importo medio. Con Abaco succedeva così:

- mancavano le rate del 31/03, 30/06, 30/11 (e le successive dello stesso tipo);
- c'erano uscite da 211,77 € a gennaio, maggio, ottobre 2026 e gennaio 2027 che non corrispondono a nessuna rata.

Ora lo scadenziario segue il piano: crea tutte le rate, anche due nello stesso mese, e toglie le uscite inventate se non sono mai state pagate né collegate. Gli affitti e le altre spese senza un piano completo non cambiano. Il Conto Economico conta la seconda rata nel suo mese.

Le correzioni si applicano al prossimo aggiornamento dello scadenziario (Controllo Gestione → aggiorna/importa uscite).

---

## 2026-10-02 — Carta di credito: commissioni PagoPA e casella «Cerca» riparata `[core]`

- **La casella di ricerca nel «Cerca» ora accetta il testo.** Non era mai stato possibile scriverci: ogni tasto andava in errore.
- **Proposte automatiche più ampie**: oltre alle uscite segnate «carta», il «Cerca» propone anche le uscite **non pagate e già scadute** senza metodo di pagamento (fatture come Tecnograph, rate Abaco).
- **Commissioni**: se la carta addebita fino a 2,00 € in più del documento (es. rata 211,00 € pagata 211,95 € via PagoPA), l'uscita viene proposta con «+0,95 € commissione». Collegandola resta pagata per il suo totale, e sull'uscita viene annotato «Pagata con carta 211,95 € (commissione +0,95 €)». La soglia si cambia in Flussi di Cassa → Impostazioni → Commissioni carta (migrazione 178).

---

## 2026-10-02 — Carta di credito: «Cerca» trova anche le uscite non segnate carta `[core]`

Nella finestra «Cerca» di un movimento carta, la ricerca ora:

- trova **tutte le uscite non ancora pagate**, non solo quelle già segnate «carta» (es. le rate Abaco pagate con PagoPA);
- cerca anche per **importo** e numero documento: «211» trova le rate da 211,00, 211,77, 211,95;
- non applica le tolleranze di importo e data: una rata da 211,00 pagata 211,95 con la commissione si trova lo stesso.

Collegando un'uscita così, diventa pagata con carta. Senza testo di ricerca la lista dei candidati resta quella di prima.

---

## 2026-10-02 — Carta di credito: estratti con quota annua e storni `[core]`

Il caricamento dei PDF della carta rifiutava due casi perché l'estratto «non quadrava»:

- **Quota annua** (riga senza codice categoria): ora viene letta come spesa.
- **Storni e rimborsi** (importo col meno in fondo, es. «16,44-»): ora entrano come accredito, non come spesa. Nel dettaglio estratto compaiono in negativo, nel riepilogo mensile si sottraggono e l'abbinamento automatico alle uscite li salta.

Verificato sugli estratti di giugno, luglio, agosto e settembre 2026: tutti e 4 quadrano al centesimo.

---

## 2026-10-01 — Formaggi: ordine di servizio, alternative e collegamento all'ingrediente `[core]`

Nella zona Formaggi di Selezioni del Giorno:

- **Posizione di servizio**: ogni formaggio ha il suo numero, dal più delicato al più intenso. La lista segue quell'ordine, divisa per Italia e Francia.
- **Base e alternative**: un formaggio può essere «alternativa» di un altro. In elenco compare rientrato sotto il suo posto («↳ alternativa a Gorgonzola DOP piccante») e di solito sta in archivio, pronto da riattivare quando sostituisce il base.
- **Ingrediente Food cost**: dal form si collega un formaggio al suo ingrediente; da lì arriva il costo al kg, visibile solo a cucina e admin. Si collega quando arriva la prima fattura del fornitore.
- Nuove categorie: Crosta fiorita, Crosta lavata, Semistagionati.

Caricati (dopo il push, con lo script di import) 7 formaggi francesi e 11 orobici con racconto e gusto per la sala; tolti i 4 vecchi formaggi di prova (Bagoss, Fontina, Formagella, Pecorino di Pienza).

---

## 2026-10-02 — Fix: le checklist non si potevano spuntare («Failed to fetch») `[core]`

Salvando le temperature dalla Cucina iPhone compariva «Failed to fetch». Non era la rete: il server rispondeva con un errore interno, e lo stesso succedeva a **ogni** spunta, completamento o «salta» di una checklist del Task Manager. Causa: al database delle checklist, ricreato da zero durante l'incidente di maggio, mancava la colonna del reparto sulle istanze. Ora il gestionale la rimette da solo all'avvio (e la riempie dal modello della checklist), insieme alle altre due colonne perse nello stesso modo. Nessun dato perso.

---

## 2026-10-02 — Cucina iPhone: le temperature di oggi all'apertura `[core]`

Il primo che apre la Cucina iPhone nella giornata trova la schermata **🌡 Temperature di oggi**: una riga per ogni frigorifero e congelatore, con la soglia accanto. Si scrivono i gradi (nei congelatori il «−» è già messo) e si preme «Registra». Se una temperatura è fuori soglia la riga diventa rossa: si registra lo stesso e compare l'avviso di chiamare l'oste. Le letture vanno nel registro HACCP di sempre e la scheda di ogni frigo mostra l'ultima. Admin e oste/cuoco hanno anche «Ignora per oggi», che resta scritto nel registro con il loro nome.

---

## 2026-10-02 — Scorte cucina: il pallino segue la quantità `[core]`

Sugli articoli che seguiamo «a movimenti» (tutti quelli dei congelatori) il pallino non si cambia più a mano: lo decide il numero. A zero diventa **rosso** e l'articolo va in lista spesa (se non ce n'è più da nessuna parte); sotto la **scorta minima** diventa **giallo**; con un carico torna **verde** da solo. Toccare il pallino apre «Quanti ce ne sono?», con un tasto «finito» per lo zero. La scorta minima si imposta da ✏️ Modifica. Gli articoli a semaforo (sale, carta forno…) restano col tocco a mano.

---

## 2026-10-01 — Scorte cucina: congelatori con date, spostamenti e aggiunte dal telefono `[core]`

Tre cose nuove nella Cucina da iPhone:

- **↔ Sposta**: dalla scheda di un articolo lo sposti su un altro ripiano, anche di un altro frigo o congelatore. Scegli da dove, quanti e dove; la storia mostra lo spostamento e l'Annulla lo disfa tutto insieme.
- **Date e scadenze**: quando carichi qualcosa in congelatore, l'app chiede «congelato il» (oggi) e propone «scade il» a **180 giorni**, che puoi cambiare. Nel giro del congelatore ogni riga mostra la scadenza più vicina, colorata quando mancano 5 giorni o meno. Quando usi o butti qualcosa, esce per prima la roba che scade prima.
- **＋ Aggiungi** su ogni ripiano: scrivi cosa metti, l'app cerca prima fra gli articoli che ci sono già (niente doppioni), altrimenti lo crea. Puoi mettere subito la quantità e le date.

Creare articoli e metterli su un ripiano ora lo può fare tutta la brigata. Togliere un articolo da un ripiano o disattivarlo resta ad admin e oste/cuoco.

---

## 2026-09-28 — Scorte cucina: si corregge dal telefono `[core]`

Aprendo un congelatore dall'iPhone (Cucina → Frigo) si vedevano gli articoli ma non si poteva sistemare niente. Adesso, toccando il nome di un articolo:

- **✏️ Modifica** in alto: nome, unità (pz, cf, kg, g, l, ml), confezione («vaschetta 500 g»), come lo seguiamo (semaforo / conta / movimenti) e cos'è (crudo, cotto, semilavorato…).
- **Quanti ce ne sono?** toccando la riga del ripiano in «Dove si trova»: scrivi il numero vero. Non sovrascrive: resta nella storia come rettifica, con chi l'ha fatta e da quanto a quanto.
- **‹ Congelatore 1**: dalla scheda si torna al congelatore da cui si era entrati, non più alle Scorte.

Le modifiche le può fare tutta la brigata (admin, chef, sous chef, commis). Disattivare un articolo resta ad admin e chef.

**Menu in alto su iPhone.** Il menu a tendina dei moduli (quello al centro dell'intestazione) su iPhone non si riusciva a usare: all'apertura metteva il cursore nella ricerca, si apriva la tastiera sopra la lista e Safari zoomava sul campo. Ora su telefono la ricerca non si attiva da sola (la tastiera esce solo se tocchi il campo, e senza zoom), e il menu è largo quanto lo schermo, agganciato sotto l'intestazione. Su computer non cambia niente.

**Menu delle sezioni su iPhone.** La fila di voci sotto l'intestazione (Vini: Dashboard, Cantina, Ordini…; Dipendenti, Controllo Gestione, Banca, Clienti e le altre) su telefono finiva fuori dallo schermo e le ultime voci non si raggiungevano. Ora sul telefono c'è un solo pulsante con la voce in cui sei («🍷 Cantina ▾»): toccandolo si apre dal basso l'elenco completo, con voci grandi. Su computer e iPad la fila resta com'era (e se non ci sta, scorre di lato). Vale per 11 sezioni; il Task Manager aveva già la sua barra in basso e non cambia.

Nel menu della sezione **Gestione Cucina** c'è ora la voce **📱 Cucina iPhone**, che porta alla sotto-app da telefono (prima si trovava solo nel menu in alto).

Caricati in produzione (dall'app, non da codice) i due congelatori reali: **Congelatore 1** e **Congelatore 2**, 6 ripiani ciascuno, freezer −25/−18 °C, 59 articoli dall'inventario cartaceo.

---

## 2026-09-27 — Vini: la pagina Ordini ha le stesse informazioni della dashboard `[core]`

In **Vini → Ordini**, ogni vino della lista «Da ordinare» ora mostra quello che prima si vedeva solo nell'avviso della dashboard:

- **giacenza e giorni di copertura** in evidenza accanto al nome («🍷 2 bt · ~9gg»), con l'annata nuova se è già in cantina;
- **vendite**: ritmo per esteso («Vende · 3.2 bt/mese») e quando è uscita l'ultima bottiglia («venduto 4gg fa», oppure «finito» se è a zero);
- **ultimo acquisto** del vino, su qualunque annata («comprato ~5 mesi fa»).

Sulla riga ci sono anche **⛔ Non ricomprare** e **🗓️ Annata esaurita**: il vino esce dalla lista (e dal carrello, se c'era) e finisce in **Messi da parte**, dove ora c'è **↩︎ ripristina** per tornare indietro. Il pulsante per creare la nuova annata diventa 🗓️➕.

Dashboard e pagina Ordini usano adesso gli stessi badge. Unica differenza visibile in dashboard: «finito» compare solo per i vini a zero bottiglie, per gli altri si legge «venduto».

---

## 2026-09-20 — Vini: rigenerare il tempo di apertura di una bottiglia al calice `[core]`

Nella card **Calici disponibili** di **Vini → Vendite** ogni bottiglia mostra da quanto è aperta, e diventa gialla e poi rossa col passare delle ore. Finora quel contatore partiva da solo all'apertura e non si poteva correggere: se la bottiglia veniva finita e sostituita con una nuova dello stesso vino, o se l'apertura veniva registrata il giorno dopo, la riga restava rossa «aperta da 4 giorni» con dentro un vino stappato ieri.

Da adesso c'è un pulsante **↻** accanto alla ✕: chiede conferma (ricordando da quanto risulta aperta) e fa ripartire il contatore da adesso. Non cambia giacenze, prezzi, né lo stato «in mescita»: riscrive solo la data.

Il pulsante è **riservato ad admin e superadmin** e compare **solo in Vini → Vendite** — non nella Dashboard Sala, nemmeno per un admin. Aprire e chiudere una bottiglia resta un'azione di servizio che fa anche la sala; rigenerare il timer no, perché vuol dire spegnere l'avviso di bottiglia vecchia.

Ogni reset resta scritto nello storico movimenti del vino come `[CALICI-RESET]`, con l'età che la bottiglia aveva prima.

**Nota:** se la bottiglia non è in mescita non c'è niente da rigenerare — il pulsante non c'è e l'API risponde 409.

---

## 2026-09-18 — Intermittenti: il riepilogo del mese, dipendente per dipendente `[core]`

A fine mese il consulente chiede in quali giorni sono state fatte le chiamate. Fino a ieri bisognava ricostruirlo a mano dal Foglio Settimana, e non c'era modo di sapere quali giornate fossero state davvero comunicate all'Ispettorato.

In **Dipendenti → Intermittenti** c'è ora la tab **Riepilogo mese**: scegli il mese e vedi, per ogni intermittente, quante giornate ha lavorato, quante risultano comunicate e quante no. Aprendo un nome escono i giorni uno per uno, verdi se comunicati (col numero dell'invio e la data) e rossi se scoperti. Se c'è anche una sola giornata scoperta compare un avviso in cima.

Il bottone **Scarica CSV** produce la lista da allegare all'email del consulente: una riga per giornata, con codice comunicazione e comunicata sì/no. Si apre in colonne anche con l'Excel italiano.

Attenzione a cosa sono questi numeri: **turni programmati, non presenze timbrate**. Se un turno salta e il Foglio Settimana non viene aggiornato, il riepilogo conta una giornata che non c'è stata.

Nota: il modulo Intermittenti è entrato davvero in funzione il **17 settembre**, col primo invio reale all'Ispettorato (8 giornate, dal 18 al 27 settembre).

---

## 2026-09-12 — Spese fisse: la data di una rata si sposta dallo Storico `[core]`

L'affitto era rimasto indietro di una rata e non c'era modo di spostarne la data: nello **Storico addebiti** la scadenza si poteva solo leggere, e «Modifica» sulla spesa fissa cambia il giorno delle rate future, non quelle già in elenco.

Da adesso, in **Controllo Gestione → Spese Fisse → Storico**, la data di scadenza è un campo: la cambi e si salva subito. Vale per le rate ancora da pagare; quelle già pagate o parziali restano bloccate (per riaprirle c'è «riapri rata» dentro **Piano**).

La rata spostata si marca **Spostato**, come già succede nello Scadenzario, e resta la possibilità di rimetterla alla data originale. Il mese di competenza **non** cambia: una rata di gennaio pagata a ottobre pesa sempre su gennaio nel Conto Economico, si sposta solo la data in cui esce il denaro.

In più lo Storico mostra ora anche la colonna **Stato** (Programmato / Scaduto / Spostato / Pagato), che prima non c'era.

---

## 2026-09-10 — Bottiglie fantasma in matrice: non si possono più creare `[core]`

Il Toscana 50 e 50 (#607) risultava con **1 bottiglia** ma frigo, locazioni e matrice erano tutti a zero, e non c'era verso di toglierla: «Modifica giacenze» non tocca la matrice e in griglia non c'era nessuna cella da cliccare. La bottiglia era già stata venduta il 16 maggio; il conteggio era rimasto indietro con il passaggio alla nuova Cantina di maggio, che aveva lasciato fuori di proposito i vini in matrice. Stessa storia per il Sagrantino 25 anni, il Barolo Bric Fiasc e il Gevrey-Chambertin, già sistemati a mano.

Da oggi la **matrice conta solo le celle**: una cella = una bottiglia, sempre.

- **Movimenti in scheda:** scegliendo «Matrice» si toccano le celle — quelle del vino per vendita e scarico, quelle libere (griglia già aperta) per il carico. La quantità è il numero di celle scelte. Senza celle il movimento viene rifiutato con un messaggio chiaro, invece di scalare un numero che poi non torna.
- **Annullare un movimento** della matrice non inventa più una bottiglia in griglia: la rimette nel totale «senza posizione», e la scheda te lo dice.
- **Nuovi vini e import Excel:** la matrice nasce dalle celle scritte in LOCAZIONE_3, es. (3,6), (3,7). Se il numero non torna o la cella è già occupata, la riga va in errore.
- **Vendite:** la griglia si apre solo se il vino ha celle vere; un vino rimasto con la posizione scritta ma senza celle si vende lo stesso, senza restare bloccato.
- **Se qualcosa non torna, lo vedi:** in **Giacenze** compare il riquadro rosso **«Giacenza da sistemare»** con il motivo (es. «1 bt senza posizione») e il pulsante **Riallinea**, che porta il totale ai posti reali e lascia una rettifica nello storico. In più, una volta al giorno, una notifica ad admin se c'è almeno un vino in queste condizioni (configurabile da Impostazioni → Notifiche → «Giacenze vini da sistemare»).

---

## 2026-09-10 — Cantina mobile ha il suo tasto in Home `[core]`

Fra le azioni rapide della Home adesso c'è **📱 Cantina mobile**, subito dopo Cantina Vini: un tocco e sei nella pagina da telefono per trovare e muovere le bottiglie, senza passare dal menu Vini.

Compare a chi la pagina la può aprire davvero — **admin, superadmin, sommelier e sala** (nella dashboard di sala, dopo Cantina Vini). Cucina, contabile e gli altri ruoli non lo vedono: per loro sarebbe un tasto che porta ad «accesso negato».

Come gli altri tasti si sposta, si rinomina o si spegne da **Impostazioni → Home per ruolo**. Anche «Ripristina default» ora lo include.

---

## 2026-09-10 — Cantina mobile: la matrice in ordine di posizione `[core]`

In **Cantina mobile → Per scaffale → Matrice** le etichette erano in ordine alfabetico: per fare il giro dello scaffale a griglia bisognava saltare avanti e indietro. Ora seguono la posizione, **colonna per colonna e, dentro la colonna, riga per riga** — la stessa convenzione di sempre, primo numero la colonna e secondo la riga, come su Excel. Un vino che occupa più celle si mette al posto della sua prima cella.

Ogni riga mostra davanti al nome le sue celle, es. **(3,6) (3,7)**; oltre tre si legge «+N». I vini in matrice senza celle leggibili finiscono in fondo, in ordine alfabetico. Gli altri scaffali e il frigo restano alfabetici.

---

## 2026-09-08 (notte) — Fix: i collegamenti che valevano zero `[core]`

Poche ore dopo il rilascio dei parziali, Marco ha visto due bonifici del 30 giugno con scritto **«Parziale: € 0,00 su € 174,22»**: collegati, ma come se il collegamento non contasse niente. E non si potevano rifare, perché il collegamento c'era già.

Colpa di una riga di codice troppo letterale. Per capire quanto di un bonifico assegnare a una fattura, il sistema cercava le fatture "non ancora pagate" — escludendo quelle che avevi già segnato pagate a mano. Ma è proprio quello il caso più comune: segni la fattura come pagata quando la paghi, e la banca lo conferma giorni dopo. Non trovando niente da assegnare, il collegamento nasceva a zero.

Ora il criterio è quello giusto: conta se la fattura è già stata **vista dalla banca**, non se tu l'hai già segnata pagata. Fra i due, sulla riconciliazione, ha ragione la banca.

I collegamenti già nati a zero vengono riparati da soli al primo avvio: tornano a valere l'intera fattura e l'uscita viene agganciata al suo movimento, con la data giusta.

---

## 2026-09-08 (sera) — Tre bonifici rimessi al posto giusto, e 65 incassi fantasma `[core]`

Con i parziali appena fatti, siamo andati a vedere cosa avevano lasciato indietro gli anni in cui non c'erano.

**Il bonifico Bugan del 23 maggio non pagava quello che sembrava.** 535,82 + 887,37 fa esattamente 1.423,19: quel bonifico saldava le due fatture arretrate, non la fattura di maggio e un caffè da 88 €. Conseguenza: **la fattura da 887,37 risultava ancora da pagare** — un debito che non esisteva — mentre la fattura di maggio veniva data per pagata un mese prima del vero. Il suo bonifico, quello vero del 30 giugno, era lì da due mesi senza nessuno che lo reclamasse.

Cercando lo stesso schema su tutti i movimenti sono saltati fuori altri due casi: le **RiBa di Tris Moka sfasate di un mese**, e una **fattura Amazon** finita sull'addebito da 94,81 invece che su quello da 92,04 che le corrispondeva al centesimo. Tutti e tre rimessi a posto, con i movimenti che ora quadrano da soli senza bisogno di chiuderli a mano.

**E i 65 incassi POS che non erano mai esistiti.** Il 31 marzo, alle 20:40, hai registrato gli incassi di febbraio e marzo. Trentacinque minuti dopo, una pulizia automatica ha cancellato dei movimenti bancari entrati due volte — e si è dimenticata di portarsi dietro gli incassi collegati. Sono rimaste 65 righe appese al nulla per 58.433 €, tutte copie di incassi già registrati correttamente. Non si vedevano da nessuna parte e non falsavano nessun conto, ma erano le uniche 65 crepe nell'integrità del database: **ora sono zero**.

---

## 2026-09-08 — I pagamenti parziali esistono `[core]`

Fino a ieri, collegare un bonifico a una fattura in Riconciliazione voleva dire una cosa sola: **pagata, tutta**. Anche quando il bonifico era più piccolo della fattura. Il sistema non lo diceva, non lo chiedeva, non lasciava traccia: la fattura risultava saldata e la differenza spariva.

**Ora il collegamento guarda le cifre.** Bonifico da 400 € su una fattura da 500 €: la fattura resta aperta per 100 €, marcata «parziale», e un avviso in giallo te lo dice nel momento in cui colleghi. Se invece ballano pochi centesimi (bolli, spese banca) resta pagata: sotto **1 €** lo scarto è arrotondamento — e quel limite ora si cambia da **Flussi di Cassa → Impostazioni → Soglie riconciliazione**, senza toccare il codice.

**Una fattura si può pagare in due bonifici.** Il primo la lascia a metà, il secondo la chiude. Se ne stacchi uno, torna parziale invece di tornare «da pagare» come se non avessi mai pagato niente.

**Il tab «Collegati» dice la verità.** Bastava che una fattura fosse agganciata a un movimento perché finisse fra i riconciliati, importi o non importi: per questo capitava di leggere «Collegati» in cima e «1 parziale» in fondo alla stessa pagina. Ora la riga resta da lavorare finché i conti non tornano, e chi ha più documenti che soldi usciti viene segnalato come **sovra-collegato** — lì il problema è togliere, non aggiungere.

**Nessun movimento vecchio cambia posto**: i tre casi storici che sarebbero riemersi (i bonifici parziali Reepack e MALOWINE, più un residuo di 112 € accettato a gennaio) sono stati chiusi con la loro nota.

Sistemato anche lo **0 che compariva sotto il pulsante Scollega**: uno zero di troppo, stampato per un dettaglio di come React tratta i numeri.

---

## 2026-09-07 — La cucina comincia ad avere un magazzino `[core]`

Come la cantina dal telefono, ma per la cucina. Per ora c'è solo il motore: **nessuna schermata, nessun dato dentro**, quindi in osteria oggi non cambia niente. Serviva prima decidere come funziona.

**I frigoriferi diventano cose vere.** Non più una riga di testo dentro una checklist: un frigo ha i suoi ripiani numerati, le sue soglie di temperatura, i suoi guasti, la sua storia. Un giorno potrà dirti «è la terza volta in dieci giorni che va sotto zero» — una frase che oggi nessuno può dirti.

**Si parte dal posto, non dall'articolo.** Apri il frigo carne, vedi i ripiani dall'alto in basso, spunti cosa manca. La roba finita resta elencata: se sparisse dalla lista quando finisce, la lista nasconderebbe proprio quello che stai cercando.

**Ogni cosa si gestisce come merita.** Il sale ha un pallino verde/giallo/rosso e basta. La dispensa si conta ogni tanto. La carne, se vuoi, si scarica ogni volta. Tre modi diversi che convivono senza pestarsi.

**E quando il dato invecchia, te lo dice.** Se un articolo che dovresti scaricare resta fermo cinque giorni (ventuno per la roba secca), il numero smette di essere scritto secco e diventa «≈ 4,2, da verificare». Perché un numero preciso e sbagliato è peggio di nessun numero: ci prendi decisioni sopra.

**Quello che segni finito finisce nella spesa da solo**, con scritto da che frigo viene. E se lo segni per sbaglio, hai otto secondi per tornare indietro.

**Le temperature restano dove sono sempre state**, dentro le checklist HACCP. Non ne ho fatto un secondo registro: due registri prima o poi divergono, e quello sbagliato lo scopri davanti all'ASL.

**E la parte che si vede c'è già.** Quattro schede sul telefono, sotto Gestione Cucina → **Cucina da iPhone**:

- **Oggi** — le checklist del giorno e i task, da spuntare col pollice.
- **Scorte** — cerchi una cosa e la trovi, con dove sta e quanto ne resta.
- **Frigo** — il giro: apri un frigo, vedi i ripiani dall'alto in basso, spunti cosa manca.
- **Spesa** — la lista, raggruppata per fornitore.

**Prima di usarla vanno configurati i frigo**: quali sono, quanti ripiani, cosa ci sta dentro. Finché non lo fai le schermate sono vuote, e va bene così — nessuno rischia di trovarsi dati inventati.

## 2026-09-03 — Gli omaggi tornano nell'imponibile `[core]`

Hai trovato tu lo scarto: il prospetto che mando al commercialista non tornava con quello che l'Agenzia già sapeva. Il 28 agosto il gestionale dichiarava **2.252,73** di imponibile, l'Agenzia ne aveva **2.260,00**. Sette euro e ventisette. La causa: gli omaggi.

**Chi sbagliava era il gestionale, non il registratore.** Quando regali un piatto, quel piatto per l'IVA è venduto lo stesso: l'imposta esiste, semplicemente la paghi tu invece del cliente. Il registratore lo sa e lo scrive («non riscosso omaggio»), e trasmette il numero giusto per conto suo. Il gestionale invece partiva dall'incassato — dove l'omaggio, ovviamente, non c'è — e scorporava da lì.

**Cosa cambia in chiusura turno:** un campo in più, 🎁 **Omaggi**, dove batti la voce «TOTALE GIORNO OMAGGI» che hai già davanti sullo scontrino. Nient'altro da fare.

**Cosa NON cambia:** la quadratura di cassa. Gli omaggi non sono entrati in cassa e non devi giustificarli. È la differenza con gli annulli, che si comportano al contrario: entrambi restano fuori dalla cassa, ma un annullo sparisce anche dall'imponibile, un omaggio no.

Il PDF per il commercialista ora ha una colonna «di cui omaggi», così lo scarto tra imponibile e incassato si legge invece di doverlo spiegare.

**Da sapere:** lo storico non si recupera da solo, il dato non è mai stato registrato. Le chiusure vecchie le correggi tu a mano con lo scontrino in mano, e ristampi i PDF. E se non ti va di pagare l'IVA sugli omaggi, la strada è battere quei piatti come **sconto** invece che come omaggio — cambia il trattamento fiscale, quindi chiedi prima al commercialista.

Nel farlo è saltato fuori un secondo difetto, più vecchio: il PDF **non toglieva gli scontrini annullati** dal corrispettivo, mentre il resto del gestionale lo faceva. Ora anche quello è allineato.

## 2026-09-03 — Finito il giro, con una toppa da mettere subito `[core]`

Chiuso anche il resto: cantina, ordini, prezzi, anagrafiche vini, menu pranzo, archivio ricette, matching fatture. Su **836 indirizzi interni, 776 ora chiedono chi sei prima di rispondere.** I 60 che restano aperti lo sono apposta: il menu col QR al tavolo, il login, i turni che tutti devono poter guardare, le notifiche, la chiusura di cassa della sala. Nel modulo Vini non cambia niente per chi ci lavora.

**Ma c'è una cosa da sistemare adesso.** Le stampe dell'inventario si aprono in una finestra nuova, e in quel caso la password viaggia dentro l'indirizzo invece che nascosta nella richiesta. La serratura che ho messo guardava solo il posto nascosto: **in questo momento, sul gestionale vero, le stampe dell'inventario e l'export della cantina rispondono "non autorizzato" a tutti, te compreso.** Il rimedio è pronto e aspetta solo di essere caricato — dopo, la serratura sa guardare in entrambi i posti.

Era stata intercettata dal controllo prima del push, ma nel frattempo un caricamento partito da un altro lavoro si era già portato via la versione vecchia.

**Un paio di stranezze che c'erano già.** In alcuni punti della cantina la sala vede la pagina ma il gestionale le dice di no — quando sceglie un prezzo al calice fuori standard, o quando prova a inserire un vino nuovo. Non viene da oggi: o quelle pagine non devono essere aperte alla sala, o la sala deve poterle usare davvero. Dimmi tu.

## 2026-09-01 — Ogni porta ha di nuovo una serratura `[core]`

Il gestionale aveva 836 indirizzi interni. Fino a stamattina, **636 di questi rispondevano a chiunque avesse una password valida** — qualunque password, di qualunque ruolo. Il conto corrente, il conto economico, le fatture, i dati di 5.900 clienti, gli incassi storici: tutto raggiungibile da un account con i permessi più bassi che esistano, bastava conoscere l'indirizzo. Adesso ne restano 223, e sono quasi tutti aperti apposta.

**Non ho applicato le regole alla cieca.** Prima ho mappato cosa fa davvero l'app, e sono saltate fuori trenta situazioni in cui la regola scritta dice una cosa e il lavoro vero ne dice un'altra: la home della sala che legge i calici aperti, la chiusura di cassa della sera, i vini che il sommelier inserisce dal telefono, le gift card al banco. Applicare le regole alla lettera avrebbe bloccato il servizio in trenta punti. Quindi le ho applicate dove non cambiano il lavoro di nessuno, e ti ho chiesto delle altre.

**Cosa cambia per chi lavora:** quasi niente, ed è il punto. La sala continua a chiudere la cassa, a emettere gift card, a muovere le bottiglie, a unire le schede cliente. La cucina continua a fare la sua parte. L'unica differenza visibile è nelle **selezioni del giorno**: le prepara la cucina, e sala e sommelier ora le consultano e segnano il venduto, ma non le modificano più — come avevi deciso. Vedono una targhetta «Sola lettura» al posto dei bottoni.

**Cosa cambia per chi non lavora qui:** un account rubato, o uno vecchio mai disattivato, non apre più il conto corrente.

Il modulo Vini l'ho lasciato esattamente com'era: lì sala e sommelier scrivono davvero, ed è il flusso giusto.

Restano da decidere due cose sull'archivio ricette, e una piccola sorpresa: **le pagine dei tavoli e della configurazione prenotazioni hanno lo stesso identico difetto che avevi trovato tu sulle buste paga** — sono dichiarate riservate ma non lo sono. Aspetto di sapere se la sala deve poter spostare i tavoli prima di toccarle.

## 2026-09-01 — Il listino dei costi non è più su internet `[core]`

Due indirizzi del gestionale rispondevano **a chiunque, senza password**: restituivano l'elenco completo degli ingredienti con l'ultimo prezzo pagato a ogni fornitore. Il tuo listino costi, leggibile da un browser qualsiasi. Non li usava nessuno — né il gestionale né tu — erano rimasti aperti da quando il modulo food cost è nato. Chiusi. Un terzo indirizzo, un vecchio menu per ruolo che nessuna pagina apriva più, è chiuso anche lui: l'ho lasciato al suo posto invece di cancellarlo, buttare via un pezzo di codice è una decisione tua.

**E ho costruito il pezzo che mancava.** Fino a ieri, ogni volta che si doveva dire «questo lo fa solo l'amministratore», il controllo si riscriveva a mano nel punto in cui serviva: otto versioni diverse della stessa cosa, sparse per il gestionale, ognuna con la sua possibilità di sbagliare. Adesso c'è un posto solo dove si dichiara chi può fare cosa. Proteggere una funzione è diventata una riga.

Con un dettaglio che vale il lavoro: se qualcuno scrive male il nome di un ruolo — «sommellier» invece di «sommelier» — il gestionale **si rifiuta di partire** e dice dov'è l'errore. Prima un errore così passava inosservato e lasciava la porta aperta, senza che niente lo segnalasse.

Non risolve il resto della casa, che resta da fare modulo per modulo. Ma da qui in avanti il lavoro è applicare una regola, non inventarla ogni volta.

## 2026-09-01 — Le buste paga le vede solo chi deve `[core]`

Chi lavora in osteria entrava nel modulo Dipendenti per guardare i turni e si trovava lì, nella barra in alto, il tab **Buste Paga**. Un clic e leggeva i cedolini di tutti. Sotto, l'anagrafica restituiva IBAN e codici fiscali a chiunque fosse loggato, con qualsiasi ruolo.

**Adesso** sommelier, sala, cucina vedono un tab solo: **Turni**. Il foglio settimana si apre in sola lettura — i turni della squadra si guardano, non si toccano — con una targhetta «👁️ Sola lettura» che lo dice chiaro. Buste paga, costi, scadenze documenti, anagrafica e la comunicazione al Ministero per gli intermittenti restano a te.

**La differenza vera è sotto il cofano.** Prima la protezione era solo grafica: nascondeva la voce di menu, ma l'indirizzo web funzionava lo stesso per chiunque lo conoscesse. Ora sono i **59 controlli nel motore** a rifiutare la richiesta, e la pagina nascosta è solo la cortesia in cima. Anche l'elenco del personale, che serve alle viste turni per i nomi, adesso a chi non è amministratore arriva senza IBAN, codice fiscale, telefono, email e indirizzo.

**Una cosa da sapere:** il **contabile** perde l'accesso a buste paga e costi — è la scelta che hai fatto. Se dal Conto Economico clicca la riga stipendi, torna alla Home.

**Controllando il resto della casa** è venuto fuori che il problema non era solo qui: su 836 indirizzi del gestionale, 636 sono ancora aperti a chiunque abbia una password valida, e 3 sono aperti pure senza. Il quadro completo, ordinato per danno, sta in `docs/audit_permessi_2026-09-01.md`.

## 2026-09-01 — Quando la bottiglia in mescita finisce, il vino esce davvero dalla carta `[core]`

Aprivi un vino per i calici, e finita la bottiglia cliccavi la ✕ sui vini aperti. Spariva il tag **«in mescita»**, ma il vino restava nella sezione **Al calice** della carta. Con un prezzo al calice per un calice che non c'è più.

**Perché succedeva.** Aprire una bottiglia accendeva due cose invece di una: lo stato del momento (*c'è una bottiglia stappata adesso*) e il flag di anagrafica (*questo vino sta sempre al calice*). La ✕ spegneva solo il primo. Il secondo restava acceso per sempre, e da solo bastava a tenere il vino in carta finché aveva giacenza.

Il flag di anagrafica non serviva nemmeno: la carta al calice prende sia i vini flaggati sia le bottiglie aperte, quindi l'apertura ci entrava già per conto suo.

**Adesso** aprire e chiudere la mescita tocca solo lo stato del momento. Apri → il vino compare al calice; chiudi → esce. Il flag «sempre al calice» resta una tua scelta esplicita in anagrafica, e nessuna apertura estemporanea te lo cambia più alle spalle.

**Una conseguenza voluta:** alla bottiglia successiva ti richiede di nuovo il prezzo del calice — giusto, è una decisione per apertura — ma te lo propone già scritto uguale all'ultima volta.

**Ripulite anche le bottiglie rimaste così dalle aperture vecchie.** Erano 31: le hai riviste una per una e ne sono state spente 15 (Bakkanali KANI e ROSA, Lagrein, Bordeaux Lavergne, Champagne Jaffelin, Pinot Nero Maculan, Crémant Limoux, Chardonnay Festival, Lapis Argentum, Chardonnay Martina, Pinot Nero Colterenzio, Côtes du Rhône, Champagne Brut Tradition, Vieris, Cabernet Franc). Le altre 16 restano al calice perché è quello che vuoi. La pulizia si fa con `scripts/bonifica_calici_2026-09.py` sul VPS: fa un backup prima di toccare, si rifiuta di lavorare su una bottiglia aperta in quel momento e lascia una riga nella storia di ogni vino.

## 2026-08-21 — Cantina mobile: la bottiglia si muove dal telefono `[core]`

La scheda del vino in **Cantina mobile** non è più solo da guardare. In fondo allo schermo, dove arriva il pollice, ci sono tre tasti: **🍷 venduta −1**, **➕ carico**, **✏️ conta**. Se la bottiglia sta in un posto solo, il tasto fa e basta; se sta in due posti, chiede prima da dove — che è poi la stessa domanda che fa il gestionale.

**Ogni movimento si può annullare per otto secondi.** Compare la striscia scura in basso con «Annulla»: un tocco e il movimento sparisce davvero, non viene compensato con un movimento contrario. Stessa meccanica della vista sommelier al banco.

**I posti sono diventati toccabili.** Nella card «Dove si trova», tocchi «Frigo sala» e ti si apre il menu di quel posto: venduta, scarico (rotta, omaggio, assaggio: esce senza contare come vendita), carico, conta. La conta chiede quante ce ne sono davvero lì e sistema la differenza da sola.

**I movimenti ora si leggono.** Prima erano un pannello chiuso con otto righe minuscole. Adesso sono aperti, divisi per giorno (Oggi, Ieri, lun 18 agosto), con l'ora, chi l'ha fatto, da che parte del sistema arriva il movimento e — la cosa che serve davvero in cantina — **quante bottiglie restavano dopo**. Sull'ultimo movimento c'è «annulla», anche a distanza di giorni.

**🥂 Apri in mescita** si fa dalla scheda, senza passare dalla carta staff.

**Chi può muovere le bottiglie:** tu e il sommelier. La sala vede la scheda in sola lettura, ma può ancora aprire e chiudere la mescita, che è servizio.

**Due cose che il telefono di proposito non fa**, per non sballare i numeri: non usa la rettifica (quella è un valore assoluto sul totale e non tocca i singoli posti: totale e somma degli scaffali finirebbero per non tornare più), e non sposta lo **scaffale a matrice**, che ha bisogno delle celle e quelle si scelgono dal gestionale.

**Testi più grandi e colori più decisi** su tutta la pagina: sotto le luci calde della cantina il grigio chiaro spariva.

---

## 2026-08-08 — Gift Card: i buoni regalo escono dall'Excel `[core]`

Nuova sezione **Clienti → 🎁 Gift Card**. Sostituisce il file Excel con cui i buoni venivano tenuti finora.

**Al banco è una cosa sola: digiti il codice e sai.** Campo grande in cima alla pagina, con il focus già dentro. Maiuscole, spazi e trattini non contano: `tg4kmp9xqd` trova `TG-4KMP-9XQD`. Il verdetto è a colori — verde spendibile con importo e intestatario, ambra se c'è qualcosa che non va (già usata il 3/5, scaduta il 12/7), rosso se il codice non esiste. Se è buona, un bottone **Scarica** e il campo si ripulisce da solo pronto per il prossimo, senza dover cliccare.

**Uso unico, come da tua scelta:** una card si emette, si scarica in un colpo, o si annulla. Niente residui parziali da rincorrere. Chi ha sbagliato al banco può farla riattivare da un admin, e l'operazione resta scritta nello storico con nome e ora.

**Due tipi di buono.** A **valore** (l'importo compare grande sul buono) o a **esperienza** ("Cena degustazione per due"), e in quel caso l'importo **non compare**: chi riceve il regalo non deve leggere quanto è stato speso per lui.

**I codici sono fatti per essere letti al telefono.** Formato `TG-4KMP-9XQD`, senza caratteri che si confondono a voce o a mano: niente `0/O`, `1/I/L`, `5/S`, `8/B`. In emissione il codice si può anche scrivere a mano, così i buoni già in circolazione si registrano com'erano.

**Il buono si stampa.** PDF A5 orizzontale con l'identità dell'osteria (non il brand del gestionale: quello resta sui documenti interni), leggibile anche fotocopiato in bianco e nero. Si scarica da solo appena emetti la card, e dall'elenco col bottone PDF.

**Un alert quando stanno per scadere**, riepilogativo una volta a settimana: sono soldi già incassati, la cosa utile è chiamare quella gente prima della scadenza, non ricevere dodici notifiche. Soglia (30 giorni) e destinatari da Impostazioni → Notifiche.

**Sulla cassa non tocca niente**, come deciso: né all'emissione né allo scarico. È un registro che dice quanto valore è ancora in giro (`valore_spendibile` nei numeri in testata), i corrispettivi li metti tu dove servono.

**I codici seguono la tua serie**: `B126-354`, cioè lettera del bollettario + anno + progressivo. Il progressivo prosegue da dove eri arrivato (353) e non si azzera a Capodanno; la lettera è un'impostazione che cambi tu quando cambi bollettario. In emissione vedi il numero che sta per uscire prima di confermare, e puoi sempre scriverne uno a mano.

**Lo storico dell'Excel è già dentro**, travasato una volta sola con la migrazione 167: **90 buoni**. Nessuna funzione di import nell'app — era un trasloco, non una feature.

**I buoni emessi prima del 2025 risultano scaduti** (scadenza al 31/12/2024): 56 card per 10.540 €. Restano **18 buoni spendibili per 2.285 €**. Se decidi di onorarne uno vecchio, dalla sua scheda sposti la scadenza e torna verde: non sono stati cancellati né annullati, solo messi fuori validità.

Restano fuori i 46 precedenti al 2024 e le 35 righe senza importo (le "BOX" e le celle vuote). Il taglio segue la **serie del codice, non la data**: `A125-330` è serie 2025 anche se la cella dice un altro anno. Serviva, perché la serie A124 è stata aperta a dicembre 2023 per i regali di Natale — filtrando per data si sarebbero persi 18 buoni ancora validi per 3.535 €. Dove l'importo mancava ma la descrizione diceva `deg 130`, il valore è stato dedotto e la cosa resta scritta nello storico della card. Le date scritte a mano sono state interpretate (`20/'5/2'23` → 20/05/2023), tranne quelle impossibili come `29/02/2023`, segnalate invece che inventate.

Clienti 3.0 → 3.1. Migrazioni 166 (config alert) e 167 (storico). Doc: [modulo_clienti_crm.md](modulo_clienti_crm.md) §16.

---

## 2026-08-08 — Il widget vini diventa il selettore del riordino `[core]`

Il widget «vini attivi in carta senza giacenza» era una lista da guardare. Ora è il punto dove si decide cosa ordinare, e i flag che premi hanno conseguenze.

**Chi entra nella lista non è più "giacenza a zero" ma la copertura in giorni.** La giacenza divisa il consumo delle ultime settimane dice quanti giorni di scorta restano: sotto 21 (configurabile) il vino compare. Una bottiglia sola di un vino che si vende 3 volte al mese è un buco fra dieci giorni ed è un alert; una bottiglia sola di un vino fermo da mesi è la sua giacenza normale e resta fuori. Sui dati del 08/08: 60 vini segnalati, di cui 6 in esaurimento; 116 vini con una bottiglia sola ma fermi correttamente ignorati.

**I flag ora fanno qualcosa.** 📦 *Ordinato* mette il vino nella bozza d'ordine del suo fornitore con la quantità suggerita, pronto da riprendere in `/vini/ordini` (senza sovrascrivere una quantità già scelta a mano). 📝 *Da ordinare* colora la riga nel widget riordini per fornitore e nella pagina Ordini. 🗓️ *Annata esaurita* e ⛔ *Non ricomprare* fanno sparire il vino da tutte le liste di riordino.

**Colori coerenti su tutte le viste** e ogni riga porta i due numeri che servono a decidere: giacenza e copertura (`🍷 2 bt · ~9gg`). Il banner è rosso se c'è un vino esaurito, ambra se è solo riordino preventivo.

Nuova soglia in **Impostazioni Vini → Widget e soglie → 🛒 Widget riordino**. La migrazione 165 rende configurabili anche le 4 impostazioni ordini di O5, che esistevano nel codice ma non comparivano nella UI.

Vini 3.80 → 3.81. Doc: [modulo_vini_ordini.md](modulo_vini_ordini.md) §RD.1.

**Il widget «Riordini per fornitore» è stato assorbito dalla pagina Ordini (3.84).** Faceva la stessa cosa di `/vini/ordini` sugli stessi dati, ma senza carrello, invio né storico: due liste per lo stesso lavoro. Le tre cose che aveva in più — e che servono col rappresentante davanti — sono ora nella pagina: il **prezzo di listino si modifica cliccandolo** (con storico prezzi automatico), il bottone **🗓️ nuova annata** crea la bottiglia dell'annata nuova e la mette subito in bozza, e la lista si può **ordinare** per urgenza, ritmo, giacenza, listino o date. I vini messi da parte (annata esaurita, non ricomprare) stanno in una sezione «Messi da parte» chiusa, per quando il rappresentante chiede "e questo non lo prendi più?". In dashboard resta il blocco **📦 Ordini** con i distributori che hanno lavoro in sospeso: un click e sei sul fornitore giusto. La dashboard carica 940 righe in meno (25 → 19 ms).

**Il Monitor ora ti dice se c'è l'annata nuova (3.83).** Dieci vini su 48 erano falsi allarmi: non mancava il vino, era finita quell'annata — e la vendemmia dopo era già in cantina, in carta, con le bottiglie (il Valcalepio Lyr 2022 a zero, la 2023 con 30 bt). Ora sulla riga compare `➡️ 2023 in cantina · 30 bt`, cliccabile per aprire la bottiglia nuova, più `📥 comprato ~14 mesi fa` per capire se conviene farsi portare direttamente l'annata nuova dal rappresentante. Restano in lista finché non li marchi tu «Annata esaurita».

**Aggiornamento in giornata (3.82):** flaggare «📝 Da ordinare» non lasciava il vino in lista — adesso il widget mostra **solo i vini su cui non hai ancora deciso** e sia *Da ordinare* sia *Ordinato* mettono il vino nella bozza del fornitore. Quello che decidi resta a schermo in verde sotto «Sistemati adesso» col nome del fornitore e le bottiglie, e sparisce al prossimo aggiornamento; se ri-clicchi il flag lo togli anche dal carrello.

---

## 2026-08-07 — Menu Estate 2026 tradotto in cinque lingue `[locale:tregobbi]`

Il motore i18n aveva la carta vuota. Ora ha i testi: **EN, FR, ES, DE, UK**, revisionati da madrelingua, per l'edizione lug/ago/set 2026.

### ➕ Aggiunto
- **Mig 164** (`TRGB_SPECIFIC`): seed di `menu_translations`. **44/44 publications e 2/2 degustazioni abbinate, 400 righe** (80 per lingua). Tutte con `rivisto = 0`, da approvare dal tab Traduzioni.
- `locali/tregobbi/seeds/menu_traduzioni_lug_set_2026.py` + i **sorgenti** in `sorgenti_menu_lug_set_2026/`: se cambia la carta si rigenera con `costruisci_seed.py`, non si edita a mano.

### Le tre discrepanze fra cartaceo e DB, e come sono state risolte
1. **Tag dietetici** `(NG)`/`(NL)` e traduzioni: nel cartaceo stanno nel titolo, a DB no. Tolti da chiave e valore.
2. **`(prezzo per 2 persone)`** nel titolo: a DB è già in `prezzo_label`. Tolto dal titolo e **riusato** per tradurre `prezzo_label` (*45 (price for two)*, *45 (Preis für 2 Personen)*…).
3. **`PRIMO PIATTO`** vs **`Primo piatto bambini`**: il cartaceo abbrevia. Mappa esplicita.

### Note tecniche
- **`da 14 a 26`** dei piatti del giorno non era tradotto nel seed (lì il prezzo è una stringa condivisa fra lingue): le versioni sono state prese **dai PDF consegnati**, non inventate. Un `prezzo_label` nuovo non coperto viene segnalato a video dalla migrazione.
- **`<i>...</i>`** nei due testi tedeschi viene strippato: React stamperebbe il markup come testo. Niente renderer HTML su una pagina pubblica senza auth per due corsivi.
- `ON CONFLICT DO NOTHING` + `rivisto=0`: rilanciare la migrazione **non** sovrascrive le correzioni fatte a mano dal backoffice — verificato.

### ⚠️ Debito dichiarato
`(NG)`/`(NL)` vogliono dire *senza glutine* / *senza lattosio*: sono un "adatto a", non allergeni presenti. A DB non c'è un campo per questa informazione e il titolo italiano non la porta, quindi è stata tolta ovunque per non avere due carte diverse. Il digitale resta alla pari con l'italiano di oggi ma **più povero del cartaceo**: un celiaco col QR non trova quello che vede sul menù di carta. Da modellare come campo dedicato.

### File
`app/migrations/164_seed_menu_traduzioni_tregobbi.py` (nuova), `locali/tregobbi/seeds/menu_traduzioni_lug_set_2026.py` (nuovo) + `sorgenti_menu_lug_set_2026/` (4 file), `docs/modulo_menu_carta.md` (§ 11.7).

---

## 2026-08-07 — Menu Carta multilingua: il menù dell'ospite in sei lingue `[core]`

La pagina che il cliente apre col QR al tavolo esisteva solo in italiano. Ora parla **it, en, fr, es, de, uk**, con un solo QR in sala: la lingua la sceglie l'ospite.

### ➕ Aggiunto
- **`menu_translations`** (mig 163): una tabella sola che traduce qualsiasi riga del modulo — piatti, degustazioni, edizioni. Chiave `(entita, entita_id, lang, campo)`, più `rivisto` per distinguere ciò che Marco ha approvato da ciò che è entrato con un seed.
- **`app/services/menu_i18n_service.py`**: motore i18n generico (normalizzazione lingua, lettura in blocco, fallback) + dizionario statico delle etichette di sezione, con gemello `frontend/src/config/menuI18n.js`.
- **`?lang=`** su `GET /menu-carta/public/today`. Sull'endpoint esistente, non su uno parallelo.
- **Selettore lingua** su `/carta/menu`: sei sigle testuali in header. Lingua iniziale da `?lang=` in URL → `localStorage` → lingua del telefono → italiano.
- **Tab Traduzioni** nel dettaglio edizione: italiano a sinistra in sola lettura, lingua a destra editabile, copertura per lingua ("EN 48/89"), filtri, checkbox *Approvata*, salvataggio massivo.
- **`GET/PUT /menu-carta/translations/`** e **`GET /menu-carta/translations/coverage/`**.

### 🐛 Corretto
- **I dolci non si vedevano dal QR.** `SEZIONI_ORDINE` nella pagina pubblica non era stata aggiornata quando la sezione 'dolci' è nata (2026-07-19): 5 dolci in carta erano invisibili al cliente da tre settimane, mentre backoffice e PDF li mostravano regolarmente. L'ordine sezioni ora è uno solo e vive in `menuI18n.js`.

### Le scelte che contano
1. **Tabella, non colonne.** Sei lingue × quattro campi sarebbero state 24 colonne su `menu_dish_publications` e un `ALTER TABLE` su DB live a ogni lingua nuova. Con la tabella, aggiungere l'ucraino è un INSERT.
2. **Fallback a cascata, sempre.** Manca la traduzione di un piatto? L'ospite legge l'italiano. Non è un errore ed è per questo che il motore si può pubblicare prima dei testi. Verso il tavolo non esce mai una riga vuota.
3. **Retrocompatibilità verificata.** Le traduzioni si scrivono dentro i campi di sempre (`titolo_override`, …), non in campi paralleli: chi chiama `public/today` senza `lang` riceve una risposta **identica** a prima (confronto JSON serializzato), e il frontend non ha dovuto imparare regole nuove.
4. **Selettore: bandiera + sigla**, mai la bandiera da sola — su Windows le emoji bandiera non renderizzano, e lo screen reader deve leggere *Français*, non "bandiera della Francia". Sul pulsante ucraino la sigla è **UA** e non "UK": accanto a 🇺🇦 chiunque leggerebbe United Kingdom, benché `uk` sia il codice ISO dell'ucraino. Il codice interno resta `uk`; `?lang=ua` è accettato come alias.
5. **Il nome delle degustazioni resta italiano.** *"Fidati dell'oste"* è la firma della casa; è il sottotitolo, discorsivo, a essere tradotto e a spiegare il percorso.
6. **Traduzione svuotata = cancellata**, così si torna al fallback italiano invece di stampare una riga bianca.

### Note tecniche
- Il **clone di un'edizione** porta con sé le traduzioni: senza, ogni cambio di carta stagionale butterebbe via sei lingue di lavoro sui piatti riportati.
- `entita_id` è polimorfico → nessuna FK possibile → **cleanup orfani esplicito** su delete di publication / degustazione / edizione.
- `?lang=` non riconosciuto → italiano, mai un errore: un QR stampato male non deve dare 400 a un ospite seduto.
- Il **PDF stampabile resta italiano** (non toccato). `CartaClienti` (vini & bevande) ha la stessa esigenza: sessione separata.

### File
`app/migrations/163_menu_carta_i18n.py` (nuova), `app/services/menu_i18n_service.py` (nuovo), `app/routers/menu_carta_router.py`, `frontend/src/config/menuI18n.js` (nuovo), `frontend/src/pages/public/CartaMenuPubblica.jsx`, `frontend/src/pages/cucina/MenuCartaDettaglio.jsx`, `frontend/src/config/versions.jsx` (menuCarta 1.2→1.3), `docs/modulo_menu_carta.md` (§ 11).

---

## 2026-08-03 — Vini: "Cantina da iPhone" fase 1 «trova la bottiglia» `[core]`

Prima pagina mobile-first del modulo vini, per l'uso col telefono in mano tra gli scaffali (V.9 fase 1). Solo consultazione, nessuna scrittura.

### ➕ Aggiunto
- **`CantinaMobile.jsx`** (nuova; route `/vini/cantina-mobile` + `/:id`, ProtectedRoute sub=magazzino): finder «trova la bottiglia» con modo **Cerca** (ricerca testo + **filtro per categoria di locazione**: Scaffali / Frigo / Matrice) e modo **Per scaffale** (vista inversa: cosa contiene ogni posto). Le righe aprono una **scheda mobile read-only**: identità, «Dove si trova» in evidenza con **griglia matrice** (posizione parsata da `LOCAZIONE_3`), anagrafica e movimenti collassabili.
- Voce **📱 Cantina mobile** in `ViniNav`.

### Note tecniche
- **Zero modifiche backend**: riusa `GET /vini/v2/bottiglie/?only_positive_stock=true` (tutte le bottiglie in giacenza, non solo carta), `GET /vini/v2/bottiglie/{id}` e `GET /vini/magazzino/{id}/movimenti`.
- Solo bottiglie fisicamente presenti (giacenza > 0). Righe → scheda mobile, non quella gestionale densa. Base per le fasi 2 (+/− giacenze) e 3 (conta inventario).

### File
`frontend/src/pages/vini/CantinaMobile.jsx` (nuova), `frontend/src/App.jsx` (lazy+route), `frontend/src/pages/vini/ViniNav.jsx` (tab), `frontend/src/config/versions.jsx` (vini 3.79→3.80), `docs/modulo_vini.md`, `docs/roadmap.md` (V.9 fase 1).

---

## 2026-08-03 — Mattone M.J: pubblicare i PDF sul sito senza client FTP `[core]`

Marco: *"se devo aggiornare un menu sul sito possiamo farlo da app?"*. Il sito è un WordPress, ma menu del pranzo e carta vini non stanno nel CMS: sono file statici in `/privata/` sull'hosting Aruba, caricati a mano via FTP. Il PDF lo generava già l'app — mancava solo l'ultimo metro.

### Aggiunto
- **`app/services/ftp_publish_service.py`** (mattone M.J): prende dei bytes e li mette sull'FTP. `ftplib` da standard library, zero dipendenze nuove. Config in `.env` sul VPS, riletta a ogni chiamata.
- **Bottone "Pubblica sul sito"** nel compositore Pranzo e in Impostazioni Vini → Carta, con la data dell'ultima pubblicazione riuscita accanto (`PubblicaSulSito.jsx`, riusabile).
- **`/pubblicazione/stato|test|storico`** per verificare la connessione senza pubblicare niente.

### Le tre scelte che contano
1. **Upload atomico**: si carica su un temporaneo e si fa RENAME solo a trasferimento finito. Se cade la linea, sul sito resta il PDF vecchio **integro** — mai un file troncato davanti ai clienti. Testato: con il server FTP irraggiungibile a metà, il file pubblicato resta quello buono.
2. **Nome remoto fisso** (`menu-pranzo.pdf`, `carta-vini.pdf`): il link su WordPress si mette una volta e non si tocca più. Era la condizione per rendere la cosa davvero automatica.
3. **Solo la carta CLIENTE è pubblicabile.** `/vini/carta/pdf-staff` è interna e non ha nessun endpoint di pubblicazione: un PDF con i dati interni su un server pubblico non deve poter succedere per distrazione.

### Corretto in review (prima del push)
Una review avversariale sul codice appena scritto ha trovato due cose che sarebbero diventate incidenti:

- **Il "rollback" cancellava il file vivo.** Se il server rifiutava il RENAME, la prima stesura cancellava la destinazione e ritentava: quando il rifiuto non era "file già esistente" ma permessi o quota, il link del sito restava a **404**, in silenzio. Ora prima di toccare qualsiasi cosa si scarica in memoria il PDF pubblicato, e se la promozione fallisce lo si rimette su. C'è un test che simula esattamente questo server ostile.
- **`FTP_TLS=auto` poteva rispedire la password in chiaro.** Il fallback copriva anche il login, non solo la negoziazione TLS: una password sbagliata su un server che *supporta* TLS faceva riconnettere in cleartext e ritrasmettere la password vera. Ora il fallback scatta solo sul comando `AUTH`.
- Inoltre: notifica di fallimento che non sarebbe mai arrivata (`dest_ruolo="admin"` mentre Marco è `superadmin` — stesso inciampo già documentato in `turni_service.py`); `static/carta_vini.pdf` condiviso da tutte le richieste, che una generazione concorrente poteva riscrivere **mentre** la pubblicazione lo leggeva; host e utente FTP visibili a qualsiasi utente loggato; "Prova connessione" che diceva OK anche con un utente FTP in sola lettura (ora scrive una sonda e la cancella).

### Falla pre-esistente chiusa per strada
`static/` è servito **senza autenticazione**: la carta vini **staff** ci veniva scritta come `carta_vini_staff.pdf` ed era scaricabile da chiunque ne indovinasse l'URL. L'audit A4 del 2026-07-12 aveva protetto l'endpoint, non il file. Ora carta cliente e staff ritornano bytes nella risposta HTTP e non lasciano niente su disco. **Sul VPS vanno cancellati i due file residui** in `static/`.

### Note
- `FTP_TLS=auto` prova FTPS e, se l'hosting non lo supporta, ricade su FTP in chiaro — **la password viaggia leggibile**. Se Aruba accetta FTPS, mettere `FTP_TLS=1` (con `1` un server senza TLS viene rifiutato invece di ripiegare).
- Fallimento → notifica M.A agli admin: una pubblicazione fallita in silenzio è peggio di una fallita.
- Se davanti al sito c'è una cache/CDN, il PDF nuovo può restare invisibile per un po': è fuori dal controllo dell'app.

---

## 2026-08-03 — Ordini: il bottone per annullare `[core]`

Marco: *"come si annullano gli ordini"*. Non si annullavano: l'endpoint `POST /vini/ordini/{id}/annulla`, la funzione `annulla()` e lo stato `annullato` (disegnato nella mappa STATI e già incluso nel filtro dello storico) c'erano dalla 3.75 — **mancava il bottone**. Gli ordini si potevano solo ricevere, mai disdire, e i due travasati da aprile/maggio restavano lì per sempre.

### Aggiunto
- **`⛔ Annulla`** sulle card degli ordini in viaggio, accanto a "📥 È arrivato", con conferma che dice cosa succede: l'ordine resta nello storico, **le giacenze non vengono toccate** (la merce non è mai arrivata). Il vino torna disponibile in "da ordinare" senza il badge "già ordinate", perché quello conta solo gli ordini aperti.
- Guard sul ri-annullamento: senza, un secondo annullamento riscriveva `data_chiusura` e lo storico avrebbe detto che l'ordine è stato annullato oggi invece che allora.

### Lezione
Endpoint, modello e persino lo stile del badge di stato erano pronti: sembrava fatto. Vale la pena, a fine sessione, ripercorrere ogni stato del modello e chiedersi **da quale click ci si arriva** — `annullato` non era raggiungibile da nessuno.

---

## 2026-08-02 (quater) — Rinominare un distributore: completare il cascade `[core]`

Marco: *"se modifico in quella tabella, modifico anche le anagrafiche sui singoli vini?"* — chiedendo del caso "nome distributore sbagliato". Sì per `nome` e `rappresentante_nome`, no per tutto il resto. Ma provandolo sono venuti fuori due punti scoperti.

Il cascade (`sync_bottiglie_from_fornitore`) raggiunge le bottiglie **solo** via `madre_id → vini_madre.fornitore_id`. Restavano indietro:

1. **Le bottiglie orfane** — hanno `DISTRIBUTORE` scritto a mano ma nessuna madre agganciata (2 su 1275 al 2026-08-02): conservavano il nome vecchio.
2. **Gli ordini ancora aperti** — `vini_ordini.fornitore_nome` è uno snapshot e la pagina Ordini raggruppa per nome: dopo la rinomina il carrello restava intestato al nome vecchio, **separato dai suoi vini**, come due distributori distinti in colonna.

### Aggiunto
- **`vini_anagrafiche_sync.propaga_rinomina_fornitore()`**, chiamata dal `PATCH /fornitori/{id}` quando cambia il `nome`. Sistema le orfane con quel nome e riallinea gli ordini in stato `bozza`/`inviato`/`parziale`.

**Gli ordini `chiuso` e `annullato` NON vengono toccati**: sono documenti storici, devono restare con il nome che avevano il giorno in cui sono stati fatti. È la stessa ragione per cui `descrizione` e `prezzo_unit` sulle righe sono snapshot.

### Disallineamenti trovati nei dati (da sistemare a mano, 2 righe)
Bottiglie il cui `DISTRIBUTORE` non combacia col fornitore della loro madre — restano fuori da qualsiasi cascade, per costruzione, e producono un gruppo fantasma nella pagina Ordini:

| id | vino | sulla bottiglia | dalla madre |
|----|------|-----------------|-------------|
| 1034 | Franciacorta DOCG Blanc de Blanc | `Emanuele Poloni` | `Emanuele Polloni` |
| 1313 | Salento IGT Calafuria | `SOGEGROSS` | `Emanuele Poloni` |

Il primo è il doppione anagrafico già noto. Il secondo è una scelta che spetta a Marco: la Calafuria si compra da SOGEGROSS o da Poloni? Non la decide il codice.

---

## 2026-08-02 (ter) — Distributori: flag "attivo" `[core]`

Marco: *"aggiungi un flag in anagrafica sui fornitori «attivo» così posso togliere il flag a quelli inattivi da cui non sto comprando"*. In cantina restano i vini di distributori con cui non si lavora più: le loro bottiglie continuavano a comparire fra i "da ordinare" e a occupare la colonna dei fornitori, che ha 38 nomi.

### Aggiunto
- **Migrazione 160** — `vini_fornitori.attivo INTEGER NOT NULL DEFAULT 1`. Tutti i distributori esistenti nascono attivi: disattivare è una scelta esplicita, non qualcosa che decide una migrazione.
- **Interruttore in Anagrafiche → Distributori** — colonna "Attivo", un click, nessuna conferma (è reversibile). Le righe non attive restano in lista in grigio barrato: l'anagrafica è l'archivio. Nuovo KPI "Non attivi" e filtro "Solo attivi".
- **Pagina Ordini** — i distributori non attivi sono nascosti; checkbox "Mostra anche quelli non attivi" per riaverli.

### Nota di progetto
Un distributore non attivo **resta visibile nella pagina Ordini se ha un ordine ancora aperto**, in fondo alla lista e in corsivo. Nasconderlo renderebbe quell'ordine irraggiungibile da qualsiasi schermata — esattamente l'errore che i pending orfani hanno appena fatto pagare con la migrazione 159.

Un flag e non una cancellazione: i vini restano collegati al loro distributore (lo storico ordini deve restare leggibile) e riattivarlo è un click. `attivo` non è denormalizzato sulle bottiglie, quindi non fa partire il cascade sync.

---

## 2026-08-02 (bis) — Ordini ai fornitori: il modello vero, dal carrello al WhatsApp `[core]`

Marco: *"tutto, nell'ordine che ti è più semplice, iniziamo oggi finiamo oggi"*. Fatte O3, O4, O5 e O6 del piano ([modulo_vini_ordini.md](modulo_vini_ordini.md)); O2 assorbito in O6 per non costruire due volte la stessa UI; O7 rimandata su indicazione di Marco.

Da oggi **un ordine esiste come documento**: ha un fornitore, uno stato, una data di invio, delle righe con quantità ordinata e ricevuta, e non sparisce quando la merce arriva. Prima esisteva solo una riga pending per vino, cancellata alla conferma d'arrivo — di quello che era stato ordinato non restava niente.

### Aggiunto
- **Migrazione 158** — `vini_ordini` (testata: fornitore, stato `bozza/inviato/parziale/chiuso/annullato`, canale, date) + `vini_ordini_righe` (con `qta_ricevuta` per riga, che è l'unico modo di gestire un arrivo parziale). `fornitore_nome` denormalizzato e `descrizione`/`prezzo_unit` come snapshot: un ordine è un documento storico, deve restare leggibile anche se il vino viene cancellato o il listino cambia.
- **Migrazione 159** — travaso dei pending residui (2 righe) in ordini `inviato` e svuotamento della vecchia tabella. **Anticipata rispetto al piano**: vedi Note oneste.
- **`app/models/vini_ordini_db.py`** — bozza per fornitore, risoluzione del fornitore con tre livelli di fallback, ricezione atomica (riga + giacenza + movimento `CARICO` + reset `STATO_RIORDINO` + ricalcolo stato testata in una transazione sola).
- **`app/routers/vini_ordini_router.py`** (prefix `/vini/ordini`) — lettura per chiunque sia loggato, scrittura gated `is_vini_manager`.
- **Pagina `/vini/ordini`** (`OrdiniVini.jsx`, tab "📦 Ordini") — master-detail fornitore-centrica: a sinistra i distributori con quanto c'è da ordinare, a destra il fornitore scelto con da-ordinare (qta suggerita precompilata, ritmo di vendita, ricerca, filtro tipologia), carrello con totale €, invio WhatsApp, ordini in arrivo con badge "fermo da N giorni", e **storico ordini con il lead time reale** — il dato che prima non esisteva.
- **Template WhatsApp configurabile** in `vini_widget_settings` (`ordine_wa_template`, `ordine_wa_riga_template`, `ordine_wa_locale`) + soglia `ordine_fermo_alert_giorni`. Il messaggio è modificabile nel modale prima di partire.

### Modificato
- **`DashboardVini.jsx`** — i due widget sovrapposti non compongono più ordini: `openOrdine` porta alla pagina nuova, sul fornitore giusto (`?fornitore=`). Aggiunto un riepilogo cliccabile in testa. Tenere due sistemi d'ordine vivi sugli stessi vini significava poter ordinare — e caricare — due volte la stessa bottiglia.
- **`ViniNav.jsx`**, **`App.jsx`**, **`main.py`**, **`core/moduli/vini/module.json`**, **`versions.jsx`** (vini 3.74 → 3.75), **`modulo_vini.md`** (tabella endpoint).

### Note oneste
- **Il travaso dei pending (159) era pianificato per dopo, l'ho anticipato.** La review avversariale ha mostrato che la convivenza dei due sistemi era il rischio più grosso del blocco: un vino con pending aperto ha `STATO_RIORDINO='0'` e ricompariva nella lista "da ordinare" senza alcun segnale, e confermando l'arrivo da entrambe le parti la giacenza veniva incrementata due volte. Erano 2 righe e 3 bottiglie: rimandare costava più che farlo.
- **Il codice del vecchio modale ordine in `DashboardVini.jsx` è morto ma è ancora lì** (~145 righe). Toglierlo nello stesso push di due migrazioni sarebbe stato il blocco accoppiato che si è già pagato caro. Censito in [inventario_pulizia.md](inventario_pulizia.md).
- **Gli endpoint pending sono ancora senza gate di ruolo** e conferma-arrivo tocca la giacenza. La tabella ora è vuota, ma finché esistono restano l'unica scrittura non gated sulle giacenze.
- **Doppione in anagrafica**: `Emanuele Poloni` e `Emanuele Polloni` sono due fornitori distinti (20 e 27 vini). Il codice ora regge il disallineamento, ma i due vanno fusi.
- Testato end-to-end su copia del DB di produzione: bozza → invio → arrivo parziale → completamento → chiusura, con giacenze e movimenti verificati. **Nessun build** (il frontend è servito da Vite, non si compila); verifica con `@babel/parser`.

---

## 2026-08-02 — Ordini vini: piano O1–O7 + contatti distributori `[core]`

Marco: "rivediamo un attimo i riordini per fornitore, devo avere un modo per lavorarci meglio". La ricognizione ha trovato tre buchi: **non esiste il concetto di ordine** (solo una riga pending per vino, `UNIQUE(vino_id)`), **non esiste storico** (`conferma_arrivo_ordine_pending()` cancella il record quando la merce arriva), e **due widget della dashboard fanno lo stesso lavoro**. Piano completo a fasi in [`modulo_vini_ordini.md`](modulo_vini_ordini.md).

Marco ordina in due situazioni, entrambe centrate sul fornitore e non sul vino: col rappresentante davanti, o mandando un messaggio WhatsApp. Da lì l'ordine delle fasi.

### Aggiunto
- **`docs/modulo_vini_ordini.md`** — doc canonico: diagnosi, ricognizione dati, modello `vini_ordini` + `vini_ordini_righe`, fasi O1–O7, fuori scope dichiarato, 4 domande aperte.
- **Modalità contatti (O1)** in Anagrafiche > Distributori — `rappresentante_nome`, telefono ed email editabili **inline in tabella**: `Invio` salva e scende alla riga sotto, `Esc` annulla, salvataggio ottimistico con rollback. Barra di completezza e filtro "Solo senza telefono". Serve a riempire i 40 contatti in una seduta.

### Modificato
- **`app/routers/vini_anagrafiche_router.py`** — `PATCH /fornitori/{id}` non lancia più il cascade sync quando il patch tocca solo campi non denormalizzati sulle bottiglie. Del fornitore solo `nome` (→ `DISTRIBUTORE`) e `rappresentante_nome` (→ `RAPPRESENTANTE`) finiscono sulle bottiglie: patchare un telefono riscriveva comunque tutte le bottiglie di tutti i vini madre di quel distributore. Aggiunto anche il corto circuito sul PATCH a corpo vuoto.
- **`app/services/vini_anagrafiche_sync.py`** — esportata `FORNITORE_CAMPI_DENORMALIZZATI`, accanto alla funzione che la determina: il router la importa invece di riscriversela.
- **`versions.jsx`** — vini 3.73 → 3.74. **`docs/index.md`** — riga per la pagina nuova.

### Il dato che ha deciso l'ordine delle fasi
L'invio ordini via WhatsApp era fermo dal 2026-04-24 come "punto 7 differito" perché mancava il telefono del rappresentante. Il campo **esiste dalla migrazione 125** — ma la ricognizione sul DB dice **0 fornitori su 40 lo hanno compilato**. Non era più un problema di schema, era data entry: da qui O1 come prima fase invece che come rifinitura. Nella stessa ricognizione: 1273 bottiglie su 1275 risolvono `bottiglia → madre → fornitore_id` (99,8%) e tutti e 40 i distributori testuali matchano `vini_fornitori.nome`, quindi nessun lavoro di riconciliazione anagrafica prima di partire.

### Note oneste
- **Nessun build da lanciare**: il frontend in produzione è servito da Vite (`trgb-frontend`), `frontend/dist/` non è tracciato e il post-receive fa `npm install` solo se cambia `package.json`. Verifica fatta con `@babel/parser` (sintassi + identificatori non risolti); un import rotto si vedrebbe comunque solo a runtime nel browser, quindi conviene aprire la pagina Distributori subito dopo il push.
- Il telefono si salva **come lo si scrive**, non normalizzato: `buildWaLink()` normalizza già al momento dell'uso, e un numero leggibile vale più di uno canonico. La cella segnala con `⚠️` i numeri che `normalizePhone()` non sa interpretare.
- O2–O7 non sono iniziate. Le 4 domande aperte in fondo al piano vanno chiuse prima di O4 — in particolare se il totale € dell'ordine va calcolato sul listino o sul netto scontato.

---

## 2026-08-03 (ter) — Multi-reparto: chi lavora in sala e in cucina (mig 162) `[core]`

Marco: «c'è un caso particolare (io) che posso lavorare sia in sala che in cucina — prevedi la possibilità di flaggare da quel menu in modo da utilizzare in entrambi gli orari».

Il flag da solo non bastava, e il motivo è il pezzo interessante: **il foglio di un reparto mostrava i turni delle PERSONE del reparto, non i turni DEL reparto**. Il turno non sapeva dove appartenere, lo si deduceva da chi lo faceva. Con una persona in due reparti sarebbero comparsi tutti i suoi turni in entrambi i fogli, con le ore contate due volte.

La chiave era già nei dati: i tipi turno (`SALA-PRANZO`, `CUCINA-CENA`…) portano il reparto in `turni_tipi.ruolo`, che combacia con `reparti.codice`. Quindi ora il foglio filtra per il reparto **del turno**.

### Aggiunto
- **Migrazione 162** — tabella `dipendenti_reparti` con i reparti IN PIÙ (`reparto_id` resta il principale: non si duplica, due posti che dicono la stessa cosa divergono).
- **Anagrafica** — caselle "Lavora anche in", una per reparto diverso dal principale.
- **`turni_service`** — due costanti SQL condivise (`SQL_DIP_*_DEL_REPARTO`, `SQL_TURNO_DEL_REPARTO`) applicate a tutte le 8 query che dicevano `d.reparto_id = ?`: foglio settimana, vista mese, copia settimana, crea/applica template, pubblica settimana, riepilogo WhatsApp, assenze.

### Retrocompatibilità
La regola sul turno ha una rete di sicurezza: se il tipo del turno non appartiene a nessun ALTRO reparto della persona, il turno resta dove stava. Così a chi ha un reparto solo non sparisce niente dal foglio, anche se qualcuno gli aveva assegnato un turno di un altro reparto. Verificato sui dati reali: 582 turni cucina e 457 sala, nessun disallineamento.

### Verifica
Test end-to-end su copia del DB: prima Marco (cucina) con un turno di sala lo vedeva comparire **nel foglio cucina** — sbagliato, ed era così anche prima di questa modifica; dopo, compare in entrambi i fogli e il turno di sala sta nel foglio sala, quello di cucina in cucina, con i conteggi degli altri invariati.

---

## 2026-08-03 (bis) — Canale email configurabile dal gestionale `[core]`

Marco: «non possiamo configurarli dal gestionale in modo che in altre installazioni possano gestirli dalla configurazione? e scrivere dal gestionale in env?». Sì alla prima parte, no alla seconda.

**Perché non si scrive nel `.env` dall'app:** le variabili d'ambiente si leggono all'avvio, quindi ogni salvataggio richiederebbe un restart del backend — che è la finestra in cui i DB SQLite si sono già corrotti — e daremmo al processo web il permesso di riscrivere il file che contiene *tutti* gli altri segreti.

### Aggiunto
- **`app/routers/email_router.py`** (`/email/config/`, `/email/test/`, solo admin) + tab **📧 Email** in Impostazioni Sistema. Host, porta, utente, password, mittente, nome mittente e **destinatario dell'email di prova**, con il bottone che la manda davvero.
- **`email_service`** ora legge la config da `email_settings.json` nella cartella dati **del locale** — quindi ogni installazione ha la sua casella senza toccare il server — con il `.env` come fallback campo per campo: chi era già configurato così continua a funzionare.
- **Password cifrata** (Fernet, `cryptography` già presente via python-jose). La chiave sta in `TRGB_SECRET_KEY` nel `.env`: i DB e i file dati finiscono nei backup e i backup escono dalla macchina, la chiave no. Se manca, il salvataggio si rifiuta e restituisce la riga pronta da incollare. La password **non torna mai** dall'API: la UI mostra "impostata" e può solo sostituirla.

---

## 2026-08-03 — Un solo flag per gli intermittenti (mig 161) `[core]`

Marco: «in anagrafica avevamo già previsto il flag "trasmissione dati telematici" che era quello che intendevo per contratto intermittente». Due caselle per la stessa cosa prima o poi divergono, e chi resta spuntato solo di là sparisce dalle comunicazioni senza che nessuno se ne accorga.

- **Migrazione 161** — travaso `trasmissione_telematica = 1` → `intermittente = 1` (al momento 4 persone, tutte `a_chiamata` e con CF). La colonna vecchia **non viene rimossa**: niente DDL distruttivo in produzione, semplicemente non la legge né la scrive più nessuno.
- **`dipendenti.py` e `DipendentiAnagrafica.jsx`** — `trasmissione_telematica` sparisce da modello, query, payload e form. Resta la sola casella "Contratto intermittente".

Sopravvive `intermittente` e non il nome vecchio perché dice cosa *è* (contratto ex art. 15) invece del mezzo con cui lo si comunica, ed è il campo su cui girano service, checker M.F, router e documentazione.

---

## 2026-07-30 — Intermittenti: le chiamate si comunicano dai turni `[core]`

Marco: "aggiungiamo un flag intermittenti… il mattone email va fatto". Le chiamate dei lavoratori intermittenti **non venivano comunicate a nessuno**: ogni giornata omessa e' una sanzione da 400 a 2.400 EUR, e una giornata passata non e' piu' sanabile perche' la comunicazione e' per definizione preventiva.

Del tracciato XML del modello UNI-Intermittenti **non esiste alcuna specifica pubblica**: ne' XSD, ne' documentazione. E' stato ricavato dal modulo PDF del commercialista, che e' un XFA Adobe: il bottone "Genera XML e invia via email" fa `<submit format="xml">`, quindi l'allegato che parte e' il packet `datasets` dell'XFA. Struttura, formato date e regole di validazione sono documentati in [`modulo_intermittenti.md`](modulo_intermittenti.md).

### Aggiunto
- **`app/services/uni_intermittenti_service.py`** — raccoglie le giornate degli intermittenti dai turni CONFERMATO, compatta i giorni **strettamente consecutivi** in periodi (chi lavora lun-mer-ven ha tre righe: un periodo dichiarerebbe come lavorati anche i riposi), spezza in moduli da 10, genera l'XML, valida con le stesse regole del JavaScript interno del modulo, invia, archivia allegato + `.eml` con hash.
- **`app/services/email_service.py`** — mattone M.D, strato basso: SMTP da `.env`, allegati, esito come dato (non eccezione), `.eml` per la prova, email di prova.
- **`app/routers/intermittenti_router.py`** (prefix `/intermittenti`) — preview, invio con `dry_run`, registro, download allegato, annullamento, settings, configurazione lavoratori, test email. **Le righe le ricalcola sempre il server dal periodo:** il client dice quale periodo, non cosa dichiarare al Ministero.
- **`frontend/src/pages/dipendenti/Intermittenti.jsx`** + tab nella nav dipendenti + rotta `/dipendenti/intermittenti`.
- **Checker M.F `intermittenti_non_comunicati`** — avvisa se un turno di intermittente entro 48h non e' comunicato. E' questo, piu' dell'invio, che protegge dalla sanzione.
- **Migrazione 156** — `dipendenti.intermittente` (flag NUOVO: `a_chiamata` significa gia' "extra del turismo pagato a ore", riusarlo sarebbe stato semantic drift), `dipendenti.codice_comunicazione`, `dipendenti_uni_comunicazioni` + `_righe`, seed settings e `alert_config`.

### Modificato
- **Configurazione spostata in Impostazioni** (richiesta di Marco): i dati del datore, il destinatario e lo stato SMTP stanno in **Impostazioni → Intermittenti** (`DipendentiImpostazioni.jsx`, nuova sezione in sidebar); il **flag intermittente, il codice fiscale e il codice comunicazione sono in Anagrafica**, sulla scheda del dipendente. La pagina Intermittenti resta con due schede: da comunicare e registro.
- **`app/routers/dipendenti.py`** — il modello e le query dell'anagrafica ora portano `codice_fiscale`, `intermittente`, `codice_comunicazione`. Nell'UPDATE i due campi testo usano `COALESCE(?, colonna)`: un form che non li manda **non deve azzerare** il CF popolato dal parser cedolini. Rimossi `PUT /intermittenti/lavoratori/{id}` e `set_lavoratore()`: quei campi hanno un solo scrittore, l'anagrafica.
- **`versions.jsx`** — dipendenti 2.29 -> 2.30. **`architettura_mattoni.md`** — M.D da DA FARE a PARZIALE.

### Note oneste
- Il **formato delle date** (`DD/MM/YYYY`) e' dedotto dal `bind picture` del modulo, non letto in una specifica: resta un setting (`uni_formato_data`). Se il consulente segnala comunicazioni non acquisite, e' il primo sospettato.
- Il Ministero **non manda ricevute**: l'unico riscontro possibile e' farsi confermare dal consulente che le comunicazioni risultino acquisite. Primo mese in doppio binario.
- I moduli PDF in circolazione puntano ancora a `intermittenti@mailcert.lavoro.gov.it`, sostituito dal 1/6/2015 da `intermittenti@pec.lavoro.gov.it`. Per questo il destinatario e' configurabile.
- **Prima dell'uso vero serve la verifica col consulente** che quelle persone abbiano davvero un contratto intermittente: se sono extra del turismo la comunicazione non e' dovuta.
- Trappola incontrata: il primitivo `TextInput` passa a `onChange` **il valore, non l'evento**, ed e' un input controllato (`defaultValue` non funziona). La pagina e' stata corretta di conseguenza.

---

## 2026-07-27 — La Lavagna: il widget Bacheca diventa un briefing di servizio `[core]`

Marco: "la bacheca non viene utilizzata, ripensiamo al suo uso". Diagnosi: era l'unico blocco della Home che richiedeva lavoro umano per riempirsi, in mezzo a card che si riempiono da sole; per pubblicare servivano 5 campi in `/comunicazioni`. Restava vuota → nessuno la guardava → nessuno ci scriveva. In più Marco ha confermato che **la Home non la apre nessuno con regolarità**, quindi il widget da solo non bastava.

### ➕ Aggiunto
- **`app/services/lavagna_service.py`** (servizio platform) — compone il briefing del turno corrente: lede in italiano (coperti/tavoli/fascia di picco), tavoli da segnalare (allergie, occasioni, gruppi ≥8, note), selezioni del giorno, chi è in turno, task aperti, eventi di oggi, testo pronto per WhatsApp. Ogni query è difensiva: se un DB non risponde sparisce il blocco, non la Home. **Non ricalcola selezioni e alert: glieli inietta `dashboard_router`**, così la dipendenza resta router → service (CLAUDE.md §2).
- **`GET /dashboard/lavagna`** — endpoint separato da `/dashboard/home` di proposito: la Lavagna si ricarica da sola quando si scrive la nota, senza rifare tutta la Home.
- **`GET/POST/DELETE /comunicazioni/nota`** — la "nota di servizio": una riga, niente form. Dichiarate **prima** di `/{com_id}`, altrimenti FastAPI leggerebbe `nota` come id.
- **`frontend/src/components/widgets/Lavagna.jsx` + `hooks/useLavagna.js`** — tre strati in una card: nota del turno (gialla, in cima), briefing auto, eventi. Bottone "Copia" per il gruppo staff.

### 🔧 Modificato
- **`Home.jsx` v9.3** — la Lavagna prende il posto della Bacheca; **la card "⚠️ Attenzione" è stata assorbita** (gli alert scorrono nello strato eventi: erano un doppione nella stessa colonna). Rimossi gli helper rimasti orfani.
- **`DashboardSala.jsx` v5.3** — stessa sostituzione. **Qui conta più che nella Home:** con ruolo `sala` l'utente atterra su questa pagina e la Home non la vede mai. In sola lettura (`isAdmin={false}`): briefing e nota si vedono, il campo di scrittura no.
- **`notifiche_db.py`** — soft-migration `ADD COLUMN` idempotente su `comunicazioni`: `tipo` ('bacheca' | 'nota_servizio'), `data_riferimento`, `turno`. Nessuna migrazione già girata è stata toccata.
- **`notifiche_service.py`** — tutte e tre le query della bacheca classica ora filtrano `COALESCE(tipo,'bacheca') = 'bacheca'`, così le note non inquinano `/comunicazioni` né il contatore dei non letti.
- **`versions.jsx`** — home 3.6 → 3.7.

### ⚠️ Nota onesta
Il bottone "Copia" **non invia**: i link `wa.me` del mattone M.C non funzionano sui gruppi. Prepara il testo negli appunti, l'invio nel gruppo resta manuale.

### File
`app/services/lavagna_service.py` (nuovo), `frontend/src/components/widgets/Lavagna.jsx` (nuovo), `frontend/src/hooks/useLavagna.js` (nuovo), `app/models/notifiche_db.py`, `app/services/notifiche_service.py`, `app/routers/dashboard_router.py`, `app/routers/notifiche_router.py`, `frontend/src/pages/Home.jsx`, `frontend/src/pages/DashboardSala.jsx`, `frontend/src/config/versions.jsx`.

---

## 2026-07-25 — Docs: verifica contenuti vs codice, Blocco 1 `[core]`

Primo blocco della verifica sistematica dei doc modulo contro il codice (il codice fa fede). ~60 discrepanze corrette in 6 doc, tutte con riferimento file:riga.

### 🐞 Risolti (nei docs)
- **modulo_menu_carta.md** dichiarava il modulo "PROPOSTA, niente codice": è in produzione da mesi. Riscritte tabelle endpoint reali, sezione dolci, mig 098, route FE.
- **modulo_controllo_gestione.md**: stati pagamento pre-refactor ovunque, endpoint rimossi documentati attivi, riconciliazione documentata "FUTURO" ma implementata, ~40 endpoint aggiunti.
- **modulo_vendite.md**: prefix /admin/finance/shift-closures corretto su 11 endpoint (chiude gap CRIT-3/DH.4), versioni e logica chiusure allineate.
- **modulo_vini.md (+widget)**: versioni 3.67→3.72, bug chiusi dichiarati aperti, ~25 endpoint mancanti, payload e route corretti. **modulo_pranzo.md**: allineamenti minori.
- Tutti con "Ultima verifica: 2026-07-25 (vs codice)"; zone non verificabili dichiarate nell'header (stato "parziale").

### File
6 × `docs/modulo_*.md`, `docs/sessione.md`, `docs/changelog.md`.

---

## 2026-07-24 — Docs → wiki: index, convenzioni, conversione, lint, archivi `[core]`

Da discussione sul modello "LLM wiki" di Karpathy, adattato: per TRGB il problema dei docs è navigabilità e coerenza, non accumulo.

### ➕ Aggiunto
- **`docs/index.md`** — home del wiki: catalogo completo di `docs/` per argomento.
- **`docs/convenzioni_wiki.md`** — 3 tipi di pagina + 4 regole (home, un fatto una pagina, link relativi, header di stato); adozione opt-in; regola log ~3 mesi.
- **`scripts/docs_lint.py`** — lint del wiki (link rotti, pagine fuori index), solo stdlib. Hook warning-only nel Guardiano L1 di `push.sh` (primo pezzo di DH.7). Al primo giro: 4 link rotti veri trovati e fixati in sessione.md.
- **Archivi log:** `docs/archive/sessione_archivio_59.md` (sessioni ~39→59) e `docs/archive/changelog_archivio_2026-04.md` (rilasci dic 2025–apr 2026).

### 🔧 Modificato
- **14 pagine convertite al formato wiki** (header di stato + ~150 link): roadmap, refactor_monorepo, architettura_*, stack_tecnico, database, deploy, stato_pagamento_unificato, GUIDA-RAPIDA, controllo_design, checklist_visione_insieme, inventario_pulizia, styleguide.
- **`docs/styleguide.md`** ora canonica per la palette TRGB-02 (sanata duplicazione/contraddizione `bg-neutral-100` vs `bg-brand-cream`); `CLAUDE.md` tiene link + minimo operativo.
- **`docs/readme.md`** — §9 moduli a tabella con link; §12 → link a index.md.
- **`docs/sessione.md` / `docs/changelog.md`** — snelliti a ~3 mesi vivi (500→250KB / 700→200KB).

### File
`docs/index.md`, `docs/convenzioni_wiki.md`, `scripts/docs_lint.py`, `push.sh`, `CLAUDE.md`, `docs/readme.md`, 14 pagine docs, 2 file archivio, `docs/sessione.md`, `docs/changelog.md`.

---

## 2026-07-20 — Vini: Vista Sommelier v2.0 "banco di servizio" (V.22) `[core]`

Ripensamento completo di `/vini/carta-staff` (Marco: "rivediamone il senso, così è inutilizzata"): da elenco read-only a pagina operativa del servizio. Chiude il task V.22 / #136 della roadmap.

### ➕ Aggiunto
- **`CartaStaff.jsx` v2.0** — due modalità:
  - **Preparazione** (pre-turno): checklist client-side sui dati live — "Ultima bottiglia" (ancora in carta: al primo tavolo finisce), card secondaria "Esauriti — già usciti dalla carta" (a 0 bt il filtro min_qta_stampa li nasconde già da carta/QR → solo promemoria riordino), "Calici di stasera" (mescite aperte, chiudibili inline), "Frigo da rifornire" (vini da calice/mescita con frigo ≤ 2 e stock altrove, con indicazione da dove prendere).
  - **Servizio**: ricerca e filtri come prima, ma ogni riga ha la locazione in evidenza ("📍 prendi da") e azioni one-tap: **Vendi −1** (movimento VENDITA dalla locazione scelta — diretta se unica, picker inline se multiple — annullabile per 10s via toast) e **toggle mescita 🥂**. Nome vino → scheda bottiglia v2.
- **`vini_magazzino_router.py`** — `GET /carta-staff/`: ogni voce di `locazioni[]` ora include `slot` (frigo|loc1|loc2|loc3), la chiave che il frontend passa a `POST /{id}/movimenti`. Campo additivo, nessun consumer esistente impattato.

### Note tecniche
- Nessun endpoint nuovo: la pagina riusa movimenti (VENDITA + DELETE per undo, delta inverso già gestito dal 3.62/3.71) e `PATCH /{id}/bottiglia-aperta` (già aperto a sala).
- **Vendita da loc3/matrice volutamente esclusa** dal one-tap (decrementerebbe QTA_LOC3 senza svuotare `matrice_celle` → drift): se lo stock è solo in matrice il bottone porta alla scheda con MatricePicker.
- Auto-refresh 60s, in pausa mentre il toast-undo è visibile.

### File
`frontend/src/pages/vini/CartaStaff.jsx` (riscritto), `app/routers/vini_magazzino_router.py`, `frontend/src/config/versions.jsx` (vini 3.71 → 3.72), `docs/modulo_vini.md`, `docs/roadmap.md` (V.22 chiuso).

---

## 2026-07-19 — Task Manager: self-heal schema tasks.sqlite3 (mig 155) + init blindato `[core]`

Scoperto generando i MEP del menu Estate 2026: il generatore andava in 500 con `table checklist_template has no column named livello_cucina`.

### 🐞 Risolti
- **Schema drift su `tasks.sqlite3` di produzione**: il DB vivo in `locali/tregobbi/data/` NON è il file storico passato dalle migrazioni 084→088 — è stato **ricreato da zero da `init_tasks_db()`** (schema pre-088, quasi certamente nel giro dell'incidente S60-INC1 di inizio maggio: il file non fu spostato da `app/data/` e l'init ne creò uno nuovo nel path canonico). La 088 (`livello_cucina`) è marcata applicata → non rigira mai. Ogni INSERT con `livello_cucina` esplodeva: generatore MEP carta **e** creazione template da UI (`POST /tasks/templates`), rotta silenziosamente da maggio.
- **Migrazione `155_selfheal_tasks_schema.py`** `[core]`: self-heal idempotente (PRAGMA check + ADD COLUMN + indice) di `livello_cucina` su `checklist_template`, `checklist_instance`, `task_singolo` — stessa semantica della 088, sul path canonico.
- **`tasks_db.py` v1.3**: init difensivo allineato allo schema post-088 (colonne nel CREATE) + blocco self-heal post-CREATE con mappa `HEAL_COLUMNS` — se in futuro l'init ricrea un DB, converge comunque allo schema pieno.

### ⚠️ Perdita dati constatata (non recuperabile)
Il tasks.sqlite3 vivo ha **0 template**: i 5 MEP fissi della mig 097 e le checklist HACCP configurate ad aprile sono persi (retention backup 48h/7gg ampiamente superata). Censito in `problemi.md` TASKS-1. I MEP di carta si rigenerano dal bottone dell'edizione Estate 2026; i MEP fissi/HACCP eventualmente da ricreare a mano o re-importare dal docx.

### File
`app/migrations/155_selfheal_tasks_schema.py` (nuova), `app/models/tasks_db.py`.

---

## 2026-07-19 — Menu Carta: edizione Estate 2026 in carta `[locale:tregobbi]`

Marco ha portato il PDF del menu estivo (`menulugagoset2026web.pdf`, lug-ago-set 2026). Seed completo via migrazione, come per la Primavera 2026. (Sezione riscritta: era stata sovrascritta da una sessione parallela — il codice era già nel push `b8c96816`.)

### ➕ Aggiunto
- **Migrazione `154_seed_menu_estate_2026.py`** (`TRGB_SPECIFIC`, idempotente): crea **20 ricette skeleton nuove** (4 antipasti, 5 primi, 5 secondi, 1 contorno, **5 dolci** — solo name/menu_name/descrizione/prezzo, niente recipe_items: le grammature le rifinisce Marco dal modulo Ricette), archivia Primavera 2026, crea edizione **"Estate 2026" `in_carta`** (1/7 → 30/9) con 44 publications (36 da ricetta + 8 documentali) e le 2 degustazioni aggiornate ("Prima volta" 60 con Coniglio o Guancetta a scelta; "Fidati dell'oste" 75 con Battuta, Cozze in blu, Risotto all'albicocca, Anatra).
- Prezzi ritoccati: Vitello tonnato **20→22**, Ossobuco **24→26**, Tè e tisane **8→10**. Rinominati in carta via `titolo_override` (ricette invariate): "I salumi misti dell'osteria", "Fettuccine all'Alfredo se fosse nato a Bergamo".
- Fuori carta (restano in archivio primavera): Tegamino asparagi, Tartare dell'Oste, selezioni formaggi, Risotto Vignarola, Lasagnetta, Pasta mista sarda, Trippa, Faraona, Filetto Donizetti, Brasato, Arrosto di coniglio e agretti.

### Note
- ⚠️ Allergeni dei piatti nuovi dichiarati solo dove evidenti — **da verificare da app** (Battuta e Solero lasciati vuoti).
- Verificato in produzione: `/menu-carta/public/today` serve Estate 2026 completa di tutte le sezioni.
- Docs: `locali/tregobbi/seeds/MIGRATIONS_TRGB.md` aggiornato con la 154.

### File
`app/migrations/154_seed_menu_estate_2026.py` (nuova), `locali/tregobbi/seeds/MIGRATIONS_TRGB.md`, `frontend/src/config/versions.jsx` (menuCarta 1.1 → 1.2).

---

## 2026-07-19 — Menu Carta: nuova sezione "Dolci" `[core]`

Il menu Estate 2026 introduce per la prima volta i dolci in carta: la sezione non esisteva nel modulo (la primavera non li archiviava).

### ➕ Aggiunto
- **`menu_carta_router.py` v1.2**: `'dolci'` in `SEZIONI_VALIDE`, nei 3 CASE SQL di ordinamento sezioni (dettaglio edizione, PDF, preview), in `PDF_SEZIONI_ORDER` (tra Contorni e Bambini) e in `SEZIONE_TO_PARTITA` (partita MEP "Dolci").
- **`MenuCartaDettaglio.jsx` v1.4**: `{ key: "dolci", label: "Dolci" }` in `SEZIONI_ORDER` → la sezione appare in tab Sezioni, Anteprima e nel select della modale pubblicazione.

### Note
- Nessuna migrazione schema: `sezione` è TEXT libero, la validazione era solo applicativa.

### File
`app/routers/menu_carta_router.py`, `frontend/src/pages/cucina/MenuCartaDettaglio.jsx`.

---

## 2026-07-19 — Rettifica preconti marzo–luglio (solo dati VPS) `[locale:tregobbi]`

Troppi preconti registrati nelle chiusure turno: rettifica massiva mantenendo le quadrature.

### 🔧 Dati
- **113 preconti rettificati/eliminati su 95 chiusure** (2/3 → 17/7), riduzione totale **€12.082**: per ogni chiusura, `shift_preconti` ridotti/cancellati e `contanti` + `totale_incassi` abbassati dello stesso delta → differenza di quadratura invariata su tutte le chiusure. Preconti rimasti: 169 per €17.544 (erano 210+ per €30.406).
- Eseguito con `scripts/rettifica_preconti_2026-07.py` (nuovo, in repo): dry-run default, `--apply` con backup WAL-safe (`admin_finance.sqlite3.prev-rettifica-preconti-20260719-122719` sul VPS), validazione id+importi contro il DB vivo, transazione unica. Nessun restart backend.

### Note
- Il 1° dry-run sul VPS ha intercettato 4 id non più esistenti: il salvataggio di una chiusura dalla UI fa DELETE+reinsert dei preconti → id rigenerati. 3 rettifiche erano già state fatte a mano, la quarta è stata rimappata sul nuovo id.

---

## 2026-07-18 — Vini 3.71: fix RETTIFICA fantasma da modifica giacenze + qta assoluta `[core]`

Marco: "oggi sono state caricate delle bottiglie tramite la giacenza, ma non crea il movimento". Credeva fosse il bug 3.62 tornato — è un **secondo bug, presente dal commit iniziale (dic 2025)** e mai visto prima perché mascherato.

### 🐞 Risolti
- **RETTIFICA fantasma dal PATCH giacenze** (`vini_magazzino_db.py` + `vini_magazzino_router.py`): il router aggiorna PRIMA le giacenze (`update_vino` → `_recalc_qta_totale`) e POI chiama `registra_movimento(RETTIFICA, qta=qta_dopo)`. Ma `registra_movimento` calcola il delta contro la giacenza letta dal DB **in quel momento** — che è già quella nuova → `delta = 0` → l'INSERT del movimento veniva saltato dal guard `if delta != 0`, **senza eccezione e senza warning** (per questo il journalctl era muto: il fix 3.62 loggava solo le eccezioni, qui non ce n'era). Fix: nuovo parametro `qta_precedente` in `registra_movimento`; il router passa `qta_prima` come baseline esplicita del delta. Il fix 3.62 (ValueError su qta=0) resta valido — questo era il livello sotto.
- **Qta RETTIFICA salvata come |delta| invece che assoluta** (`registra_movimento`, INSERT): veniva salvato `abs(delta)` per tutti i tipi, ma tutto il resto del codice interpreta la qta di una RETTIFICA come **valore assoluto nuovo** (replay `giacenza_storica_vino`: `g := qta`; replay conservativo in `delete_movimento`: `qta_tot = q`). Una rettifica 10→7 dal form movimenti salvava qta=3 e il replay la rileggeva come "giacenza := 3". Ora per RETTIFICA si salva `nuova_qta` (assoluto); per CARICO/SCARICO/VENDITA `abs(delta)` == qta passata, invariato.

### Note
- Il movimento delle bottiglie caricate oggi **non è recuperabile automaticamente** (mai scritto su DB): se serve traccia, registrare a mano una RETTIFICA o un CARICO dal form movimenti della scheda vino.
- Le RETTIFICHE storiche fatte dal form movimenti (POST) hanno qta=|delta| nel DB → il replay giacenza-storica le interpreta male, ma la calibrazione automatica (3.62) maschera il drift. Non migrate: non distinguibili a posteriori con certezza.
- Restano DUE percorsi che cambiano giacenza **senza** movimento, per design attuale: assegnazione/rimozione **celle matrice** (`matrice_assegna_cella`/`rimuovi`/`set-celle` → QTA_LOC3) e **creazione nuova annata** con giacenze iniziali (wizard V2 / POST bottiglia — nessun CARICO iniziale). Se si vuole tracciarli, è un intervento separato → segnalato in `problemi.md`.
- Test: suite locale su DB isolato (7 test: PATCH-flusso, rettifica assoluta, no-op, CARICO invariato, azzeramento 3.62, replay drift=0, compile).

### File
`app/models/vini_magazzino_db.py`, `app/routers/vini_magazzino_router.py`, `frontend/src/config/versions.jsx` (vini 3.70 → 3.71).

---

## 2026-07-18 — Carta Bevande: Tè e Tisane caricati + import testo con textarea `[core]`

Marco porta la lista del fornitore di tè e tisane (spunte = presenti in casa). Pulita, prezzata e caricata in carta via "📋 Importa da testo".

### 🔧 Migliorato
- **`CartaSezioneEditor.jsx` v1.3-panel — `importColumns`**: incluse anche le colonne textarea (descrizione/ingredienti/abbinamenti), esclusa solo `note_interne`. Prima l'import testo di tè/tisane perdeva descrizioni e ingredienti (textarea filtrate via — il backend `bulk-import` le accettava già). Colonne birre invariate (le prime 6 restano identiche). ⚠️ Il fix è partito dentro il push `3a8b774c` (audit dropdown) che NON lo cita nel messaggio — annotato qui per tracciabilità.

### 📦 Dati caricati (sezioni Tisane e Tè)
- **7 tisane** con categoria (anti-stress/digestiva/dopo pasto/calmante) e ingredienti.
- **12 tè** con tipologia (nero/verde/oolong/rosso), descrizione e paese. Esclusi dalla lista fornitore: English Breakfast e Gyokuro Okabe (non presenti), Nearly Grey (finito); dedup del doppione Sun Rouge. Refusi corretti (Shizuoka, Fukuroi, Tokushima→Tokunoshima).
- **Prezzo 10 € su tutte le voci** (deciso da Marco). Milky Oolong e Lapsang Souchong senza paese (assente in origine).

### File
`frontend/src/pages/vini/CartaSezioneEditor.jsx`.

---

## 2026-07-18 — Dropdown header: audit voci mancanti vs sub-nav dei moduli `[core]`

Marco: "controllo menu a discesa, a me sembra che manchino dei tasti". Audit completo `modulesMenu.js` vs le sub-nav di tutti i 12 moduli e vs le route in `App.jsx`: 5 pagine reali erano raggiungibili dalla nav del modulo ma assenti dal menu a discesa dell'header (e dalla Home, che usa lo stesso config).

### 🐞 Risolti (voci mancanti nel dropdown)
- **Vini**: aggiunte "Sommelier" (`/vini/carta-staff`) e "Anagrafiche" (`/vini/anagrafiche`, solo admin).
- **Acquisti**: aggiunta "Pro-forme" (`/acquisti/proforme`, solo admin — sub-key già in modules.json).
- **Controllo Gestione**: aggiunta "Batch" (`/controllo-gestione/batch-pagamenti`) e riallineato l'ordine delle voci a quello di `ControlloGestioneNav` (Utenze → Batch → Riconciliazione).
- **Statistiche**: aggiunta "Prodotti" (`/statistiche/prodotti`).

### 🔧 Migliorato
- **`modules.json`**: nuova sub-key `vini.anagrafiche` (superadmin/admin) così la voce non compare a sala/sommelier — la route è comunque protetta da `sub=settings`. Nessun'altra modifica ai permessi.

### Note
- Nessun bump versione: solo allineamento menu, zero logica.
- Incoerenza preesistente NON toccata: `ViniNav` mostra "Anagrafiche" anche a sommelier, ma la route `/vini/anagrafiche` è protetta da `sub=settings` (solo admin) → per il sommelier il tasto in nav resta un vicolo cieco. Da decidere con Marco se aprire ai sommelier o nascondere in nav.
- `modules.json` contiene ancora la sub-key `controllo-gestione.confronto` (pagina rimossa, route ora redirect) — innocua, lasciata.

### File
`frontend/src/config/modulesMenu.js`, `app/data/modules.json`.

---

## 2026-07-18 — Sotto-categorie bevande gestibili da Impostazioni, zero hardcode (vini 3.70) `[core]`

Richiesta Marco: "stai facendo queste modifiche hardcoded, forse gestire le sotto-categorie nelle impostazioni avrebbe senso". Fonte di verità unica: le options del select tipologia nello schema_form della sezione — l'ordine delle options È l'ordine dei gruppi in carta.

### ✨ Aggiunto
- **`PUT /bevande/sezioni/{key}/tipologie`** (bevande_router v1.3): riceve {options, renames}. Rinomina propagata alle voci (`UPDATE bevande_voci`), eliminazione bloccata con 409 se la tipologia è usata (guardia PRIMA di ogni scrittura). Validazioni: no vuoti, no duplicati, rename coerenti.
- **`TipologieBevEditor.jsx`** (nuovo, components/vini): blocco "Sotto-categorie" in Impostazioni → Ordinamento Carta — riordino ▲▼, rinomina ✏️ (con badge "era: X"), elimina 🗑️, aggiungi; un pannello per ogni sezione con select tipologia (Distillati, Tè). Integrato in ViniImpostazioni v3.4.

### 🔧 Migliorato
- **`carta_bevande_service.py` v1.3**: `_render_tabella_4col` prende `tip_order` da `tipologie_order_from_sezione()` (nuovo helper) — eliminata la costante `_TIP_ORDER` hardcoded di stamattina.
- **`CartaClienti.jsx` v2.5**: ordine gruppi da `sezione.tipologie_order` nel payload (aggiunto da vini_router a `/carta-cliente/data`) — eliminata `TIPOLOGIA_ORDER` hardcoded.
- Bump vini 3.69 → 3.70.

### File
`app/routers/bevande_router.py`, `app/routers/vini_router.py`, `app/services/carta_bevande_service.py`, `frontend/src/pages/public/CartaClienti.jsx`, `frontend/src/pages/vini/ViniImpostazioni.jsx`, `frontend/src/components/vini/TipologieBevEditor.jsx` (nuovo), `frontend/src/config/versions.jsx`.

---

## 2026-07-18 — Carta: tabella_4col per tipologia + tipologie Gin/Vodka + prezzo_label nel form distillati (mig 153, vini 3.69) `[core]`

Approvato da Marco dopo il caricamento dei 29 distillati: la pagina React pubblica raggruppava la tabella per REGIONE (gruppi geografici che frammentavano grappe e whisky), mentre il PDF/HTML backend raggruppava già per tipologia ma in ordine alfabetico ("Altro" apriva la carta).

### 🔧 Migliorato
- **`CartaClienti.jsx` v2.4 — `BevTabella4Col`**: raggruppa per tipologia con ordine canonico `TIPOLOGIA_ORDER` (Grappa → Rum → Whisky → Cognac → Altro); sezioni senza tipologia (Amari & Liquori) → tabella piatta senza header, regione resta come colonna di riga.
- **`carta_bevande_service.py` v1.2 — `_render_tabella_4col`**: stesso ordine canonico `_TIP_ORDER` al posto dell'alfabetico. ⚠️ Le due costanti vanno tenute allineate tra loro e con le options del seed distillati (`bevande_db.py`).
- Bump vini 3.68 → 3.69.

### ✨ Aggiunto (stessa giornata, per caricare gin e vodka)
- **Mig 153** (`153_distillati_gin_vodka_prezzo_label.py`): aggiorna `schema_form` della sezione distillati nel DB vivo — options tipologia +Gin +Vodka (dopo Whisky) e campo `prezzo_label` ("Prezzo in carta", testo) dopo `prezzo_eur`. Idempotente; apre bevande.sqlite3 (pattern mig 152). La colonna DB e la precedenza nei renderer esistevano già: mancava solo dal form.
- **`bevande_db.py` v1.3**: stesse modifiche nel seed per i DB nuovi.
- **Ordine gruppi carta**: Grappa → Rum → Whisky → Gin → Vodka → Cognac → Altro (aggiornati `_TIP_ORDER` BE e `TIPOLOGIA_ORDER` FE, da tenere allineati).
- Con `prezzo_label` l'import testo dei distillati passa a 6 colonne (tipologia, regione, produttore, nome, prezzo €, prezzo in carta) — usato per il doppio prezzo dei gin "liscio 8 · G&T 11".

### File
`frontend/src/pages/public/CartaClienti.jsx`, `app/services/carta_bevande_service.py`, `frontend/src/config/versions.jsx`, `app/models/bevande_db.py`, `app/migrations/153_distillati_gin_vodka_prezzo_label.py` (nuova).

---

## 2026-07-18 — Carta Bevande: fix crash form distillati (React #31) + import testo con tipologia `[core]`

Marco apriva "Nuova voce" nella sezione Distillati e la pagina crashava (React error #31).

### 🐞 Risolti
- **`FormDinamico.jsx` v1.3**: le options dei select possono essere oggetti `{value, label}` (seed distillati/tè in `bevande_db.py`) oltre che stringhe; prima l'oggetto veniva renderizzato come child React → crash. Ora `optValue`/`optLabel` normalizzano entrambi i formati. ⚠️ Fix incluso nel push `695e6270` il cui messaggio di commit non lo cita.

### ✨ Aggiunto
- **`CartaSezioneEditor.jsx` v1.2-panel** (push `c1930519`): l'import testo include anche le colonne select (es. tipologia) — prima il bulk-import creava voci senza tipo, da correggere una per una. Il valore incollato deve combaciare col `value` delle options.
- **Contenuti**: caricate via import 29 voci in sezione Distillati (17 whisky + 12 grappe) con prezzi a dose 40 ml da ricerca di mercato (fascia osteria, coeff. ~3-3,5 su retail; ridotto per rarità Moon Import / G&M fuori catalogo).

### File
`frontend/src/components/vini/carta/FormDinamico.jsx`, `frontend/src/pages/vini/CartaSezioneEditor.jsx`.

---

## 2026-07-17 — Utenze: fix multi-layout + 4 forniture + ri-analisi (CG 2.21) `[core]`

Marco ha caricato tutte le 16 bollette 2026: emerse **4 forniture** (non 2) — luce ristorante, luce secondaria POD ...128 (3 kW, consumo zero, solo quota fissa), gas cucina, gas secondario — e 2 varianti di layout che il parser non gestiva. Fix validati su tutti e 16 i PDF: **16/16 puliti** (le 3 bollette a consumo zero portano una sola nota esplicativa).

- **Parser**: le sezioni "Informazioni storiche" / letture / Box Offerta si cercano per marker su tutte le pagine, non più a pagina fissa (lo storico gas scivola su p4 nelle bollette lunghe → era il grosso dei "campi non trovati"); riga "Stimata" assente nello storico gas = zeri impliciti, niente warning; bollette a consumo zero → i warnings fisiologici (niente Box Offerta/storico/prezzi) collassano in una nota unica.
- **Router**: `POST /bollette/{id}/riparse` — ri-analizza il PDF archiviato e aggiorna bolletta+fornitura+serie (per completare gli import fatti col parser vecchio senza cancellare/ricaricare).
- **FE**: grafici per FORNITURA (etichettati col POD/PDR) invece che per tipo — con 2 luci le serie si sovrascrivevano; bottone 🔄 per bolletta + "🔄 tutte" in testata tabella; ⚠️ con tooltip warnings per riga.

Test e2e in sandbox: 16 conferme, 2 duplicati respinti, riparse su tutte, 4 forniture in dashboard, 192 righe serie, copertura lug 2024 → giu 2026.

### File
`app/services/utenze_parser.py`, `app/routers/cg_utenze_router.py`, `frontend/src/pages/controllo-gestione/ControlloGestioneUtenze.jsx`.

---

## 2026-07-17 — Analisi Utenze U3+U4: pagina FE + alert (mig 152, CG 2.21) `[core]`

Completa il modulo Analisi Utenze (spec `docs/spec_utenze.md`): ora ha l'interfaccia e gli alert. Chiude U3+U4.

- **Pagina** `ControlloGestioneUtenze.jsx` (M.I primitives, route `/controllo-gestione/utenze`, tab 💡 in nav CG + voce nel menu moduli): upload/drag&drop PDF → modal preview con campi estratti e warnings → conferma; card KPI per fornitura (€/kWh–€/Smc all-in, consumo e spesa annua, countdown scadenza condizioni rosso sotto 60gg, % stimato gas, potenza max vs impegnata, formula indice+spread); grafici Recharts (luce stacked F1/F2/F3, gas rilevato/stimato, potenza max mensile con ReferenceLine sulla impegnata); tabella bollette con link 🔗 alla fattura in Acquisti.
- **Backend**: nuovo `GET /controllo-gestione/utenze/bollette` (elenco per la tabella).
- **Alert M.F** (2 checker in `alert_engine.py`): `utenze_scadenza_condizioni` (preavviso rinegoziazione, default 60gg, urgente sotto 14; include condizioni già scadute) e `utenze_consumi_stimati` (ultima bolletta gas con stimato > soglia %, default 30% → "fai l'autolettura"). Soglie e canali in `alert_config` (Impostazioni → Notifiche), **niente hardcode**; per `utenze_consumi_stimati` il campo `soglia_giorni` è interpretato come percentuale (interpretazione per-checker prevista dallo schema).
- **Mig 152**: seed `alert_config` per i 2 checker (60 / 30, antidup 168h) — idempotente, apre notifiche.sqlite3.
- Bump controlloGestione 2.20 → 2.21.

### File
`frontend/src/pages/controllo-gestione/ControlloGestioneUtenze.jsx` (nuovo), `ControlloGestioneNav.jsx`, `App.jsx`, `modulesMenu.js`, `versions.jsx`, `app/routers/cg_utenze_router.py`, `app/services/alert_engine.py`, `app/migrations/152_alert_config_utenze.py` (nuova).

---

## 2026-07-17 — Analisi Utenze U1+U2: parser bollette A2A + serie storica (mig 151) `[core]`

Nuovo sub-modulo di Controllo di Gestione (spec `docs/spec_utenze.md`, approvata da Marco in giornata): upload del PDF bolletta A2A (luce e gas) → parser → serie storica consumi/costi + KPI. Layer di sola analisi: la contabilità resta su `fe_fatture` (zero doppio conteggio nel CE). Validato sui 2 PDF reali di Tre Gobbi (luce giu 2026, gas apr-mag 2026) con zero warnings.

- **Parser** `app/services/utenze_parser.py` (pattern elab_parser: non scrive DB, ritorna dati+warnings+sha256): autodetect LUCE/GAS, scontrino energia (€/kWh–€/Smc, split vendita/rete, quote fisse/potenza, accise), Box Offerta (indice PUN/PSVDA + spread + scadenza condizioni), fasce F1/F2/F3, letture gas rilevate/stimate, cos(φ), **storico 18 mesi** e potenza mensile 12 mesi presenti in ogni bolletta.
- **Mig 151**: `cg_utenze_forniture` / `cg_utenze_bollette` / `cg_utenze_consumi_mensili` (UNIQUE fornitura+mese+fascia, upsert "vince la bolletta più recente").
- **Router** `app/routers/cg_utenze_router.py` (`/controllo-gestione/utenze`): `/upload` (preview, archivia PDF in `locali/<id>/data/uploads/utenze/`), `/conferma` (upsert fornitura + insert bolletta + serie + aggancio automatico a `fe_fatture` via numero bolletta, con retro-aggancio dei pregressi), `GET /` dashboard KPI (€/unità all-in, % stimato gas, giorni a scadenza condizioni, potenza max 12m), `GET /consumi`, `GET`/`DELETE /bollette/{id}`.
- Registrato in `main.py` + `core/moduli/controllo_gestione/module.json` (R8).

Prossime fasi: U3 pagina FE (tab Utenze in CG), U4 checker M.F (rinegoziazione condizioni 30.11.2026, autolettura gas se stimato >30%).

### File
`app/services/utenze_parser.py`, `app/migrations/151_cg_utenze.py`, `app/routers/cg_utenze_router.py`, `main.py`, `core/moduli/controllo_gestione/module.json`, `docs/spec_utenze.md`.

---

## 2026-07-17 — Cantina v2: le madri mostrano sempre tutte le annate (vini 3.68) `[core]`

Fix segnalazione Marco: bottiglia 1181 (Lugana I Frati 2024, giacenza 0) non compariva sotto la madre M0913, che mostrava solo la 1287 (2025). Il link `madre_id` era corretto: era `groupByMadre` in CantinaV2 che raggruppava le bottiglie già filtrate, e col default "solo giacenza positiva" le annate esaurite sparivano dalla madre.

- **Vista madri**: i filtri sidebar/chip decidono quali madri appaiono (almeno un'annata passa i filtri), ma ogni madre elenca sempre TUTTE le sue annate. Annate a giacenza 0 in `opacity-60`. Contatore annate allineato al renderizzato.
- **Scheda madre**: `openMadre` cerca nel dataset completo → si apre sempre con tutte le annate; fix anche del deep-link `?openMadre=N` che falliva se i filtri nascondevano l'intera madre.

### File
`frontend/src/pages/vini/v2/CantinaV2.jsx`, `frontend/src/config/versions.jsx` (vini 3.67→3.68).

---

## 2026-07-12 — Audit completo modulo Vini: hardening backend + fix UI (vini 3.67) `[core]`

Audit completo del modulo (136 endpoint su 7 router, ~34.500 righe BE+FE, 3 agenti paralleli + verifica manuale dei findings gravi), poi fix applicati in giornata. Chiude anche il residuo "init zombie" rinviato dalla sessione del 10/07 sera.

### Sicurezza / robustezza backend
- **B1 — boot crash su DB vergine**: `init_magazzino_database()` faceva `UPDATE vini_bottiglie` senza guardia, a import-time (prima di `run_migrations()`) → su un locale nuovo il backend non partiva. Ora i bulk-fix girano solo se la tabella esiste. Sblocca le istanze prodotto (`locali/`).
- **A1 — endpoint `/vini/anagrafiche/rollback` RIMOSSO** (risponde 410 Gone): post-cutover avrebbe droppato le tabelle LIVE (`vini_bottiglie`, `vini_madre`, ...). La finestra di rollback era chiusa dal 19/05.
- **A2 — backup/restore Impostazioni Vini WAL-safe**: backup via `sqlite3 Connection.backup` (prima `shutil.copy2` del solo file → transazioni nel `-wal` perse); path via `locale_data_path()` (prima `app/data` hardcoded, rotto post-R6.5); restore con `wal_checkpoint(TRUNCATE)` pre-overwrite + rimozione `-wal`/`-shm` residui (un WAL stale rigiocato sul file ripristinato = corruzione, stesso vettore S52-1).
- **A3+M1 — init riscritto in stile S52-1**: ogni CREATE TABLE/INDEX passa da check esplicito su `sqlite_master` (zero scritture a regime); la zombie `vini_magazzino` NON viene più ricreata al boot (A2-02 audit giugno — la bonifica FK del 10/07 ora resta pulita); probe INSERT/DELETE sostituito da ispezione DDL; FK dei DDL nuovi → `vini_bottiglie(id)`. Smoke-testato su DB vergine e post-cutover (idempotente).
- **A4 — auth su `/vini/carta/pdf-staff` e `/vini/cantina-tools/carta-cantina`** (header Bearer o `?token=`); l'iframe anteprima in Impostazioni passa il token.
- **M2 — PRAGMA standard ovunque**: `vini_widget_settings_service` (4 connect nudi → factory WAL/NORMAL/busy 30000); `main.py` A2-13 su vini.sqlite3 allineato (busy 5000→30000 + synchronous NORMAL).
- **M3 — `/reset-database` svuota anche `matrice_celle`, `vini_ordini_pending`, `vini_prezzi_storico`** (prima lasciava orfani).
- **M4 — `ensure_settings_defaults()` run-once per processo** (prima scan+UPDATE su vini_bottiglie a OGNI generazione carta, con errori silenziati).

### Fix UI
- **M7** ViniImpostazioni: sfondo `bg-brand-cream` (era `bg-neutral-50`, unica pagina vini fuori palette).
- **M8** SchedaMadreV2: useMemo spostato prima dell'early-return (violazione Rules of Hooks latente).
- **M9** DashboardVini: SR_LABELS/SR_CLS ora derivano da `viniConstants.STATO_RIORDINO` (label/colori divergevano nella stessa pagina).
- **M11** menu e CartaVini puntano diretti a `/vini/v2/cantina` e `/vini/v2/bottiglia/{id}` (prima doppio redirect S2).
- Rimosso print di debug al load di vini_router.

### Non fatto (aperti, decisioni PO)
`/vini/carta/pdf`+`/docx` restano pubblici (servono al QR? da decidere); cleanup `*_legacy.jsx` (V-H.I, finestra aperta dal 15/06) e dedup componenti → R7; token in query per i PDF → R8; TrgbLoader nelle pagine vini.

### File
`main.py`, `app/models/vini_magazzino_db.py`, `app/models/vini_settings.py`, `app/routers/vini_router.py`, `app/routers/vini_anagrafiche_router.py`, `app/routers/vini_cantina_tools_router.py`, `app/services/vini_widget_settings_service.py`, `frontend/src/pages/vini/{ViniImpostazioni,DashboardVini,CartaVini}.jsx`, `frontend/src/components/vini/SchedaMadreV2.jsx`, `frontend/src/config/{modulesMenu.js,versions.jsx}` (vini 3.66→3.67).

---

## 2026-07-10 (sera) — Audit Sessione 3: bonifica FK orfane (foodcost + vini_magazzino) `[core]`

Chiusura della parte dati di Sessione 3 (audit A2-02/A2-04/A2-10), tutta testata su copie fresche dei DB di produzione prima dell'applicazione. Sistema 5.36.

### foodcost.db (via migrazione 148, al boot)
- **`ipratico_product_map`**: la FK `vino_id → vini_magazzino(id)` era impossibile (tabella `vini_magazzino` inesistente in foodcost.db; i vini stanno in `vini_bottiglie`, altro file) → foreign_key_check segnalava 1264 falsi orfani su dati sani. Ricostruita la tabella SENZA quella FK. Orfani 1264→0, 1267 righe intatte, indici ricreati, idempotente. `cg_entrate` (65 incassi con link banca morto) lasciata invariata per scelta PO.

### vini_magazzino.sqlite3 (via script one-shot `scripts/bonifica_fk_vini_magazzino.py`, a backend fermo)
- 5 tabelle ripuntate da `vini_magazzino_legacy_20260518`/`vini_magazzino_old` a `vini_bottiglie`: `vini_magazzino_movimenti` (1133), `vini_prezzi_storico` (162), `matrice_celle` (180, −1 cella morta id=193), `vini_ordini_pending` (2), `vini_magazzino_note` (0).
- Cancellata 1 cella orfana (vino_id 1288 non più esistente). DROP delle tabelle morte `vini_magazzino_legacy_20260518` e della zombie `vini_magazzino`. foreign_key_check del file: da 161 violazioni → 0.
- Sicurezza script: backup timestamp + transazione con verifica foreign_key_check+integrity_check PRIMA del commit (rollback automatico se non tornano); default dry-run, serve --apply.

### Residuo noto (rinviato)
- `init_magazzino_database()` (vini_magazzino_db.py) ricrea ancora la zombie vuota `vini_magazzino` al boot e dichiara le FK verso `vini_magazzino` invece di `vini_bottiglie`: dopo la bonifica la zombie ricompare VUOTA e innocua (nessuno la referenzia). Il fix del codice (per installazioni nuove + stop rigenerazione) è rinviato: tocca una funzione di boot non testabile qui. foreign_key_check di tregobbi resta pulito.

### File
`app/migrations/148_fk_ipratico_product_map.py` (nuovo), `scripts/bonifica_fk_vini_magazzino.py` (nuovo), `VERSION`, `frontend/src/config/versions.jsx`.

---

## 2026-07-12 — G.3 Conto Economico: fatture nei ricavi, ripartizione vendite (C2), export PDF + indagine discrepanza iPratico `[core]`

Giornata dedicata a G.3 (priorità TOP). Sistema 5.37, controlloGestione 2.21.

### Indagine discrepanza iPratico vs CE (prerequisito C2 — RISOLTA)
La "discrepanza €14.930" di aprile confrontava iPratico coi soli corrispettivi. Verificato sui dati: la formula incassi (Z cumulativa cena + fatture) è CORRETTA — marzo quadra con iPratico a +€68, giugno a +€3. Il buco vero è **aprile −€11.210 e maggio −€5.917**, e coincide con un campo `fatture` anomalo in chiusura in quei mesi (apr €3.7k, mag €1.7k vs mar €6.3k, giu €6.0k): quasi certamente **fatture emesse (eventi/banchetti via iPratico) non riportate nella chiusura turno**. Indizio a supporto: dentro BATTUTA SINGOLA di aprile c'è "Acconto cena 17/04 €750". Report dei giorni da verificare in `claude/verifica_fatture_apr_mag.md` (Marco incrocia con iPratico; poi backfill assistito del campo fatture).

### Aggiunto
- **Ricavi CE = corrispettivi + fatture emesse** (decisione Marco 2026-07-12). Prima solo corrispettivi → su giugno mancavano €5.982 di fatturato dall'utile. Il KPI Ricavi mostra lo split. `conto_economico.py` + payload `ricavi.fatture_emesse`.
- **C2 / G.3.4 — Composizione del venduto**: mig 149 `ipratico_categoria_tipo` (mapping categoria iPratico → FOOD/VINO/BEVANDE/COPERTO/ALTRO/IGNORA, seed dalle decisioni Marco: Degustazioni→food, vino unico bt+calici, caffè in Bevande, BATTUTA SINGOLA→coperto, Servizio ignorata). Sezione nel CE con barra + drill-down categorie; categorie nuove → DA_CLASSIFICARE con select inline per assegnarle (endpoint GET/PUT `/controllo-gestione/ipratico-tipi`). Test su dati reali: giugno Cucina 68,4% / Coperto 14% / Vino 11,8% / Bevande 5,8%, zero da classificare.
- **G.3.7b — Export PDF del CE** (mattone M.B): template `conto_economico.html` (KPI, waterfall, breakdown costi, composizione venduto, warning) + endpoint `GET /controllo-gestione/conto-economico/pdf` + bottone 🖨 PDF nella pagina (fetch+blob, niente token in URL — pattern A1-08 compliant).

### Corretto (richiesta Marco, stessa sessione)
- **Costi del personale sotto "DIPENDENTI"**: il service etichettava stipendi/consuntivi con la label sintetica `'STAFF'` mentre in `fe_categorie` la categoria si chiama `DIPENDENTI` (id 3) → nel CE comparivano DUE categorie separate. Rename semantico verificato punto-per-punto (`conto_economico.py` ×3 + docstring, `dashboard_router` KPI personale con STAFF legacy in whitelist, color map JSX, tooltip DipendentiAnagrafica; migrazioni storiche NON toccate). Verificato su dati reali: giugno = una sola voce DIPENDENTI €16.610,36 (netti+INPS+F24/ratei/TFR+INAIL), STAFF assente anche nel fallback senza ELAB.

### Note
- Il venduto iPratico è lordo IVA e include le fatture: la composizione è una vista di STRUTTURA, non di quadratura col CE (nota esplicita in UI e PDF).
- Scoperto e documentato: "BATTUTA SINGOLA" è il tasto a prezzo libero (coperto "Servizio, pane e stuzzico" €5 + rari acconti eventi/asporto).

### File modificati
`app/migrations/149_ipratico_categoria_tipo.py` (nuovo), `app/services/conto_economico.py`, `app/routers/controllo_gestione_router.py`, `app/templates/pdf/conto_economico.html` (nuovo), `frontend/src/pages/controllo-gestione/ControlloGestioneContoEconomico.jsx`, `frontend/src/config/versions.jsx`, `VERSION`, docs.

---

## 2026-07-10 (sera) — HOTFIX login 2: invio automatico per ruolo + atterraggio su Home `[core]`

Rifiniture dopo il fix del pad: (1) rimesso l'**invio automatico** del PIN alla lunghezza attesa per ruolo — 6 cifre per admin/superadmin/contabile, 4 per gli altri — così non serve premere ✓ (che resta come conferma manuale/fallback, con Invio da tastiera); i pallini indicatori si adattano alla lunghezza attesa. (2) Dopo il login si va **sempre alla Home**, non all'ultima pagina aperta (`window.history.replaceState` prima di settare il token). Sistema 5.35, auth 2.2.2. File: `frontend/src/components/LoginForm.jsx`.

---

## 2026-07-10 (sera) — HOTFIX login: PIN pad supporta 4-6 cifre (era bloccato a 4) `[core]`

Regressione emersa subito dopo S2: il PIN pad di `LoginForm.jsx` si auto-inviava a 4 cifre, quindi chi (admin/contabile) aveva impostato un PIN a 6 non riusciva più ad accedere (mandava solo le prime 4 → errore). Fix: niente auto-invio, si accumulano 4-6 cifre e si conferma con tasto ✓ verde (o Invio). Dot indicator portato a 6. Sistema 5.34, auth 2.2.1. File: `frontend/src/components/LoginForm.jsx`.

---

## 2026-07-10 (sera) — Audit Sessioni 2+3: lockout login, PIN 6 cifre, indice fe_righe, WAL vini `[core]`

Ripresa del piano audit — Sessione 2 "Login robusto" + Sessione 3 "Igiene DB" (parte a rischio zero). Sistema 5.32→5.33, auth 2.1→2.2.

### Aggiunto
- **Lockout brute-force login (A1-04)**: contatore tentativi per-utente in memoria con backoff progressivo (default: 5 tentativi liberi, poi 30s che raddoppiano fino a 15 min). Soglie configurabili in `locali/<locale>/data/auth_settings.json` (create con default al primo avvio); UI in Impostazioni prevista dopo. Login bloccato → HTTP 429 con `Retry-After`. Reset al primo login riuscito. Tracciato solo per utenti reali (le tile sono già pubbliche → nessun leak, dict limitato).
- **PIN minimo 6 cifre per admin/contabile (A1-04, §3.9)**: validazione backend su `add_user`/`change_password` per i ruoli `superadmin/admin/contabile`. Gli altri ruoli restano 4-6.
- **Indice `fe_righe(fattura_id)` (A7-02/A2-03)**: migrazione 147 (idempotente, additiva) + creazione anche nel self-heal di `fe_import._ensure_tables` (copre installazioni nuove). Elenco fatture / conto economico / matching ricette non fanno più full-scan di 11.392 righe.

### Corretto / Igiene
- **WAL su vini.sqlite3 (A2-13)**: one-shot difensivo al boot (`main.py`, try/except non bloccante) — allinea l'unico DB rimasto in rollback mode; è legacy in scrittura ma ancora letto da dashboard/alert.
- **push.sh cleanup (A2-07)**: dopo il download DB rimuove i `*-wal/-shm/.fuse_hidden` orfani locali che potevano disallineare i file scaricati.
- **A4-03**: `CambioPIN.jsx` chiamava `/auth/users` senza slash finale (307 con rischio perdita header) → aggiunto slash.

### Infra (VPS, complementare — da applicare a parte)
- **A6-07**: rate-limit nginx su `/auth/login` (5r/m per IP, complementa il lockout applicativo). Conf pronta in `claude/nginx/` + runbook §6.0/6.1 aggiornato per i clienti nuovi.

### Verifica
- Logica lockout testata in isolamento (progressione 30→60→120…→900s cap, reset su successo). `py_compile` OK su tutti i file Python, `bash -n push.sh` OK, `@babel/parser` OK su CambioPIN.jsx. Migrazione 147 guardata su esistenza tabella (fresh install → indice dal self-heal).

### File modificati
`app/migrations/147_fe_righe_index.py` (nuovo), `app/routers/fe_import.py`, `app/services/auth_service.py`, `main.py`, `push.sh`, `frontend/src/pages/CambioPIN.jsx`, `frontend/src/config/versions.jsx`, `VERSION`, `docs/installazione_nuovo_server.md`, `docs/audit-2026-06-12/AUDIT_STATE.md`.

---

## 2026-07-10 — Audit: ripresa piano 2026-06-12 — chiusi i 2 CRIT residui + /docs protetto + header sicurezza `[core]`

Ricognizione delta sull'audit del 12/06 (fermo da 28 giorni): dei 110 finding risultavano chiusi solo 4. Report in `docs/audit-2026-06-12/11_DELTA_2026-07-10.md`. Nella stessa giornata chiusi i residui della Sessione 1.

### Sicurezza
- **A9-01 (CRIT)**: `047_prestiti_bpm.py` marcata `TRGB_SPECIFIC = True` — i prestiti BPM reali (importi e residui personali) non vengono più inseriti nei DB dei locali nuovi né nel demo. La 048 NON flaggata di proposito: crea solo lo schema `cg_piano_rate` (universale) e senza la 047 resta vuota da sola. `MIGRATIONS_TRGB.md` aggiornata. Zero effetto su tregobbi (047 già in `schema_migrations`).
- **A9-02 (CRIT)**: `app/core/config.py` fail-loud — in produzione (`TRGB_ENV=production` o path `/home/marco/trgb`) se `SECRET_KEY` non è nell'ambiente il backend NON parte, invece di firmare JWT con la chiave default pubblica del repo. Runbook §5.1: `Environment="SECRET_KEY=..."` + `TRGB_ENV=production` + comando per generare la chiave. Verificato pre-push che tregobbi ha la chiave nel `.env` (nessun impatto).
- **A6-06 (MED, decisione PO: "dietro login")**: Swagger `/docs`, `/redoc`, `/openapi.json` protetti da HTTP Basic Auth a livello nginx sul VPS (`.htpasswd_trgb_docs`). Anonimo → 401, con credenziali → 200.
- **A6-09 (MED)**: header di sicurezza (HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy) su trgb.tregobbi.it e app.tregobbi.it + `server_tokens off`. Config replicate nel runbook §6.0/6.1 per i clienti nuovi.
- **A6-12/A6-13 riconfermati live**: sshd `PermitRootLogin no` + `PasswordAuthentication no`; porte 9000/9443 solo su 127.0.0.1, 3389 spenta.

### Verifica
- Probe live: `/banca/movimenti` e `/vini/ipratico/stats` senza token → 401; `/docs` anonimo → 401; `/system/info` → 200; header presenti su entrambi i domini, versione nginx non esposta.
- `config.py` testato nei 3 casi: dev boota, prod-senza-chiave solleva RuntimeError, prod-con-chiave boota. `py_compile` OK su 047 e config.

### File modificati
`app/migrations/047_prestiti_bpm.py`, `app/core/config.py`, `locali/tregobbi/seeds/MIGRATIONS_TRGB.md`, `docs/installazione_nuovo_server.md` (§5.1 + §6.0/6.1), `docs/audit-2026-06-12/{11_DELTA_2026-07-10.md (nuovo), AUDIT_STATE.md}` + config nginx sul VPS (fuori repo, backup in `/etc/nginx/backups/`).

---

## 2026-07-10 — Turni: vista "Mese intero" in Per dipendente + fix nav mese in Miei turni `[core]`

Segnalazione Marco: nella vista Per dipendente non si riusciva a selezionare il mese effettivo (solo 4/8/12 settimane, frecce ±N settimane che derapano dai mesi di calendario).

### Aggiunto
- **PerDipendente.jsx v1.4.1-vista-mese**: quarta opzione "Mese intero" nel select periodo. In modo mese: select Mese+Anno (anno corrente ±2), frecce ◀▶ = ±1 mese vero, "Oggi" = mese corrente. Il FE calcola `settimana_inizio` (settimana ISO del 1° del mese) e `num_settimane` (settimane ISO che intersecano il mese, 4–6) — backend `/turni/dipendente` invariato. Persistenza: `turni_perdip_modo`, `turni_perdip_mese`.
- **Totali sul mese esatto (v1.4.1, segnalazione Marco post-prima-versione)**: i totali del backend coprono l'intero range di settimane (incluse le code del mese adiacente, es. 29-30 giu in "Luglio"); in modo mese il FE li ricalcola sui SOLI giorni del mese, riusando i valori per-giorno del payload (somme additive, stessa definizione BE di lavorato/riposo). Le code fuori mese restano visibili ma attenuate (opacity-40 + tooltip "escluso dai totali"); header totali etichettato "(totali del solo mese)". Il semaforo CCNL resta settimanale (corretto così).

### Corretto
- **MieiTurni.jsx v1.4-mese-vero**: i bottoni "⏪ mese / mese ⏩" spostavano di ±4 settimane (etichetta ingannevole); ora saltano al mese di calendario precedente/successivo coprendo il mese intero. Validazione `turni_mieituri_n` allargata a 1..12.

### Verifica
- Copertura mese testata programmaticamente su tutti i 48 mesi 2024–2027 (0 fail), incl. cavallo d'anno (Gen 2027 → 2026-W53) e Feb 2027 che inizia di lunedì (4 settimane esatte). @babel/parser OK su entrambi i file.

### File modificati
`frontend/src/pages/dipendenti/{PerDipendente.jsx, MieiTurni.jsx}`, `frontend/src/config/versions.jsx`, `docs/{modulo_dipendenti_turni.md, changelog.md, sessione.md}`.

---

## 2026-07-02 — Statistiche 1.2.1: fix semantica cumulativa shift_closures + fallback pre-cutover in Coperti `[core]`

Due bug segnalati da Marco subito dopo il push di 1.2.

### Corretto
- **Storico gonfiato (marzo "il doppio")**: la v1.2 sommava `preconto` di pranzo+cena, ma la riga CENA contiene la **chiusura RT cumulativa di giornata** (la Z include il pranzo) → il pranzo veniva contato due volte, più `shift_preconti` sommati a sproposito. Verifica sui dati: overlap 1-10 marzo `cena.preconto + fatture == daily.corrispettivi_tot` in 8/8 giorni; 0 violazioni cena<pranzo su 102 giorni; col fix marzo=71.574€ vs iPratico 71.506€ (+68), giugno 49.370€ vs 49.368€ (+2). Nuova formula in `_storico_daily_rows`: giorno = `cena.preconto + SUM(fatture)`; split pranzo/cena per differenza; coperti (reali per turno) invariati; `shift_preconti` esclusi per omogeneità con la metrica daily-era. Corretti a cascata YoY, weekday, spesa per coperto (scontrino medio giugno: 68→50€, realistico).
- **Coperti & Incassi muta su gennaio/febbraio**: le chiusure turno esistono solo dal 1/3/2026; per i mesi precedenti la pagina ora fa fallback sul registro corrispettivi (nuovo endpoint 12 `GET /statistiche/storico/giorni`) con banner esplicativo: solo incassi giornalieri, niente coperti/turni.

### Nota aperta (decisione Marco)
`/admin/finance/shift-closures/stats/daily` (modulo cassa, usato dalla stessa pagina Coperti per i mesi shift) somma ancora pranzo+cena+preconti nei campi `fatt_*` e nei pagamenti → media coperto e fatturati giornalieri gonfiati allo stesso modo. Da sistemare nel modulo cassa (contesto K.12): non toccato perché fuori dal modulo statistiche.

### File modificati
`app/routers/statistiche_router.py`, `frontend/src/pages/statistiche/StatisticheCoperti.jsx`, `frontend/src/config/versions.jsx`, `docs/{modulo_statistiche.md, changelog.md, sessione.md}`.

---

## 2026-07-02 — Statistiche 1.2: modulo potenziato — Storico YoY, giorno settimana, spesa per coperto, movimenti prodotti `[core]`

Il modulo Statistiche era fermo al solo import iPratico mensile. Ora è l'aggregatore cross-modulo read-only: sblocca 6 anni di incassi giornalieri (`daily_closures` 2021→2026 + `shift_closures`, ~3M€) che nessuna pagina mostrava.

### Aggiunto
- **Backend** (`statistiche_router.py` v1.2, endpoint 8-11):
  - `GET /statistiche/storico/yoy` — fatturato annuale + matrice mese×anno su tutta la storia. Cucitura daily_closures/shift_closures con **cutover dinamico** = MIN(date) shift_closures (K.12-proof). Lettura `admin_finance.sqlite3` in **mode=ro** (eccezione modulare: statistiche = aggregatore read-only).
  - `GET /statistiche/storico/weekday?anno=` — media incassi per giorno settimana sui giorni aperti; coperti e split pranzo/cena solo era shift_closures.
  - `GET /statistiche/coperto?anno=` — €/coperto e pezzi/coperto per categoria iPratico, mese per mese (venduto iPratico ÷ coperti chiusure turno).
  - `GET /statistiche/movimenti?anno=&mese=&min_euro=&n=` — prodotti in crescita/calo/nuovi/spariti vs mese precedente importato; soglia `min_euro` esposta come parametro API (default 50), non nascosta hardcoded.
- **Frontend**:
  - Nuova pagina `StatisticheStorico.jsx` (tab "Storico" 🕰️): barre fatturato per anno con delta %, matrice mese×anno con delta vs stesso mese anno precedente + riga "Parziale" YTD omogeneo, giorno della settimana con filtro anno e tabella turni.
  - `StatisticheCoperti.jsx`: sezione "Cosa consuma un coperto" — €/coperto per categoria del mese con delta vs mese precedente.
  - `StatisticheDashboard.jsx`: card "In crescita"/"In calo" (vista Mese) dai movimenti prodotti.
  - `StatisticheProdotti.jsx`: click su riga → modal trend mensile del prodotto (endpoint trend già esistente, mai usato da UI).

### Corretto
- Label sub-modulo dashboard Statistiche: era "Cucina" (copy-paste) → "Dashboard" in `modules.json` e `modulesMenu.js`.

### Note
- iPratico è aggregato mensile: weekday sui singoli prodotti impossibile, l'analisi weekday usa incassi/coperti.
- Verifica: 4 endpoint testati su DB reale (YoY 2021-2026 coerente con SQL diretto, scontrino medio giugno 68,09€, movimenti giu-vs-mag plausibili). Sintassi FE verificata con @babel/parser su tutti i file toccati.

### File modificati
`app/routers/statistiche_router.py`, `frontend/src/pages/statistiche/{StatisticheStorico.jsx (nuovo), StatisticheCoperti.jsx, StatisticheDashboard.jsx, StatisticheProdotti.jsx, StatisticheNav.jsx}`, `frontend/src/App.jsx`, `frontend/src/config/{modulesMenu.js, versions.jsx}`, `app/data/modules.json`, `docs/{modulo_statistiche.md, roadmap.md, changelog.md, sessione.md}`.

---

---

## Storico

I rilasci più vecchi sono spostati in archivio (regola: in questo file restano ~3 mesi):
- [archive/changelog_archivio_2026-06.md](archive/changelog_archivio_2026-06.md) — rilasci maggio–giugno 2026
- [archive/changelog_archivio_2026-04.md](archive/changelog_archivio_2026-04.md) — rilasci dicembre 2025 → aprile 2026
