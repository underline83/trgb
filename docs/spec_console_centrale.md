# Spec — Console centrale TRGB (il «backend globale»)

> Scritta il 2026-12-07. Stato: **DISEGNO CHIUSO nelle decisioni (2026-12-07 sera) — nessun codice scritto.** Prossimo passo: Fase 0, le schermate K1–K6, e la composizione dei pacchetti.
> Classificazione: pezzo nuovo, fuori dalle istanze (`console/` nel monorepo); le parti che toccano il gestionale sono `[core]`.
> Viene PRIMA dei lavori dell'app: è il posto dove nascono licenze e QR di [`spec_app_attivazione_licenze.md`](spec_app_attivazione_licenze.md) (lì era il «registro su trgb.it»).

## 1. Cosa ha chiesto Marco (7 dicembre 2026)

«Prima di fare questo lavoro vorrei prevedere una schermata admin (nuova) dove gestire tutte le utenze e le istanze, dove poter attivare e disattivare moduli, dove attivare nuove licenze… iniziamo a fare il disegno del backend globale.»

Sulle scelte tecniche: «sono cose tecniche, decidi tu su cosa è meglio in fattore di prestazioni». Le tre scelte del §2 le ha quindi prese Claude, e qui sono motivate.

## 2. Scelte tecniche prese (delegate da Marco)

| # | Scelta | Perché, in prestazioni |
|---|---|---|
| T1 | **Moduli accesi e spenti «a caldo»**: l'istanza monta sempre tutti i moduli e controlla a ogni richiesta se quello chiesto è acceso. Niente riavvii. | Il controllo è una ricerca in un elenco tenuto in memoria: milionesimi di secondo, non si misura. Il riavvio invece costa un'interruzione a tutto il locale. L'osteria ha già tutto montato («*»), quindi per lei non cambia niente in memoria. |
| T2 | **Gli utenti restano nelle istanze.** La console li vede e li cambia chiedendo all'istanza, con le funzioni che esistono già (crea, cancella, ruolo, PIN). | Nessun costo per i ristoranti. La console fa una chiamata in più quando apri la pagina Utenti di un locale: decimi di secondo, solo per chi usa la console. I PIN non lasciano mai il locale. |
| T3 | **La licenza viaggia dal centro all'istanza, che ne tiene una copia.** L'istanza la rilegge a intervalli e quando la console la «bussa». Nessuna richiesta del ristorante aspetta mai trgb.it. | Zero chiamate di rete durante il servizio: l'istanza decide con la copia che ha. Se la console è spenta il locale lavora lo stesso. |

Insieme sono la struttura **C** («mista»): al centro ciò che si vende (licenze, moduli, posti, QR), nei locali ciò che è del ristorante (utenti, PIN, dati).

## 3. Com'è oggi (letto dal codice, TRGB 6.28)

- 17 moduli + `platform` in `core/moduli/`; quali ha un locale è scritto in `locali/<id>/moduli_attivi.json`, letto **solo all'avvio** (`app/platform/module_loader.py`, che sa già a quale modulo appartiene ogni gruppo di indirizzi).
- Altra cosa, da non confondere: la matrice «chi vede cosa» di Impostazioni (ruolo × modulo), che si cambia già senza riavvio. La console decide **se il locale ha** un modulo; la matrice decide **chi dentro il locale** lo vede.
- Utenti in `locali/<id>/data/users.json`, uno per istanza. Nessun elenco centrale.
- `GET /system/info` e `/system/modules` dicono già versione, commit e moduli: sono la base del «battito».
- Le istanze pulita e demo non esistono ancora; `locali/trgb/` è predisposta.

## 4. I pezzi

