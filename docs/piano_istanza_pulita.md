# Piano — l'istanza pulita (prima «cliente» della console)

**Stato:** piano, 2026-12-11. Nessun codice scritto, niente toccato sul server.
**Perché adesso:** i moduli a caldo sono in linea in modo `registra` (push `8055d6f0` e `e575ee29`). Per vederli bloccare davvero serve un locale con moduli spenti, e non può essere l'osteria. È la Fase 3 di `spec_console_centrale.md` e la seconda delle tre istanze volute da Marco (osteria, pulita, demo).

## Cosa ho trovato leggendo e provando (2026-12-11)

1. **Un'installazione vuota oggi non parte.** Provato in una copia, con la cartella dati vuota e senza segreti: l'avvio si ferma alla migrazione `011` con `no such table: fe_fatture`. Facendo girare tutte le 271 migrazioni su un database vuoto: 235 passano, 11 sono dell'osteria e si saltano, **25 falliscono** (22 per una tabella che non c'è: `fe_fatture`, `fe_righe`, `vini_magazzino`…). Motivo: quelle tabelle nascono altrove (all'import dei router, o dal file `006_*.sql` che il runner non esegue), dopo le migrazioni. Sull'osteria non si vede perché le tabelle ci sono da anni.
2. **Il locale `trgb` esiste già a metà** (`locali/trgb/`: marchio neutro, `env.production` con porta 8001 e servizi `trgb-backend-trgb`), pensato per `trgb.it` come demo. Mai messo in linea, cartella dati vuota.
3. **`locali/_template/`** ha i modelli dei file di un locale nuovo; `seeds/` e `data/` sono vuoti.
4. **Il frontend è costruito per un locale solo** (`VITE_TRGB_LOCALE`, indirizzo del backend dentro la build): ogni istanza vuole la sua build in una sua cartella.
5. Sul server c'è un solo backend (porta 8000); `git clean -fd` dell'hook non tocca i file ignorati da git, quindi `locali/<id>/data/` resta.

## I passi, in ordine

| # | Cosa | Dove si prova | Tocca l'osteria? |
|---|---|---|---|
| 1 | **Schema di partenza.** Uno strumento legge la STRUTTURA (non i dati) dei database dell'osteria e la salva nel repo; un'installazione con la cartella dati vuota crea i database da lì e segna le migrazioni come già fatte. Le migrazioni vecchie non si riscrivono. | copia di prova, cartella vuota: il backend deve partire e rispondere | no (sull'osteria i database esistono: il ramo nuovo non scatta) |
| 2 | **Primo accesso.** Senza `users.json`: primo admin con PIN provvisorio e utente «tecnico», come deciso l'8/12. Per ora da uno script, non dalla console. | copia di prova | no |
| 3 | **Dati di partenza minimi.** Quello che serve perché le pagine non siano rotte da vuote (categorie, impostazioni di base). Si scopre girando le pagine dell'istanza vuota. | copia di prova, giro pagine | no |
| 4 | **Script di installazione**, con modo «prova senza creare»: cartella del locale, file di configurazione, servizio del backend su una porta sua, build del frontend in una cartella sua, sito nginx, certificato. | prima a secco, poi sul server | no (servizi e cartelle separati) |
| 5 | **Messa in linea della pulita** sul server dell'osteria. I passi con `sudo` e il DNS li fa Marco. | server | no |
| 6 | **Portiere in `blocca` sulla pulita**: spegnere e accendere moduli, vedere menu, pagine e lavori periodici. Serve anche la pagina «modulo non attivo». | pulita | no |

Dopo: console minima che la governa (Fase 2 e 4 della spec), poi la demo.

## Cosa deve decidere Marco

- **Nome e indirizzo della pulita.** Proposta: locale `pulito`, indirizzo `pulito.trgb.it`; il locale `trgb` già pronto resta per la demo su `trgb.it`.
- **DNS di `trgb.it`**: serve un record per `pulito.trgb.it` (o il jolly `*.trgb.it`, che copre anche le istanze future). Lo aggiunge Marco dal pannello del dominio.

## Cosa NON è in questo piano

Console, licenza, QR e dispositivi, demo coi dati finti: vengono dopo. Qui si arriva solo ad avere un secondo TRGB vuoto che parte, si apre e a cui si possono spegnere i moduli a mano dal file.

## Rischi

| Rischio | Come si copre |
|---|---|
| Lo schema di partenza resta indietro rispetto alle migrazioni nuove | lo strumento lo rigenera; una prova automatica crea un'installazione vuota e la avvia a ogni cambio |
| Il ramo «cartella vuota» scatta per errore sull'osteria | scatta solo se NON esiste nessun database; con un database presente si va come oggi |
| Due backend sullo stesso server si pestano (porte, upload, lavori periodici) | porta, cartella upload e file di ambiente separati per istanza; i lavori periodici senza credenziali non fanno niente |
| Dati dell'osteria finiti nello schema | lo strumento salva solo `CREATE TABLE/INDEX/VIEW/TRIGGER`, mai righe; controllo sul file prima di salvarlo |
