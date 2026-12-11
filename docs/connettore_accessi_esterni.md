# Accessi esterni e registro del connettore MCP

> **Tipo:** 📄 pagina wiki · **Stato:** primo pezzo scritto l'11/12/2026 (sola lettura, con il pannello in Impostazioni) — da pushare, pannello da provare a schermo, e da provare con un servizio vero · **Ultima verifica:** 2026-12-11
> **Vedi anche:** [connettore_mcp.md](connettore_mcp.md) (il connettore, l'OAuth, gli strumenti), [architettura_mattoni.md](architettura_mattoni.md) (M.G permessi, M.K connettore)

**Classificazione:** `[core]`, platform, mattone **M.K**.
**Origine:** Marco, 11/12/2026: «come possiamo aprirlo all'esterno con sicurezza, tracciamento di quello che viene fatto». E poi: «Scriviamo tutto, poi per il primo connettore facciamo una prima parte di sola lettura, poi vediamo i privilegi da dare, però sistemiamo già il codice».

---

## 1. Cosa fa

Fino a oggi in `/mcp` entravano solo Claude (OAuth, ritorno a claude.ai) e Q (la sua chiave). Un **accesso esterno** è il modo per far entrare un altro servizio (un altro agente, un'altra AI) senza dargli le chiavi di casa:

- **ha un nome**, scelto da Marco: si legge sulla pagina di autorizzazione e nel registro;
- **ha i suoi indirizzi di ritorno**: il servizio viene accettato dall'OAuth solo perché esiste un accesso attivo con quell'indirizzo. Niente più indirizzi da aggiungere nel codice;
- **ha un livello**, imposto dal server. Oggi esiste solo **sola lettura**: passano soltanto gli strumenti che leggono;
- **ha le sue aree**: fuori da quelle non vede e non chiama niente;
- può avere una **scadenza** e si **revoca** in un colpo: dalla chiamata dopo non apre più niente.

In più c'è il **registro**: ogni chiamata a uno strumento, di chiunque (Claude, Q, esterni), lascia una riga.

Quello che **non cambia**: per autorizzare serve sempre un amministratore con utente e PIN sulla pagina di TRGB, e i ruoli di quell'utente si rileggono a ogni chiamata. L'accesso esterno **toglie**, non aggiunge: un esterno può al massimo quello che può l'utente che l'ha autorizzato, dentro livello e aree. Per Claude e Q non cambia niente, a parte la riga nel registro.

## 2. Com'è fatto

| Pezzo | Dove | Cosa fa |
|---|---|---|
| Accessi e registro | `app/connettore/accessi.py` 1.0 (nuovo) | crea, cambia, revoca, rilegge un accesso; `permesso(accesso, area, sola_lettura)`; scrive e legge il registro. Solo sqlite e libreria standard |
| Tabelle | `app/models/connettore_db.py` 1.2 | `connettore_accessi`, `connettore_registro`; colonna `accesso_id` su `connettore_oauth_codici` e `connettore_oauth_token` (NULL = Claude, come prima). In `connettore.sqlite3`, schema al boot |
| OAuth | `app/connettore/oauth.py` 1.3 | l'indirizzo di ritorno è ammesso se è di Claude, di localhost, o di un accesso **attivo** (riletto ogni volta); la pagina del PIN dice nome, livello e aree; codice e token nascono legati all'accesso; a ogni chiamata e a ogni rinnovo l'accesso si rilegge: revocato o scaduto, il token non apre più niente |
| Controllo | `app/connettore/server.py` 1.31, `_strumento` | ogni strumento ha un'**area** (data dal gruppo in cui è registrato) e sa se è di sola lettura (l'annotazione che aveva già). Davanti a ogni chiamata: se chi chiama è un accesso esterno, passa solo con area concessa e livello sufficiente; se no torna un errore leggibile (403) e nel registro resta «negato» |
| Vetrina | `server.py`, classe `Vetrina` | a un accesso esterno l'elenco degli strumenti (`tools/list`) mostra solo quelli che può chiamare. È cortesia: il no vero è nel controllo |
| Strumenti | `server.py`, `_strumenti_accessi` | `accessi_esterni_elenco`, `accesso_esterno_crea`, `accesso_esterno_modifica`, `accesso_esterno_revoca`, `connettore_registro`. Solo superadmin (Marco o Q), mai da un accesso esterno |
| Script | `scripts/connettore.py` | le stesse cose dal VPS: `--accessi`, `--aree`, `--nuovo-accesso`, `--revoca-accesso`, `--registro` |
| Rotte del pannello | `app/routers/connettore_router.py` 1.0 | `/connettore/` (chi è collegato), `/connettore/accessi/` (nuovo, modifica, revoca), `/connettore/autorizzazioni/{famiglia}/revoca`, `/connettore/registro/`. Solo superadmin. Il lettore generale (`trgb_leggi`) non le legge: `/connettore` è fra i percorsi esclusi |
| Pannello | `frontend/src/pages/admin/ConnettoreImpostazioni.jsx` 1.0, linguetta «🔌 Connettore» di `ImpostazioniSistema.jsx` 1.10 | Marco, 11/12/2026: «Dentro TRGB, è il suo connettore» (non in Q). Chi è collegato (Claude per autorizzazione, Q, accessi esterni con livello, aree, scadenza), «+ Nuovo accesso», Modifica, Revoca, «Cosa ha fatto», registro con periodo e filtri. La vede solo il superadmin |

**Chi è chi.** Il token di un accesso esterno porta l'utente che ha autorizzato (per i ruoli, come sempre) e l'id dell'accesso (per livello e aree). Se domani un accesso scriverà, firmerà `<nome accesso> (<utente>)`.

**Nel dubbio è no.** Uno strumento registrato senza area, un'area sconosciuta, un livello che il codice non conosce, un accesso sparito dal database: per un esterno sono tutti «no».

## 3. Le aree

| Area | Strumenti di sola lettura che apre | Strumenti che scrivono (oggi chiusi agli esterni) |
|---|---|---|
| `lettore` | `trgb_mappa`, `trgb_leggi` | 0 |
| `pratiche` | `pratiche_elenco`, `pratiche_riepilogo`, `pratica_leggi` | 5 |
| `personale` | `candidati_elenco`, `scadenze_dipendenti_elenco` | 4 |
| `scadenziario` | `scadenziario` | 1 |
| `prenotazioni` | `prenotazioni_giorno`, `prenotazioni_periodo` | 2 |
| `incassi` | `incassi_riepilogo` | 0 |
| `ricette` | `ricette_cerca`, `ricetta_leggi`, `ingredienti_cerca` | 5 |
| `posta` | `posta_trgb_elenco`, `posta_trgb_leggi`, `posta_elenco`, `posta_leggi`, `posta_bozze` | 6 |
| `whatsapp` | `whatsapp_conversazioni`, `whatsapp_cerca`, `preventivi_inviati` | 1 |
| `template` | `risposte_template`, `risposta_da_template` | 0 |
| `preventivi` | `preventivi_elenco`, `preventivo_leggi`, `preventivi_senza_risposta`, `preventivo_testo_cliente`, `menu_libreria` | 9 |
| `sito` | `visite_sito_riepilogo` | 0 |
| `notifiche` | — | 1 |

**Mai a un esterno**, qualunque livello abbia: `browser` (`accesso_browser`, il link che apre il gestionale come Q superadmin) e `connettore` (gli strumenti degli accessi e il registro).

Tre cose da sapere prima di dare un'area:

- **`lettore` apre tutto.** `trgb_leggi` legge qualsiasi lettura dell'API coi permessi di chi ha autorizzato: buste paga, banca, fatture, clienti. Darla vuol dire dare la lettura dell'intero gestionale.
- **`posta` comprende le caselle personali** che vede chi autorizza: se autorizza Marco, anche `marco@`.
- **Posta, WhatsApp, prenotazioni, personale e preventivi contengono dati di clienti e dipendenti.** Darli a un servizio esterno vuol dire mandare quei dati a un altro fornitore: è una scelta di Marco, area per area.

## 4. Il registro

Una riga per chiamata in `connettore_registro`: quando, chi (l'utente o «Q»), accesso esterno (id e nome, se c'è), strumento, area, se scrive, esito (`ok` / `errore` / `negato`), dettaglio (il messaggio dell'errore, o «N risultati»), argomenti, millisecondi.

- Gli **argomenti** sono accorciati (120 caratteri a testo, 10 elementi a lista) e i campi che si chiamano codice, pin, password, token, segreto, chiave sono nascosti. Servono a capire su cosa si è lavorato, non a rifare la chiamata.
- I **risultati** non si copiano nel registro.
- Il registro **non ferma mai uno strumento**: se non riesce a scrivere lo dice nel log del backend e la chiamata va avanti.
- Parte dal primo avvio dopo il push: prima non c'è niente.

Si legge con `connettore_registro` (filtri: giorni, accesso, solo esterni, utente, strumento, esito, solo scritture; in testa il riepilogo di chi ha fatto quanto) o sul VPS con `python3 scripts/connettore.py --registro`.

## 5. Come si collega un servizio

1. Il servizio dice qual è il suo **indirizzo di ritorno OAuth** (https, esatto).
2. Marco decide nome, aree, eventuale scadenza. Da Impostazioni › 🔌 Connettore › «+ Nuovo accesso». Oppure in chat con Claude o Q: «crea un accesso esterno per …» (`accesso_esterno_crea`, dopo il suo sì). Oppure sul VPS: `python3 scripts/connettore.py --nuovo-accesso "Nome" --ritorno https://… --aree prenotazioni,pratiche`.
3. Il servizio si collega a `https://<dominio del backend>/mcp` come farebbe Claude: si registra da solo, apre la pagina di TRGB.
4. Sulla pagina Marco legge «**Nome** si collega come accesso esterno **Nome**: **sola lettura**, aree …» ed entra con utente e PIN.
5. Da lì il servizio vede solo i suoi strumenti. Per chiuderlo: `accesso_esterno_revoca` o `--revoca-accesso <id>`.

Un accesso creato e mai autorizzato non apre niente. Un accesso revocato non si riapre: se ne crea un altro.

## 6. Decisioni

**Di Marco (11/12/2026):**
1. Il connettore si apre all'esterno, con sicurezza e tracciamento.
2. Si scrive tutta la struttura; il primo servizio esterno entra in sola lettura; i privilegi di scrittura si decidono dopo.

**Prese da Claude scrivendo, da confermare a Marco:**
1. Creare, cambiare, revocare gli accessi e leggere il registro: **solo superadmin**.
2. Il registro segna **tutte** le chiamate, anche quelle di Claude e di Q, non solo degli esterni.
3. Argomenti accorciati, codici nascosti, risultati non copiati (§4).
4. Le aree sono i gruppi di strumenti del server (§3), non i moduli.
5. Un accesso è «un servizio col suo indirizzo di ritorno»; chi lo autorizza gli presta i propri ruoli, dentro livello e aree.
6. Il registro non si cancella da solo: quanto tenerlo è una soglia da decidere (vedi §8).

## 7. Prove (2026-12-11)

`tests/test_connettore_accessi.py`, 25 prove verdi, in un ambiente con `mcp` 2.3.0 e FastAPI, su un `connettore.sqlite3` vuoto:

- accessi: dati sbagliati rifiutati (http, asterischi, frammento, indirizzi di Claude, aree riservate o inventate, scadenza passata, livello non previsto), nome e ritorno che non si ripetono, scadenza, modifica, revoca che chiude solo i token di quell'accesso;
- controllo: Claude e Q passano come prima; un esterno legge nell'area concessa, viene fermato su scrittura, area non data, strumento senza area, accesso revocato; il cambio di aree vale dalla chiamata dopo;
- ogni strumento vero ha un'area; a un esterno con **tutte** le aree arrivano solo letture e mai gli strumenti riservati;
- OAuth: registrazione rifiutata senza accesso e accettata con; token legato all'accesso che resta legato dopo il rinnovo; accesso revocato o scaduto → il token e il rinnovo non aprono più niente;
- **giro vero su HTTP** (client MCP dell'SDK contro `/mcp`): con un token di Claude tutti gli strumenti (68 nella prova, dove manca il lettore generale che vuole il gestionale intero), con quello di un esterno su pratiche e prenotazioni 5; tre chiamate vietate tornano «negato» e sono nel registro; registrazione → pagina → PIN sbagliato → PIN giusto → codice → token; dopo la revoca il client registrato non riesce più a farsi autorizzare; Claude si autorizza come prima, con la stessa pagina di prima;
- nella stessa sessione MCP, cambiando token a metà, vale il token di **quella** richiesta (provato a mano);
- rotte del pannello: 403 a un admin che non è superadmin, giro completo (crea, cambia, autorizzazioni, registro coi filtri, revoche), e il lettore generale che non vede `/connettore`.

**Non provato:** il pannello a schermo (il JSX è solo letto da Babel, senza identificatori sospesi); un servizio esterno vero; il backend intero avviato con queste modifiche (`main.py` non è cambiato); il connettore di claude.ai e Q dal vivo dopo il push; `tests/test_connettore_preventivi.py` (vuole la copia dei DB del locale).

## 8. Resta da fare

- **Privilegi di scrittura** (decisione di Marco): altri livelli oltre la lettura. La proposta dell'11/12: «lettura più bozze» e, per le azioni che non si annullano (mandare mail e WhatsApp, eliminare), una **coda in TRGB che approva Marco** dalla pagina, così il «sì di Marco» lo garantisce il server.
- **Notifica a Marco** quando un esterno viene autorizzato o prova una cosa vietata (campanello, tipo dedicato).
- **Tenuta del registro**: per quanto conservarlo. È una soglia: va nelle impostazioni, non nel codice.
- **Servizi che chiamano da un browser**: `sicurezza()` ammette come origine solo il gestionale, claude.ai e localhost. Un servizio che chiama da server (il caso normale) non ne risente.
- `docs/connettore_mcp.md` §4: le righe dei cinque strumenti nuovi stanno qui, là c'è solo il rimando.

## 9. Dopo il push (Marco)

1. Nel log del backend: «🔌 Connettore MCP attivo…» come sempre.
2. Ctrl+Shift+R, poi Impostazioni › 🔌 Connettore: si vedono Claude e Q fra i collegati e il registro comincia a riempirsi. In una chat con Claude: «che accessi esterni ci sono?» → nessuno.
3. Quando il servizio dà il suo indirizzo di ritorno: creare l'accesso con le aree scelte, farlo collegare, autorizzarlo dalla pagina, poi guardare nel registro cosa ha chiamato.