```
            CONSOLE (una sola, di chi vende)
   ┌──────────────────────────────────────────────┐
   │ istanze · licenze · QR · registro · operatori │
   └───────▲───────────────────────┬──────────────┘
   battito │ (ogni tot minuti)     │ bussata («rileggi adesso»)
   stato   │ ◄── licenza           │ + operazioni sugli utenti
   ┌───────┴───────┐       ┌───────▼───────┐       ┌───────────────┐
   │ Osteria       │       │ Pulita        │       │ Demo          │
   │ utenti, dati  │       │ utenti, dati  │       │ utenti, dati  │
   │ copia licenza │       │ copia licenza │       │ copia licenza │
   └───────────────┘       └───────────────┘       └───────────────┘
```

**Battito** (istanza → console): «sono viva, versione X, N utenti, N dispositivi, backup a posto». In risposta riceve la licenza in vigore, firmata. La console sa così chi è in linea, chi è indietro di versione, chi ha un problema.

**Bussata** (console → istanza): quando cambi qualcosa nella console, l'istanza viene avvisata di rileggere subito. Se non è raggiungibile, lo saprà al battito successivo.

**Chiave d'istanza**: ogni istanza e la console si riconoscono con una chiave propria di quell'istanza. Una chiave rubata apre un solo locale, e si cambia dalla console.

## 5. Cosa tiene la console

| Cosa | Contenuto |
|---|---|
| **Istanze** | nome, indirizzo del server e dell'app, stato (in linea / muta da…), versione vista, ultimo battito |
| **Licenze** | per istanza: moduli compresi, posti per i dispositivi, valida dal… al…, stato (attiva, sospesa, scaduta) |
| **QR** | per istanza: quello in vigore, quando è stato emesso, da chi (vedi spec dell'app) |
| **Registro** | ogni azione fatta dalla console: chi, quando, su quale istanza, cosa. Non si cancella |
| **Operatori** | chi può entrare nella console e cosa può fare |

Non tiene: utenti dei locali, PIN, clienti, prenotazioni, incassi. Mostra solo dei conteggi (quanti utenti, quanti dispositivi).

## 6. Cosa cambia dentro ogni istanza

1. **Moduli a caldo (T1)**: tutti montati; un controllo unico davanti a ogni richiesta dice «questo modulo è acceso?» guardando l'elenco in memoria. Modulo spento = risposta «non compreso nella licenza» e la sua voce sparisce dal menu.
2. **Copia della licenza (T3)**: un file firmato nella cartella dati del locale. Senza console configurata vale `moduli_attivi.json` come oggi → l'osteria non cambia comportamento finché non si collega.
3. **Battito**: un lavoro di fondo come gli altri che il gestionale ha già.
4. **Porta per la console**: pochi indirizzi protetti dalla chiave d'istanza (rileggi la licenza; utenti: elenca, crea, cambia ruolo, azzera PIN). Ogni uso finisce nel registro del locale: il ristoratore vede quando chi vende è entrato.
5. **Pagina «La mia licenza»** per l'admin del locale: moduli compresi, posti usati, scadenza (sola lettura).

## 7. Le schermate della console (da disegnare prima del codice)

| Schermata | Cosa si fa |
|---|---|
| K1 Elenco istanze | stato, versione, dispositivi, moduli, scadenza a colpo d'occhio |
| K2 Scheda istanza | interruttori dei moduli, licenza, posti, QR, salute (backup, ultimo battito) |
| ~~K3 Utenti dell'istanza~~ | TOLTA il 2026-12-08 (vedi §14): gli utenti li sistema il tecnico dentro il locale |
| K4 Nuova istanza | registra un'istanza già installata e le dà chiave e licenza |
| K5 Registro | tutte le azioni, filtrabili per istanza |
| K6 Operatori | chi entra nella console; PIN generale del tecnico |
| K7 Pacchetti | i gruppi di moduli che si vendono insieme |

## 8. Ordine dei lavori proposto

| Fase | Cosa | Tocca l'osteria? |
|---|---|---|
| 0 | Schermate da guardare — FATTE come mockup il 2026-12-07/08 (§14) | no |
| 1 | Moduli a caldo nell'istanza, leggendo ancora il file locale — **2026-12-09: scritto il «portiere» in modo `registra` (strada A scelta da Marco), da pushare.** Restano per `blocca`: lavori periodici che controllano il modulo a ogni giro, menu del frontend che rilegge, connettore | sì, senza cambiare comportamento |
| 2 | Console minima: istanze + battito, in sola lettura | solo il battito |
| 3 | Istanza pulita accesa: è la prima «cliente» della console | no |
| 4 | Licenza dal centro: moduli e scadenza, provati sulla pulita | no |
| 5 | ~~Utenti dalla console (K3)~~ → utente «tecnico» e assistenza nell'istanza (richiesta dell'admin, chiusura, avviso, registro) | no, finché non si collega |
| 6 | Istanza demo | no |
| 7 | QR e posti dei dispositivi → si entra nella spec dell'app | — |
| 8 | L'osteria passa sotto la console | sì |

L'osteria entra per ultima: prima la console si prova su pulita e demo.

## 9. Punti aperti — li decide Marco (non sono tecnici)

- **Q1. DECISO (Marco, 2026-12-07):** «15 giorni prima della scadenza avvisa, ed ogni giorno dà un −1; alla scadenza si spegne, non riescono ad entrare.» Quindi: conto alla rovescia visibile a partire da un preavviso (15 giorni; il numero sta nella licenza, non nel codice), aggiornato ogni giorno; il giorno della scadenza il login è chiuso. **Pagine pubbliche (Marco, 2026-12-07: «ok la due»):** prenotazioni dal sito e carta vini restano accese per un periodo dopo la scadenza, poi si spengono; lo staff è fuori dal primo giorno. Anche questo periodo sta nella licenza, non nel codice. **Chi vede l'avviso (Marco, 2026-12-07):** «per il 75% del tempo solo gli admin; per il finale 25% tutti». Con 15 giorni: dal giorno −15 al −5 solo gli admin, gli ultimi 4 giorni tutti (il 25% si arrotonda per eccesso: meglio un giorno in più di avviso allo staff). La proporzione sta nella licenza, non nel codice. **Sospensione a mano (Marco, 2026-12-07: «sì, tanto sono due funzioni che abbiamo già, possiamo applicarle»):** due tasti distinti nella console, che riusano i due meccanismi della scadenza — «Sospendi con preavviso» fa partire lo stesso conto alla rovescia; «Blocca subito» (con conferma) chiude il login da subito, come una licenza scaduta. In entrambi i casi le pagine pubbliche seguono il loro periodo.
- **Q2. Console irraggiungibile.** Conseguenza di Q1: la data di scadenza sta scritta nella copia della licenza, quindi il locale sa da solo quando scade anche se la console non risponde. Proposta: la copia vale fino alla sua data; il rinnovo invece ha bisogno che la console sia raggiungibile. Da confermare.
- **Q3. DECISO (Marco, 2026-12-07):** «al momento sicuramente solo io». Un solo operatore, Marco. Scelta tecnica di Claude: gli operatori sono comunque un elenco (con un solo nome dentro), così aggiungerne uno domani non richiede di rifare la console; l'accesso è più forte del PIN del gestionale.
- **Q4. DECISO (Marco, 2026-12-07: «sono d'accordo sulla seconda strada»):** la console entra in un locale «come» un suo utente SOLO se l'admin del locale lo consente: un interruttore «consenti assistenza» nel gestionale del locale, a tempo. Senza consenso la console vede solo lo stato dell'istanza (versione, licenza, dispositivi, conteggi), mai i dati. Ogni ingresso resta nel registro del locale. Scartate: entrare quando si vuole con solo il registro; non entrare mai.
  - **Precisato (Marco, 2026-12-08):** «tutte le nuove istanze hanno un utente "tecnico" che entra con un PIN proprio, ma autorizzato dalla richiesta dell'assistenza da parte degli admin del singolo locale». Quindi NON si entra «come» un utente del locale: ogni istanza nasce con un utente «tecnico» suo, col suo PIN, chiuso finché un admin di quel locale non chiede assistenza. Nel registro del locale le sue azioni compaiono a nome «tecnico», come quelle di ogni altro utente. **PIN del tecnico (Marco, 2026-12-08):** «è lo stesso ma può essere diverso, il giorno che avessi tecnici diversi potrei dare io dei pin diversi in base al lavoro da gestire» — di base un PIN generale uguale per tutte le istanze; dalla console (K2, «Dai un PIN diverso») Marco può assegnarne uno diverso a un singolo locale. Il PIN da solo non apre: serve sempre la richiesta dell'admin. **Apertura e chiusura (Marco, 2026-12-08):** «resta aperta finché l'admin locale non la chiude, se il tecnico la chiude prima rimane chiusa, se il tecnico "non ha finito" ma l'admin decide di chiudere, chiude» — NESSUNA scadenza a tempo (supera «a tempo» scritto sopra il 7 dicembre). La chiude l'admin quando vuole, anche col tecnico dentro: il tecnico esce subito. Se la chiude il tecnico resta chiusa: per rientrare serve una nuova richiesta dell'admin. Da decidere: cosa può fare il tecnico (ruolo); se conta nei posti dispositivo. **Avviso «Assistenza aperta» nel locale (Marco, 2026-12-08: «forse ci sta?» — orientato a sì, consigliato da Claude, non ancora un sì pieno):** mentre l'assistenza è aperta gli admin del locale vedono un avviso fisso col tasto per chiuderla; serve perché senza scadenza a tempo un'assistenza dimenticata resterebbe aperta per sempre.
- **Q5. DECISO (Marco, 2026-12-07: «se riusciamo già la seconda sarebbe un grande passo»):** l'istanza nuova si crea dalla console con un tasto. Come, secondo Claude (vedi §12): un unico script d'installazione sul server, che fa sempre gli stessi passi; il tasto lo lancia. Vale per istanze sullo STESSO server e con indirizzo sotto un dominio nostro (es. `nome.trgb.it`); un server nuovo o un dominio del cliente restano passi a mano. Lo script si scrive e si collauda creando la pulita e la demo, poi si attacca al tasto.
- **Q6. DECISO (Marco, 2026-12-07: «metti la terza, ma sicuramente sono dei pacchetti a gruppo»):** i moduli si vendono a pacchetti (gruppi), con la possibilità di aggiungere o togliere un modulo singolo. Il pacchetto è il modo normale di vendere; sotto restano gli interruttori dei singoli moduli. La console tiene l'elenco dei pacchetti (nome + moduli compresi), modificabile, non scritto nel codice. Quali moduli stanno in quale pacchetto: da definire con Marco.
- **Q7. PROPOSTO da Claude, non contestato:** la console vive su `console.trgb.it`, per ora sullo stesso server, costruita per poter essere spostata. Le istanze create dal tasto nascono come `nomelocale.trgb.it` (approvato).
- **Q8. PROPOSTO da Claude, non contestato:** l'admin del locale vede la propria licenza in sola lettura (moduli compresi, posti usati, scadenza).
- **Utenti senza consenso:** conseguenza di Q4, la console vede quanti utenti ha un locale, non chi sono; nomi e modifiche solo con «consenti assistenza» acceso.

## 9bis. Il piano resta intero (Marco, 2026-12-07)

Claude ha messo sul tavolo quattro dubbi; Marco: «non cambio il piano, voglio una struttura con buone basi per testare tutto… è un po' il mio hobby con te». Quindi niente tagli «al minimo per il primo cliente»: si costruisce tutto, con fondamenta solide e ogni pezzo provabile su pulita e demo prima di toccare l'osteria. Approvati anche gli indirizzi `nomelocale.trgb.it` per le istanze create dal tasto. I dubbi restano qui sotto come rischi da coprire:

- **Tutto sullo stesso server dell'osteria** → va bene per provare; prima di un cliente pagante, clienti e console su un server loro.
- **Spegnimento alla scadenza** → scatta a un'ora morta e mai durante un servizio; il cliente può sempre scaricare i suoi dati anche a licenza scaduta; il contratto lo guarda chi segue Marco sul legale.
- **Posti per dispositivo dal browser** → è un contatore onesto, non un lucchetto: cancellare i dati del browser fa perdere l'attivazione, lo stesso iPhone può contare due volte.
- **Lentezza a ondate del 3/12** (richieste verso TheFork indiziate, mai provato) → da capire prima di mettere altri ristoranti sullo stesso motore: log delle richieste lente.

## 13. I pacchetti (Marco, 2026-12-07)

«Cassa è un modulo a sé con la gestione di quella e la presa comande. Cantina e vini fa modulo a sé. Dipendenti e turni fa modulo a sé. Statistiche dentro nel base. Prenotazioni e clienti è un modulo a sé. Sito e comunicazioni è un modulo a sé. Aggiungerei modulo marketing con la gestione mail e WhatsApp.»

| Pacchetto | Moduli di oggi che contiene | Stato |
|---|---|---|
| **Base** (sempre compreso) | statistiche + la base (utenti, notifiche, permessi…) | deciso |
| **Cassa** | cassa (chiusure, corrispettivi, contanti) + comande | deciso |
| **Cantina** | vini | deciso |
| **Dipendenti e turni** | dipendenti | deciso |
| **Prenotazioni e clienti** | prenotazioni + clienti, **con dentro posta e WhatsApp** | deciso |
| **Sito e comunicazioni** | sito (visite del sito) + comunicazioni (newsletter e campagne) | deciso |
| **Cucina** | ricette, cucina (scorte, frigoriferi, produzioni), menu e carta, task manager / HACCP | proposta di Claude, **confermata da Marco il 2026-12-08** |
| **Amministrazione** | acquisti, banca, controllo di gestione, pratiche | proposta di Claude, **confermata da Marco il 2026-12-08** |

**Precisazione di Marco (2026-12-07, dopo aver saputo che posta e WhatsApp oggi stanno dentro Clienti):** «ok non staccarli, mail e WA restano inclusi in quel pacchetto. E sito e comunicazioni stanno con le newsletter e le campagne.» Quindi niente lavoro di separazione nel codice: i pacchetti ricalcano i moduli come sono oggi. Il pacchetto «Marketing» che aveva ipotizzato non nasce come pacchetto a parte: il suo contenuto è già in «Prenotazioni e clienti» (posta, WhatsApp) e in «Sito e comunicazioni» (newsletter, campagne).

**Minimo di vendita (Marco, 2026-12-07):** «il minimo sarà sempre 2 pacchetti: Base + Cassa; Base + Cantina; Base + ecc.» Una licenza ha sempre il Base più almeno un altro pacchetto. La console non lascia salvare una licenza col solo Base, né togliere l'ultimo pacchetto a un'istanza attiva (per fermare un cliente ci sono «Sospendi con preavviso» e «Blocca subito»).

## 14. Le schermate disegnate (2026-12-07 / 08)

Mockup su tela Claude «Console TRGB — scheda di un'istanza» (https://claude.ai/artifact/9gbLVUZGyNaSoubWRSiczR): K1 elenco istanze, K2 scheda di un'istanza, K4 nuova istanza, K5 registro, K6 operatori, K7 pacchetti (coi nomi veri dei moduli letti da `core/moduli/*/module.json`). Dati inventati. Il giro delle schermate è completo.

Scelte di Marco:

- **K2 — moduli singoli dietro il link «Moduli uno per uno»** (2026-12-07): nella scheda si vedono solo i pacchetti.
- **K1 — niente fascia «Da guardare» in cima** (2026-12-08): lo stato sta scritto su ogni riga.
- **Utente «tecnico» in ogni istanza** (2026-12-08): vedi Q4. Nei mockup: K4 lo crea tra i passi, K2 lo conta a parte negli Utenti, K5 mostra «Il tecnico è entrato / è uscito».
- **K4 — primo admin con PIN provvisorio** (2026-12-08): la console lo mostra una volta sola alla creazione; vale solo per il primo accesso e va cambiato subito; la console non conosce mai il PIN definitivo. Al cliente si consegnano separati QR e PIN. In K2 c'è «Rigenera PIN provvisorio» finché il primo admin non è entrato. Perché: il QR è stampato o inoltrato, e col solo nome il primo che lo inquadra diventerebbe admin. NON chiude P6 di `spec_app_attivazione_licenze.md`: P6 chiede se OGNI dispositivo nuovo, dopo il QR, deve avere il PIN di un admin; qui è deciso solo come nasce il primo admin. P6 resta aperto.

- **K3 — Utenti TOLTA dalla console (Marco, 2026-12-08: «ok»):** con l'utente «tecnico» la console non ha più niente da mostrare sugli utenti; il tecnico entra nel TRGB del locale e li sistema con la pagina utenti che c'è già. Alla console resta solo il conteggio (in K2). Nomi e PIN non escono mai dal locale. Va tolta anche dall'elenco di §7 e dall'ordine dei lavori di §8 (fase «utenti»).
- **K6 — Operatori disegnata** (2026-12-08): elenco di chi entra nella console (solo Marco, proprietario non rimovibile, «Aggiungi operatore»), PIN generale del tecnico con «Cambia PIN generale», locali con PIN diverso, assistenze aperte adesso.
- **Accesso alla console (Marco, 2026-12-08): «per ora solo PIN»** — niente secondo fattore per ora. Nota: in §10 Rischi c'era «accesso forte per gli operatori»; resta come rafforzamento futuro, non è nel primo giro.

Proposte di Claude nei mockup, non ancora confermate da Marco:

- pagine pubbliche accese per 30 giorni dopo la scadenza (il numero è solo un esempio, da decidere; va comunque nella licenza, non nel codice);
- alla creazione, scelta «vuota / con i dati finti della demo»;
- l'indirizzo `nome.trgb.it` non si cambia dopo la creazione;
- K6: cambiando il PIN generale la console lo consegna a tutti i locali che usano quello generale, e un tecnico già dentro non viene buttato fuori; riquadro «Assistenze aperte adesso»;
- K5: finestra di 30 giorni nel registro (quanto tenerlo non è deciso);
- K7: tasto «Modifica» su ogni pacchetto e regola «spostare un modulo cambia subito tutti i locali che li hanno, la console prima dice quali»;
- tasti «Bussa ora», «Apri il locale», «Cambia preavviso», «Cambia numero» (dispositivi), «Prova senza creare».

## 10. Rischi

| Rischio | Come si copre |
|---|---|
| La console diventa il punto debole di tutti i clienti | i locali lavorano con la copia della licenza; la console non tiene dati dei ristoranti; accesso forte per gli operatori |
| Un modulo spento per errore durante il servizio | conferma prima di spegnere, registro, riaccensione immediata (a caldo) |
| Il controllo dei moduli sbaglia a chi appartiene un indirizzo | la mappa esiste già e gira dal 2 maggio; in Fase 1 un periodo in cui il controllo registra soltanto, senza bloccare |
| Chiave d'istanza rubata | vale per un solo locale, si cambia dalla console, ogni uso è nel registro del locale |

## 11. Riferimenti

- Q: #488 (questa), #470 (app, QR, licenze a dispositivi), #467 (tre istanze).
- `docs/spec_app_attivazione_licenze.md`, `docs/architettura_locale.md`, `docs/refactor_monorepo.md` (R8: moduli per locale), `docs/installazione_nuovo_server.md`.
