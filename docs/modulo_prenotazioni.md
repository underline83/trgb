# Modulo Prenotazioni — TRGB Gestionale

> **Tipo:** 📄 pagina wiki · **Stato:** attuale · **Ultima verifica:** 2026-11-13
> **Vedi anche:** [modulo_preventivi.md](modulo_preventivi.md), [modulo_clienti_crm.md](modulo_clienti_crm.md), [architettura_mattoni.md](architettura_mattoni.md), [modulo_comande.md](modulo_comande.md) (la Comanda lega il tavolo a chi è seduto: legge da `prenotazioni_giorno_service` e, dalla 2.2, **scrive** con le funzioni del Planning — «Seduto» sul tavolo del conto, prenotazione «Walk-in» di oggi per chi non ha prenotato, «Completata» alla chiusura; interruttore in Comanda › Impostazioni)

**Versione modulo (`versions.jsx`):** prenotazioni v2.34
**Sezione top-level:** `/prenotazioni` (menu moduli: 📅 Prenotazioni)
**Backend:** router `app/routers/prenotazioni_router.py`, prefix `/prenotazioni/*`; integrazione TheFork in `app/routers/prenotazioni_thefork_router.py` + `app/services/thefork_service.py` (§12)
**DB:** `clienti.sqlite3` (condiviso col CRM, path live `locali/tregobbi/data/`)
**Roadmap:** sezione `PR.` di [roadmap.md](roadmap.md)

---

# 1. Panoramica

Agenda prenotazioni interna dell'osteria: planning giornaliero pranzo/cena, vista settimanale, mini-calendario mensile, mappa tavoli serale con assegnazione, editor piantina, impostazioni (capienze, slot, template WhatsApp). Le **Fasi 1 (Agenda) e 2 (Mappa Tavoli)** della spec originale sono implementate e live; le **Fasi 3 (widget pubblico), 4 (email transazionali) e 5 (distacco TheFork Manager)** no — vedi §10 e roadmap §PR.

Il modulo NON duplica dati: usa la tabella `clienti_prenotazioni` del CRM, la stessa popolata dall'import TheFork XLSX (che resta una funzione del modulo Clienti, vedi [modulo_clienti_crm.md](modulo_clienti_crm.md)). Prenotazioni importate e manuali convivono, distinte dal campo `fonte`.

**Stato d'uso (dati DB al 2026-08):** ~32.500 prenotazioni, tutte da import TheFork (`fonte='thefork'` ~30.200, `fonte='widget'` = storico Booking Module TF ~2.300, `fonte='manuale'` 0). L'inserimento manuale è disponibile ma TFM è ancora il canale d'inserimento primario; il distacco (Fase 5) non è iniziato. Tavoli censiti: 3; nessun layout né combinazione salvati.

# 2. Capability

Codici dall'audit 2026-05-19 (`docs/audit-2026-05-19/01_AUDIT_PER_MODULO.md`).

| Codice | Cosa fa | Riferimento | Audience | Stato docs |
|---|---|---|---|---|
| C-P-001 | Planning giornaliero pranzo/cena con dati cliente CRM | `GET /prenotazioni/planning/{data}` — `prenotazioni_router.py:172` | sala | ✅ |
| C-P-002 | Riepilogo settimanale (7 giorni, count+pax per turno) | `GET /prenotazioni/settimana/{data}` — `:273` | sala | ✅ |
| C-P-003 | Conteggi mensili per mini-calendario (con saturazione) | `GET /prenotazioni/calendario/{anno}/{mese}` — `:337` | sala | ✅ |
| C-P-004 | Crea prenotazione manuale (+ cliente CRM al volo) | `POST /prenotazioni/` — `:379` | sala | ✅ |
| C-P-005 | Modifica prenotazione (ricalcola turno se cambia ora): dal 2.23 «✏️ Modifica» nel Planning (PrenotazioniForm con prop `prenotazione`), cambio cliente, avviso per le TheFork | `PUT /prenotazioni/{id}` | sala, sommelier, admin | ✅ |
| C-P-006 | Cambio stato rapido con transizioni validate | `PATCH /prenotazioni/{id}/stato` — `:1124` | sala | ✅ |
| C-P-007 | Cancella (soft: stato → CANCELED) | `DELETE /prenotazioni/{id}` — `:1171` | sala | ✅ |
| C-P-008 | Config modulo (capienze, slot, soglia, template WA…) | `GET/PUT /prenotazioni/config` — `:454, :467` | admin (solo UI, vedi §9) | ✅ |
| C-P-009 | Autocomplete clienti CRM per il form | `GET /prenotazioni/clienti/search?q=` — `:491` | sala | ✅ |
| C-P-010 | Link WhatsApp precompilato conferma/reminder (M.C) | `GET /prenotazioni/{id}/wa-link?tipo=` — `:1200` | sala | ✅ |
| C-P-011 | Lista tavoli attivi + combinazioni | `GET /prenotazioni/tavoli` — `:529` | sala | ✅ |
| C-P-012 | Occupazione tavoli per data/turno (dropdown form) | `GET /prenotazioni/tavoli/disponibili/{data}/{turno}` — `:559` | sala | ✅ |
| C-P-013 | CRUD tavoli (crea, modifica, disattiva) | `POST/PUT/DELETE /prenotazioni/tavoli[/{id}]` — `:659, :687, :752` | admin (solo UI) | ✅ |
| C-P-014 | Salvataggio posizioni in blocco (drag & drop editor) | `PUT /prenotazioni/tavoli/batch/posizioni` — `:721` | admin (solo UI) | ✅ |
| C-P-015 | Layout sala salvabili + attivazione | `GET/POST/PUT/DELETE /tavoli/layout[/{id}]` + `PUT /{id}/attiva` — `:771-:871` | admin (solo UI) | ✅ |
| C-P-016 | Combinazioni tavoli (API senza UI, vedi §9) | `GET/POST/DELETE /tavoli/combinazioni[/{id}]` — `:890, :903, :921` | — | ⚠️ |
| C-P-017 | Mappa serale: stato tavoli + prenotazioni senza tavolo | `GET /prenotazioni/tavoli/mappa/{data}/{turno}` — `:940` | sala | ✅ |
| C-P-018 | Assegna/rimuovi tavolo a una prenotazione | `PUT /prenotazioni/tavoli/assegna/{pren_id}` — `:1029` | sala | ✅ |
| C-P-019 | Webhook TheFork: riceve gli avvisi (prenotazione/cliente creato o modificato), li registra e li elabora in background | `POST /prenotazioni/thefork/webhook?token=` — `prenotazioni_thefork_router.py:webhook_thefork` | TheFork (pubblico, token) | 🆕 |
| C-P-020 | Stato integrazione (webhook, credenziali, ristorante, ultimo avviso) | `GET /prenotazioni/thefork/stato` | admin | 🆕 |
| C-P-021 | Registro avvisi TheFork con filtro per stato | `GET /prenotazioni/thefork/eventi` | admin | 🆕 |
| C-P-022 | Riprova un avviso / rielabora tutti quelli in sospeso | `POST /prenotazioni/thefork/eventi/{id}/riprova`, `POST /prenotazioni/thefork/elabora` | admin | 🆕 |
| C-P-023 | Prova connessione API TheFork (token + permessi) | `POST /prenotazioni/thefork/prova-connessione` | admin | 🆕 |
| C-P-024 | Recupera un periodo da TheFork (per data modifica o data pasto) | `POST /prenotazioni/thefork/sincronizza` | admin | 🆕 |
| C-P-025 | Bollino cliente nel Planning (Prima visita / Occasionale / Frequente, soglia `cliente_frequente_visite`) | `GET /prenotazioni/planning/{data}` → `bollino`, `visite_precedenti` | sala | 🆕 |
| C-P-026 | Timeline sala: coperti e tavoli in sala per orario (arrivo + durata media del turno) | `GET /prenotazioni/planning/{data}` → `timeline.pranzo/cena` | sala | 🆕 |
| C-P-027 | Possibili doppioni TheFork ↔ inserite a mano (nome, telefono, email) | `GET /prenotazioni/planning/{data}` → `possibili_doppioni` | sala | 🆕 |
| C-P-028 | Piantina per sale (schede Osteria / Dehor / Veranda), tavoli rettangolo / cerchio / rombo | `GET /prenotazioni/tavoli` → `sale`, `elementi`; `TavoliEditor`, `TavoliMappa` | admin / sala | 🆕 |
| C-P-029 | Elementi non prenotabili (bancone, colonne, scale, fioriere): crea, modifica, elimina | `POST/PUT/DELETE /prenotazioni/tavoli/elementi[/{id}]` | admin | 🆕 |
| C-P-030 | Importa piantina da file JSON (tavoli per nome + elementi, «sostituisci» disattiva i vecchi) | `POST /prenotazioni/tavoli/importa` | admin | 🆕 |
| C-P-048 | Stelle TRGB (nere, argento, oro) e pallino del segmento accanto al nome nel Planning (al posto della ⭐ VIP TheFork) — prenotazioni 2.36, 2026-11-16 | `GET /prenotazioni/planning/{data}` → `profilo` (da `clienti_profilo_service.profili`) | sala | 🆕 |
| C-P-031 | Affidabilità cliente nel Planning: no-show e cancellazioni passate (badge «N no-show», dettaglio nella riga) | `GET /prenotazioni/planning/{data}` → `no_show_totali`, `cancellate_totali` | sala | 🆕 |
| C-P-032 | Riconferma WhatsApp dal Planning (template «reminder»), segnata come inviata; contatore «da riconfermare» per turno | `GET /prenotazioni/{id}/wa-link?tipo=reminder` + `POST /prenotazioni/{id}/inviato?tipo=reminder` | sala | 🆕 |
| C-P-033 | Doppione TheFork / a mano: «Tieni quella TheFork, elimina questa» (copia nota staff, allergie, tavolo, cliente mancanti; elimina senza contarla come cancellazione) | `POST /prenotazioni/{id}/unisci-in/{altra_id}` | sala | 🆕 |
| C-P-034 | Mappa serale: clic su un tavolo libero → «Aggiungi una prenotazione» (form con tavolo e turno già scelti) / «Blocca questo tavolo» per giorno e turno (motivo facoltativo, sblocco dallo stesso menu); i tavoli bloccati non si assegnano | `POST /prenotazioni/tavoli/blocchi`, `DELETE /prenotazioni/tavoli/blocchi/{id}`; `bloccato`/`blocco` in `tavoli/disponibili` e `tavoli/mappa` | sala, sommelier, admin | 🆕 |
| C-P-035 | Fasce orarie del servizio per giorno (copia di «Andamento per fascia oraria» di TheFork Manager): fascia aperta/chiusa, coperti max, vendita online (scritta su TheFork con override availability), online max, «cosa vede il cliente su TheFork», registro; default dei limiti in Impostazioni; avviso nel form su fascia chiusa/piena | `GET/PUT /prenotazioni/fasce/{data}/{turno}`, `GET /prenotazioni/fasce/{data}/{turno}/thefork`; `fasce` nel planning | sala, capo_sala, admin (lettura: tutti) | 🆕 |
| C-P-036 | Tavoli dividibili: flag nell'Editor; dalla mappa «✂️ Dividi in due» spezza il tavolo per quel turno in «<nome>A» e «<nome>B» (metà posti e metà sagoma), assegnabili a due prenotazioni; «🔗 Riunisci» se le metà sono libere. Solo TRGB | `POST /prenotazioni/tavoli/divisioni`, `DELETE /prenotazioni/tavoli/divisioni/{id}`; metà in `tavoli/mappa` e `tavoli/disponibili` | sala, sommelier, admin | 🆕 |
| C-P-037 | Recensioni TheFork: scaricate (webhook entityType review, giro orario ultimi 14 giorni, storico a mano), collegate a cliente e prenotazione, medie 30/90 giorni, filtri (da rispondere, nuove, voto basso), risposta pubblica da TRGB, avviso admin sotto soglia, tab nella scheda cliente | `GET /prenotazioni/recensioni/`, `PUT /prenotazioni/recensioni/{uuid}/risposta`, `POST …/{uuid}/letta`, `POST …/letta-tutte`, `POST …/sincronizza` | lettura sala/admin, risposta e storico admin | 🆕 |
| C-P-038 | Prenotazioni dal sito: pagina pubblica `/prenota` (6 lingue it/en/fr/de/es/uk, `?lang=`, veste del sito con font serviti da TRGB, anche in iframe), calendario dei giorni, solo gli orari dove si entra, lista d'attesa sugli altri orari del turno, conferma automatica fino a N persone e richiesta oltre, stessi passi e controlli del form (percorso unico, 2.60), prenotazioni anche a TheFork, email al cliente (conferma, richiesta, lista d'attesa, accettata/rifiutata, promemoria, annullamento), annullamento dal link (anche su TheFork), avvisi a sala/admin | `GET /public/prenota/{info,calendario,orari}`, `POST /public/prenota` (campi `titolo`, `lista_attesa`), `GET/POST /public/prenota/annulla/{token}` (pubblici) | cliente | ⚠️ 2.67 |
| C-P-038 | «📋 Preventivo» nella riga aperta del Planning: crea il preventivo già impostato dalla prenotazione (o apre quello già collegato). Visibile solo a chi vede Clienti › Preventivi ed è admin/superadmin (le scritture dei preventivi sono admin) | `PrenotazioniPlanning.jsx` → `/clienti/preventivi/nuovo` con state `prenotazione`; `GET /preventivi?prenotazione_id=` | admin | 🆕 2026-10-20 |
| C-P-039 | Menù dell'evento confermato: quando un preventivo è confermato la prenotazione riceve `menu_evento` (menù scelto, prezzo, portate) e `preventivo_id` (mig 204; campi propri perché `menu_preset`/`nota_ristorante` li riscrive la sincronizzazione TheFork). Nel Planning 🍽️ nella riga e il menù in verde nella riga aperta | `GET /prenotazioni/planning/{data}` (campi `menu_evento`, `preventivo_id`); scritti da `app/services/evento_confermato_service.py` | tutti (lettura) | 🆕 2026-10-20 |
| C-P-040 | Widget prenotazioni incorporabile in un'altra pagina pubblica, con «Note per noi» precompilate (prima uso: pagina della gift card `/regalo`, nota «Gift card <codice>») | `Prenota.jsx:PrenotaIncorporata`, `widgetAttivo()` | cliente (pubblico) | 🆕 2026-10-25 |
| C-P-064 | Percorso unico dell'inserimento: form, sito, walk-in e connettore Q passano dagli stessi sei passi; la tabella `REGOLE` dice per ogni motivo (fascia chiusa, tetti, tavolo, capienza, TheFork) se blocca o avvisa, per l'operatore e per il cliente | `prenotazioni_inserimento_service.inserisci`, `.orari`, `.valuta`; `POST /prenotazioni/` restituisce anche `avvisi` | staff + cliente | 🆕 2026-11-27 |
| C-P-065 | Menù particolari: data e turno con un menù della libreria dei preventivi, «solo questo menù» (sul sito si vede tutto col prezzo e si conferma) o «menù o carta»; stesso controllo nel form (avviso `menu_solo`); la prenotazione porta `menu_template_id`/`menu_nome` (etichetta in Servizio/Planning, nota a TheFork, riga nell'email) | `prenotazioni_menu_service`, `GET/PUT /prenotazioni/menu-giorni/`, `GET /prenotazioni/menu-giorni/{data}/{turno}`, `DELETE /prenotazioni/menu-giorni/{id}`, `orari[].turni[].menu`, campo `menu_scelta` (form e `POST /public/prenota`), Impostazioni › Menù particolari | admin (imposta), staff e cliente | 🆕 2026-11-29 (mig 259) |
| C-P-041 | Prenotazione legata a un preventivo in attesa: ⏳ sulla riga, nella riga aperta «In attesa di conferma preventivo PRE-… — scade il gg/mm» (rosso se scaduto) con «Apri preventivo» e «🔓 Libera tavolo» (chi può creare preventivi); se cancellata, «Cancellata: <motivo>» (`motivo_cancellazione`, mig 227) | `GET /prenotazioni/planning/{data}` (`preventivo_attesa` da `evento_confermato_service.preventivi_in_attesa`, `motivo_cancellazione`) | lettura tutti; Libera tavolo admin | 🆕 2026-11-03 |
| C-P-042 | Stati in tabella: `prenotazioni_stati` (etichetta, emoji, tono, gruppi occupa/venuto/fuori/incerta/solo_trgb) e `prenotazioni_stati_transizioni` (mig 232). Badge, pulsanti di stato del Planning, filtro Archivio leggono da qui; i pulsanti mostrano solo i passaggi permessi | `GET /prenotazioni/stati/`, `app/services/prenotazioni_stati.py`, `components/statiPrenotazioni.js` | tutti (lettura) | 🆕 2026-11-13 |
| C-P-043 | «⏳ In opzione» (OPTION): tavolo tenuto fino a `tenuto_fino_al` (proposta = oggi + `opzione_giorni_default`, mai oltre il giorno), proroga dalla riga aperta o dal form; coperti a parte («+N in opzione») in Planning, Home, Lavagna, Settimana, connettore. Alla scadenza niente di automatico: avviso nel campanello una volta per data (thread orario). Vale anche sulle prenotazioni TheFork (C-P-047) | `PATCH /{id}/stato` (`tenuto_fino_al`), `PUT /{id}` (`tenuto_fino_al`), `POST /` (`stato`, `tenuto_fino_al`), `GET /opzioni-scadute/`, `prenotazioni_attese_service.controlla_opzioni` | sala/admin | 🆕 2026-11-13 |
| C-P-044 | «🕰️ Lista d'attesa» (WAITLIST): non occupa tavoli (fuori da disponibilità, motore, fasce, mappa); sezione propria nel Planning; quando nello stesso giorno/turno una prenotazione smette di tenere il tavolo (cancellata, no-show, rifiutata, tavolo liberato) avviso nel campanello con chi è in attesa | `prenotazioni_attese_service.avvisa_posto_liberato` (da cambio stato, PUT, DELETE, `libera_prenotazione`) | sala/admin | 🆕 2026-11-13 |
| C-P-045 | Preventivo → stato della prenotazione collegata: inviato (o collegato quando è già inviato) → In opzione con la scadenza del preventivo; confermato → Confermata; rifiutato/scaduto → Cancellata se era in opzione. Scritto nello storico del preventivo | `evento_confermato_service.allinea_prenotazione` (da `registra_invio`, `cambia_stato`, aggancio, collega a mano), `collega_prenotazione` | automatico | 🆕 2026-11-13 |
| C-P-046 | Stato di partenza nel form «Nuova prenotazione»: Confermata, In opzione (con data) o Lista d'attesa | `PrenotazioniForm.jsx`, `POST /prenotazioni/` | sala/admin | 🆕 2026-11-13 |
| C-P-047 | Priorità a TRGB sul descrittivo nella sincronizzazione TheFork (Marco 2026-11-13: «salvo le modifiche importanti, le cose descrittive sul nostro programma devono avere la priorità»): da TheFork passano sempre giorno, ora, coperti, canale, conto, garanzia, menù/offerta e i cambi di stato veri (cancellata, no-show, rifiutata, arrivato/seduto/al conto/andato); restano quelli di TRGB, se in TRGB c'è un valore, nota staff, occasione, tavolo, allergie, seggioloni, e lo stato «In opzione»/«Lista d'attesa»/arrivato…andato quando TheFork dice solo «prenotata»/«da confermare». La richiesta del cliente resta di TheFork | `thefork_service._priorita_trgb` (in `_sincronizza_prenotazione`, webhook e recupero periodico) | automatico | 🆕 2026-11-13 |
| C-P-047b | Il tavolo nella sincronizzazione TheFork (Marco 2026-11-26: la priorità a TRGB vale «se è stato inserito MANUALMENTE da TRGB; ma se è nato dalla prima importazione no»): `tavolo_thefork` tiene l'ultimo tavolo detto da TheFork; se `tavolo` è uguale, il tavolo segue TheFork; se è stato cambiato in TRGB (Planning, Mappa, Comanda, Q) resta quello di TRGB. Tavoli uniti confrontati senza ordine. TheFork che toglie il tavolo non lo cancella. Prenotazioni arrivate prima (colonna vuota) e con tavolo diverso da TheFork: non si sovrascrivono | `thefork_service._priorita_trgb`, `_tavolo_messo_da_thefork`; `tests/test_thefork_tavolo.py` | automatico | 🆕 2026-11-26 |
| C-P-048 | Turni chiusi dal calendario chiusure (Vendite › Chiusure, via `calendario_chiusure`): Planning con banner «🚪 Turno chiuso · motivo», Settimana («CHIUSO»/«CHIUSA» sul turno, `pranzo_chiuso`/`cena_chiuso`/`motivo_chiusura`), mini-calendario (giorno barrato, ☀/☾ sul mezzo giorno, `chiusi`). Prenotazione a mano BLOCCATA (409) se nasce o viene spostata in un turno chiuso (anche dal connettore); quelle che arrivano da TheFork entrano lo stesso | `GET /planning/{data}` (`chiusure`), `GET /settimana/{data}`, `GET /calendario/{anno}/{mese}`, `POST /`, `PUT /{id}` (`_blocca_se_chiuso`) | tutti (lettura); blocco su sala/admin | 🆕 2026-11-19 |
| C-P-049 | Chiusura TRGB → TheFork (Marco 2026-11-19: si chiude solo in TRGB, su TheFork non più a mano; l'API non legge le chiusure di TheFork Manager). Per ogni giorno/turno chiuso con data, da oggi: fasce del turno chiuse (aperta=0, online_aperta=0, `online_modo='chiusura'`) e override TheFork su tutto il turno (pranzo 06:00→soglia−15', cena soglia→23:45). Turno riaperto: fasce `chiusura` riaperte e al motore, TheFork riaperto sul turno e richiuse le fasce chiuse online per altri motivi. Gira al salvataggio del calendario e ogni 10' (anche con il motore online spento); idempotente. Il motore online vuole chiuso un turno chiuso (non lo riapre più da `ricalcola_giorno`) | `app/services/prenotazioni_chiusure_service.py` (`allinea`, ascoltatore di `calendario_chiusure`), `prenotazioni_online_auto_service.calcola` | automatico | 🆕 2026-11-19 |
| C-P-050 | Apertura di una prenotazione da link: `?apri=<id>` sul Planning apre la riga e ci scorre sopra, poi toglie il parametro. Usato dall'orario nella card «Il turno» della Home (con `/clienti/<id>` sul nome e il Planning del giorno su «📅 Prenotazioni»), link solo per chi ha i permessi — prenotazioni 2.38, home 4.4 | `PrenotazioniPlanning.jsx` (`useSearchParams`, `id="pren-<id>"`), `TurnoCard.jsx`; `GET /dashboard/home` → `prenotazioni.lista[].id/cliente_id`, `prenotazioni.data` | sala, admin | 🆕 2026-11-20 |
| C-P-051 | Prova di creazione su TheFork (Marco 2026-11-26, dopo la risposta di Régis del 25/11): da Impostazioni › TheFork crea una prenotazione finta per 2 nella prima fascia online del giorno scelto e la cancella subito; dice se il token può scrivere prenotazioni (403 = manca il permesso). Il form «Nuova prenotazione» non scrive ancora su TheFork | `thefork_prenota_service.py` (`crea_prenotazione`, `cancella_prenotazione`, `prova_creazione`), `POST /prenotazioni/thefork/prova-creazione`, `PrenotazioniImpostazioni.jsx` | admin | 🆕 2026-11-26 |
| C-P-052 | Il form è la fonte (Marco 2026-11-26): scrivendo telefono o email il form riconosce la scheda («Questo numero è della scheda…», numeri confrontati col prefisso) e il salvataggio rifiuta un cliente nuovo con un numero o un'email già di una scheda (409) | `PrenotazioniForm.jsx`, `GET /prenotazioni/clienti/riconosci`, `POST /prenotazioni/` → `clienti_riconosci_service.riconosci` | sala, capo_sala, admin | 🆕 2026-11-26 |
| C-P-053 | Prefisso per paese accanto al telefono: i più frequenti tra i clienti in cima, poi gli altri per nome; gli 00 iniziali, spazi, punti e trattini spariscono e il numero si salva col +; il paese propone la lingua | `GET /prenotazioni/prefissi/`, `app/utils/telefono.py` | sala, capo_sala, admin | 🆕 2026-11-26 |
| C-P-054 | «Chi sta prenotando?»: titolare o una persona della scheda (moglie, figlio, segreteria), anche aggiunta al volo; la prenotazione resta sulla scheda e in Planning si legge «Rosa Lucia · scheda Ravelli» | `PrenotazioniForm.jsx`, `clienti_prenotazioni.persona_nome`, `/prenotazioni/clienti/{id}/persone` | sala, capo_sala, admin | 🆕 2026-11-26 |
| C-P-055 | Invio a TheFork delle prenotazioni prese a mano: subito se l'orario è prenotabile online, altrimenti «da mandare» (riprovata a ogni giro di 15'); a TheFork vanno i dati della scheda, chi ha chiamato in nota; email di servizio per chi non ne ha una; gruppi mandati e «da confermare su TheFork»; non partono walk-in, lista d'attesa e opzioni; modifiche e cancellazioni fatte in TRGB tornano su TheFork; la sincronizzazione ritrova la stessa riga (niente doppioni). Segno sulla riga in Planning, «riprova» a mano. Interruttore in Impostazioni › TheFork, nasce spento | `thefork_invio_service.py`, `thefork_service._tieni_trgb/_email_vera`, `POST /prenotazioni/{id}/thefork/riprova`, `TheForkInvioBadge.jsx`, `PrenotazioniImpostazioni.jsx` (`InvioTheFork`) | sala, capo_sala, admin (interruttore: admin) | 🆕 2026-11-26 · non provato dal vero |
| C-P-056 | Carico sugli orari del form (Marco 2026-11-26, dal form di TheFork Manager): sotto ogni orario quanti arrivano a quell'ora e quanti coperti sono in sala sulla capienza del turno | `app/routers/prenotazioni_router.py` `get_carico`; `PrenotazioniForm.jsx` | sala, capo_sala, admin (interruttore: admin) | ✅ allineato |
| C-P-057 | Durata sulla singola prenotazione: vuota vale la regola del turno, altrimenti i suoi minuti (anche per un gruppo, che di regola terrebbe tutto il turno); la usano motore tavoli, «entra / non entra» e timeline. Mig 249 `durata_min`. Non va a TheFork | `app/services/prenotazioni_tavoli_service.py` `_intervallo`; `prenotazioni_router.py` | sala, capo_sala, admin (interruttore: admin) | ✅ allineato |
| C-P-058 | Titolo e lingua del cliente nuovo nel form (lingua proposta dal prefisso; dal 2026-12-08 il prefisso scritto nel numero, anche «+00…», sposta da solo la tendina del paese); «Apri WhatsApp con la conferma» al salvataggio di una prenotazione nuova | `PrenotazioniForm.jsx`; `prenotazioni_router.py` `crea_prenotazione` | sala, capo_sala, admin (interruttore: admin) | ✅ allineato |
| C-P-059 | Vista «Servizio» (Marco 2026-11-26, da TheFork Manager): elenco del turno e sala nella stessa schermata, selezione collegata, striscia degli orari per vedere la sala a un'altra ora, tavolo libero → nuova prenotazione con tavolo e ora, stati rapidi; due schede sul telefono. Terza vista, non sostituisce Planning né Mappa | `frontend/src/pages/prenotazioni/PrenotazioniServizio.jsx`; `prenotazioni_router.py` `get_carico` (`intervalli`) | sala, capo_sala, admin (interruttore: admin) | 🆕 2026-11-26 · non provato dal vero |
| C-P-060 | Vista «Mese» (Marco 2026-11-26, al posto della settimanale): calendario con coperti di pranzo e cena sulla capienza, opzioni, chiusure; dal turno si apre «Servizio», dal giorno il Planning | `frontend/src/pages/prenotazioni/PrenotazioniMese.jsx`; `prenotazioni_router.py` `get_mese` | sala, capo_sala, admin (interruttore: admin) | 🆕 2026-11-26 · non provato dal vero |
| C-P-061 | Giro della prenotazione in sala (Marco 2026-11-26): tasto unico Prenotato → Confermato → Seduto → libera il tavolo, passo indietro, altri cambi in «Altro». «Confermato» = `riconfermata_at` (mig 250), non uno stato | `PrenotazioniServizio.jsx` `giro`; `prenotazioni_router.py` `segna_riconfermata`; `prenotazioni_stati.py` | sala, capo_sala, admin (interruttore: admin) | 🆕 2026-11-26 · non provato dal vero |
| C-P-062 | Planning («Elenco») e Mappa Tavoli come viste di Servizio: scelta nella testata, stessa data e turno; loghetto TRGB sulle prenotazioni inserite da TRGB; Archivio con «Inserita» (quando e da chi) | `components/Testata.jsx` `SceltaVista`; `components/CanaleBadge.jsx`; `PrenotazioniArchivio.jsx` | sala, capo_sala, admin (interruttore: admin) | 🆕 2026-11-26 · non provato dal vero |
| C-P-063 | Avviso (non bloccante) quando TheFork non lascia prenotare online fasce aperte in TRGB, o il contrario (Marco 2026-11-27) | `GET /prenotazioni/fasce/{data}/{turno}/confronto-thefork`, `PrenotazioniServizio.jsx` | sala, capo sala, sommelier, admin | 🆕 |
| C-P-081 | In Servizio, sulle prenotazioni con un menù (da preventivo o messo a mano), tastino «messaggio WhatsApp per lo staff»: giorno, ora, tavolo, nome, persone, occasione, allergie e restrizioni, seggioloni, menù, nota staff e richiesta del cliente. WhatsApp si apre col testo pronto e senza destinatario: la chat dello staff si sceglie lì (Marco 2026-12-12) | `PrenotazioniServizio.jsx` 1.33, `components/menuPrenotazione.js` (`messaggioStaff`), M.C `openWhatsAppShare` (`utils/whatsapp.js` 1.1) | admin, capo sala, sala, sommelier | 🆕 2026-12-12 |
| C-P-080 | Dal form, sul cliente scelto «✏️ Scheda»: la scheda cliente si apre sopra la prenotazione per aggiunte (email) e correzioni; alla chiusura nome, telefono ed email tornano aggiornati nel riquadro; sotto il nome si legge l'email o «manca l'email» (Marco 2026-12-12) | `PrenotazioniForm.jsx` 2.12 (`ClientiScheda` embedded, caricata al bisogno) | admin, capo sala, sala, sommelier | 🆕 2026-12-12 |
| C-P-079 | Menù messo a mano su una prenotazione (form nuovo e «Modifica», negli altri dettagli): scelto da un menù della libreria dei preventivi o scritto nuovo — nome, prezzo a persona, piatti. Sulla prenotazione resta una copia ritoccabile (la libreria non cambia); il menù nuovo, con la spunta «Salvalo anche nella libreria dei menù» (solo admin), entra in libreria. Etichetta 🍽️ col nome e riquadro coi piatti in Servizio ed Elenco; il prezzo scritto vale anche nell'email al cliente. Non compare se il menù arriva da un preventivo confermato o se il giorno ha il suo menù particolare (Marco 2026-12-12) | `GET /prenotazioni/menu-libreria/`, campo `menu` su `POST /prenotazioni/` e `PUT /prenotazioni/{id}` (assente = non si tocca, nome vuoto = tolto), `prenotazioni_menu_service.metti_su_prenotazione`; mig 270 `menu_testo`/`menu_prezzo` | admin, capo sala, sala, sommelier | 🆕 2026-12-12 (mig 270) |
| C-P-078 | Elenco sul telefono: il nome della prenotazione non sparisce dietro le etichette (va a capo sotto) e a scheda aperta si legge intero (Marco 2026-12-08) | `PrenotazioniPlanning.jsx` v1.23 (`RigaPrenotazione`) | sala, capo_sala, admin | 🆕 2026-12-08 · non provato dal vero |
| C-P-077 | «Gourmantico» tra le occasioni del form prenotazione; etichetta «🎁 Gourmantico» accanto al nome in Servizio, Elenco e Mappa; la ricerca dell'Archivio guarda anche l'occasione; mig 265 la mette sulle vecchie che l'avevano in nota (Marco 2026-12-08) | `PrenotazioniForm.jsx` v2.10, `components/EtichetteCliente.jsx` v1.4, `prenotazioni_router.py`, mig 265 | sala, capo_sala, admin | ✅ allineato |
| C-P-076 | Nella scheda aperta della prenotazione, in Servizio, Mappa ed Elenco (riga aperta, «Dettagli»): «Arrivata oggi alle 10:32 · da TheFork» — quando è stata presa e da chi (Marco 2026-12-08) | `PrenotazioniServizio.jsx` v1.32, `PrenotazioniPlanning.jsx` v1.24, `components/inserita.js` | sala, capo_sala, sommelier, admin | 🆕 2026-12-08 · non provato dal vero |
| C-P-075 | Occasione in evidenza: etichetta rosa piena col simbolo (🎂 Compleanno, 🎓 Laurea, 💍 Anniversario…) subito dopo il nome, in Servizio, Elenco e Mappa; i valori inglesi di TheFork letti in italiano (Marco 2026-12-04) | `components/EtichetteCliente.jsx` (`occasioneDi`) | sala, admin | 🆕 2026-12-04 |
| C-P-074 | Vendita online automatica a «misure»: l'orario si chiude su TheFork se TheFork vende una misura che nei tavoli liberi non entra, e riapre quando torna posto (Marco 2026-11-30) | `prenotazioni_online_auto_service.py` v1.2 (`_a_misure`), `tests/test_online_auto_misure.py` | admin, capo_sala, sala | 🆕 2026-11-30 · in «prova», rigiocata su domenica 29/11 |
| C-P-073 | «Solo in TRGB» alla creazione: chi inserisce può dire che la prenotazione non deve andare a TheFork (`solo_trgb` = il perché, che si legge sul segno «solo TRGB»); non parte subito, né dalla coda, né a una modifica; resta il «Riprova» a mano. Solo per l'operatore (il sito lo ignora), il form non lo manda. Lo usa la Comanda per i tavoli aperti senza prenotazione ([modulo_comande.md](modulo_comande.md) §2 e §4) | `PrenotazioneCreate.solo_trgb`, `prenotazioni_inserimento_service.inserisci`, `thefork_invio_service.resta_in_trgb`; `tests/test_prenotazioni_solo_trgb.py` | Comanda (da `prenotazioni_giorno_service`) | 🆕 2026-11-30 · non provato dal vero |
| C-P-072 | Stress test 30/11 sul 12/01: walk-in con email sulla prenotazione (niente DOUBLE_BOOKING), ritorno da TheFork senza schede orfane, `prenotazione_aggiorna` senza errore dopo ora/persone | `thefork_invio_service.py`, `thefork_service.py`, `connettore/server.py` | sala, capo_sala, admin | 🆕 2026-11-30 · non provato dal vero |
| C-P-071 | Provenienza delle prenotazioni dal widget: `?da=` o `utm_source` del link (es. `prenota.tregobbi.it/?da=instagram`), `?ref=` del sito che lo incorpora, altrimenti il dominio da cui arriva il browser → instagram, facebook, google, ricerca, ai, sito, whatsapp, newsletter, qr, altro (Marco 2026-11-29: «registriamo cosa arriva da instagram»). Solo il widget; TheFork e staff no. Si legge in Statistiche › Canali | `prenotazioni_inserimento_service.provenienza`, `PROVENIENZE`; `prenotazioni_pubblico_router.PrenotaReq.da/ref`; `Prenota.jsx` v2.2 `PROVENIENZA`; mig 261 `clienti_prenotazioni.provenienza` | cliente (sito), admin | 🆕 2026-11-30 |
| C-P-070 | Walk-in e prenotazioni inserite già «al tavolo» vanno su TheFork solo per occupare il posto (niente messaggi al cliente); se TheFork non ha posto restano solo in TRGB (Marco 2026-11-30) | `thefork_invio_service.py` (`_di_passaggio`, `_cliente_di_passaggio`) | sala, capo_sala, admin | 🆕 2026-11-30 · non provato dal vero |
| C-P-069 | Mappa = Servizio con la sala grande: toccando un tavolo, accanto la stessa scheda di Servizio; sui tavoli persone, ora e chi viene dopo; la sistemazione della sala (sposta, unisci, blocca, dividi) dalla matita (Marco 2026-11-28) | `PrenotazioniServizio.jsx` v1.28 (`soloMappa`), `TavoliMappa.jsx` v2.14 | sala, capo_sala, sommelier, admin | 🆕 2026-11-28 · non provato dal vero |
| C-P-068 | Form a tre zone su iPad e Mac: prenotazione · altri dettagli · sala col tavolo da toccare (stato dei tavoli all'ora e per le persone scelte); filtri rapidi nell'elenco di Servizio (Marco 2026-11-28) | `PrenotazioniForm.jsx` v2.0, `components/SalaForm.jsx` v1.2 (dal 2026-12-11 le tavolate si disegnano come in Servizio e si scelgono intere), `PrenotazioniServizio.jsx` v1.24 | sala, capo_sala, sommelier, admin | 🆕 2026-11-28 · non provato dal vero |
| C-P-067 | Prenotazione segnata a orario già passato: a TheFork parte il primo quarto d'ora utile, in TRGB resta l'ora vera (Marco 2026-11-28) | `thefork_invio_service._ora_per_thefork`, `thefork_service._priorita_trgb`, mig 256 | sala, capo_sala, admin | 🆕 2026-11-28 · non provato dal vero |
| C-P-066 | In Servizio i tavoli uniti per una prenotazione restano separati finché non arriva lei, se nel turno sono anche di altri; uniti dalla sua ora (Marco 2026-11-28) | `GET /prenotazioni/tavoli/mappa/{data}/{turno}` (`pezzi`, `dalle`), `PrenotazioniServizio.jsx` v1.23 | sala, capo_sala, admin | 🆕 2026-11-28 |
| C-P-065 | Cliente cercato su TheFork per numero (Régis, TheFork, 2026-11-28; priorità a TRGB: TheFork si chiede solo se il dato manca e riempie solo i campi vuoti): `QUERY /v1/restaurants/{id}/customers/phone` col numero E.164 nel corpo (cache 5'). Nel form, numero non in nessuna scheda → nome, email, prossime prenotazioni e «Usa questi dati»; all'invio, scheda senza email → si usa e si salva l'email vera di TheFork (e `clienti.thefork_id`) invece di quella di servizio; TheFork giù → «da mandare». Email di servizio `{numero}@tregobbi.it` (mig 255), le vecchie in `thefork_email_servizio_precedenti` | `thefork_service.cerca_cliente_per_telefono`, `thefork_invio_service._completa_da_thefork`, `GET /prenotazioni/clienti/thefork`, `PrenotazioniForm.jsx` v1.12 | sala, capo_sala, sommelier, admin | 🆕 2026-11-28 · non provato dal vero |
| C-P-MCP1 | Strumenti MCP `prenotazioni_giorno`, `prenotazioni_periodo` (max 31 giorni, anche solo totali): ora, coperti, nome, stato, tavolo, note, allergie (niente telefono/email/preferenze) | `app/connettore/server.py` `_strumenti_prenotazioni` → `get_planning` | admin/sala/sommelier/contabile (Q / claude.ai) | 🆕 2026-10-16 |
| C-P-MCP2 | Strumento MCP `prenotazione_crea`: come «+ Nuova» (fonte manuale, `creato_da`/`prenotato_da` = «Q» o «claude (utente)»), cliente per id o ritrovato dal telefono, altrimenti errore con i possibili; non manda niente al cliente | `server.py` → `crea_prenotazione` + `search_clienti` | admin/sala/sommelier/contabile (Q / claude.ai) | 🆕 2026-10-16 |
| C-P-MCP3 | Strumento MCP `prenotazione_aggiorna`: cambia una prenotazione che c'è già (data, ora, coperti, tavolo anche unito «1+2+0», canale, note che sostituiscono o `aggiungi_nota` datata, richiesta del cliente, occasione, allergie, seggioloni, stato) chiamando lo stesso `PUT /prenotazioni/{id}` del «✏️ Modifica» del Planning: solo i campi passati, turno ricalcolato, `dividi_se_meta` sui tavoli. Torna la prenotazione più «prima → dopo», l'avviso del motore per tavoli se i coperti non entrano (avvisa, non blocca) e l'avviso TheFork. Non manda niente al cliente | `server.py` → `modifica_prenotazione` + `get_motore_verifica` | admin/sala/sommelier/capo_sala (Q / claude.ai) | 🆕 2026-11-13 |

Capability collegate fuori router: widget "Prenotazioni oggi" in Home e DashboardSala via `GET /dashboard/home` (`dashboard_router.py:_prenotazioni_oggi`); storico prenotazioni per cliente in `/clienti/prenotazioni` e nella scheda cliente (modulo Clienti).

# 3. Frontend

## 3.1 Route (App.jsx)

| Route | Pagina | Note |
|---|---|---|
| `/prenotazioni` | redirect | `ModuleRedirect` → planning di oggi (fallback: mappa, settimana, impostazioni) |
| `/prenotazioni/planning/:data` | `PrenotazioniPlanning` | vista principale |
| `/prenotazioni/settimana/:data` | `PrenotazioniSettimana` | |
| `/prenotazioni/mappa` e `/prenotazioni/mappa/:data/:turno` | `TavoliMappa` | |
| `/prenotazioni/tavoli` | `TavoliEditor` | tab visibile solo admin/superadmin |
| `/prenotazioni/impostazioni` | `PrenotazioniImpostazioni` | tab visibile solo admin/superadmin |

File in `frontend/src/pages/prenotazioni/`: le 5 pagine sopra + `PrenotazioniForm.jsx` (modale) + `PrenotazioniNav.jsx` (tab bar) + `components/{MiniCalendario, StatoBadge, CanaleBadge}.jsx`. Colore tema: indigo. Voci in `modulesMenu.js`: Planning, Mappa Tavoli, Settimana, Editor Tavoli (admin), Impostazioni (admin).

## 3.2 Planning giornaliero (`PrenotazioniPlanning`)

- Due tabelle (🌤️ Pranzo / 🌙 Cena) con colonne Ora, Cliente, Pax, Tavolo, Note, Stato; cancellate/no-show raggruppate in coda alla tabella.
- Header turno con conteggio e `pax / capienza (%)` colorato (verde < 70%, amber 70-90%, rosso > 90%).
- Riga colorata per stato (verde seduto/arrivato, emerald conto/uscito, blu REQUESTED, amber ritardo > 15 min con ⏰, grigio cancellata, rosso tenue no-show).
- Cliente: badge canale (`CanaleBadge`: 🍴 TheFork, 📞 telefono, 💬 WA, 🚶 walk-in, 🌐 widget, ✉️ email), link alla scheda CRM se `cliente_id` presente, ⭐ VIP, ⚠️ allergie, badge "NUOVA" per REQUESTED. Nome via COALESCE CRM → snapshot `nome_ospite` (migr. 068).
- Click riga → espansione inline con contatti, visite totali, tag CRM, allergie/preferenze, note, e azioni rapide di stato (Seduto, No-show, Cancella, Conferma per REQUESTED, Andato via, Ripristina).
- Navigazione data ◀ ▶ + "Oggi" + toggle mini-calendario (badge count/pax e saturazione per giorno).
- "+ Nuova Prenotazione" apre il form modale.
- Footer: totale prenotazioni/coperti + avviso "N senza tavolo".

## 3.3 Form nuova prenotazione (`PrenotazioniForm`)

Data; slot orari da config (pranzo/cena in base alla soglia) + orario libero; pax con stepper (1-50); canale (Telefono, WhatsApp, Walk-in, Email, Altro); autocomplete cliente (min 2 caratteri, ordinato per visite) con "Crea nuovo cliente" inline (cognome obbligatorio → creato nel CRM con `origine='diretto'` e `protetto=1`); avvisi gialli allergie/restrizioni dal CRM; dropdown tavolo con occupati disabilitati (da C-P-012); checkbox esterno; seggioloni; note staff e cliente; occasione (lista fissa: Compleanno, Anniversario, Laurea, Cresima, Battesimo, Cena aziendale, Altro); allergie segnalate.

## 3.4 Vista settimanale, mappa, editor

- **Settimana**: 7 card lun-dom con count·pax per turno, card cliccabile → planning; giorno di chiusura in grigio "CHIUSO" (vedi incoerenza §9).
- **Mappa serale** (`TavoliMappa`): SVG 900×600 con tavoli colorati per stato prenotazione (grigio libero, indigo prenotato, amber arrivato, emerald seduto, blu conto, rosso no-show, viola REQUESTED), auto-refresh 30s, toggle pranzo/cena. Click su tavolo occupato → pannello dettaglio (contatti, allergie, note, cambio stato, libera tavolo). Flusso assegnazione: "Assegna" su una prenotazione senza tavolo → click sul tavolo libero. Riepilogo occupati/liberi/senza tavolo/totali. Le combinazioni scritte come stringa (`"4+5"` o `"4,5"`) vengono spacchettate: ogni tavolo componente risulta occupato.
- **Editor piantina** (`TavoliEditor`): drag & drop con snap a griglia 10px (mouse e touch), zoom 50-200%, crea tavolo (nome, zona sala/bottiglieria/esterno/privata, posti min-max, forma rect/circle), pannello proprietà con salvataggio immediato per campo, disattiva tavolo, "Salva posizioni" batch, layout salvabili/attivabili/eliminabili (l'attivazione riattiva solo i tavoli del layout e ne applica le posizioni).

# 4. Backend — endpoint

Tutti con JWT (`Depends(get_current_user)`); nessun controllo di ruolo nel router (vedi §9). Trailing slash solo su `POST /prenotazioni/` (root del router).

## 4.1 Agenda

| Metodo | Endpoint | Cosa fa |
|---|---|---|
| GET | `/prenotazioni/planning/{data}` | Prenotazioni del giorno divise pranzo/cena, JOIN clienti (COALESCE snapshot 068), tag CRM, visite totali, contatori (count/pax attivi, senza tavolo, capienze). Esegue il backfill lazy di `turno`/`fonte` sulle righe che non li hanno (max 5000 per chiamata) |
| GET | `/prenotazioni/settimana/{data}` | Count+pax per turno sui 7 giorni dal lunedì della settimana; `chiuso` (giorno intero), `pranzo_chiuso`, `cena_chiuso`, `motivo_chiusura` dal calendario chiusure + `giorno_chiusura` (2.37) |
| GET | `/prenotazioni/calendario/{anno}/{mese}` | Per ogni giorno: count, pax, saturazione = pax / (capienza pranzo + cena) |
| POST | `/prenotazioni/` | Crea manuale: stato `RECORDED`, `fonte='manuale'`, `turno` calcolato dalla soglia, `token_cancellazione` generato, `creato_da`/`prenotato_da` = username. Crea il cliente CRM al volo se `nuovo_cognome` presente |
| PUT | `/prenotazioni/{pren_id}` | Aggiorna campi passati; ricalcola `turno` se cambia `ora_pasto`; setta `updated_at` |
| PATCH | `/prenotazioni/{pren_id}/stato` | Cambio stato con validazione transizioni (§5); 400 se non permessa |
| DELETE | `/prenotazioni/{pren_id}` | Soft delete: stato → `CANCELED` |
| GET | `/prenotazioni/config` | Tutta `prenotazioni_config` (chiave, valore, descrizione) |
| PUT | `/prenotazioni/config` | UPDATE per ogni coppia chiave/valore del body |
| GET | `/prenotazioni/clienti/search?q=` | Autocomplete: nome/cognome/telefono/email/nome+cognome, `attivo=1`, max 15, ordinati per visite |
| GET | `/prenotazioni/{pren_id}/wa-link?tipo=conferma\|reminder` | Mattone **M.C**: `fill_template` sul template `template_wa_{tipo}` di config (variabili `{nome} {cognome} {pax} {data} {ora}`) + `build_wa_link` sul telefono CRM. 400 se cliente senza telefono o numero non valido |

## 4.2 Tavoli, layout, combinazioni, mappa

| Metodo | Endpoint | Cosa fa |
|---|---|---|
| GET | `/prenotazioni/tavoli` | Tavoli `attivo=1` + tutte le combinazioni |
| GET | `/prenotazioni/tavoli/disponibili/{data}/{turno}` | Tavoli con flag `occupato` (spacchetta combinazioni `+`/`,` nel campo `tavolo` delle prenotazioni attive) |
| POST | `/prenotazioni/tavoli` | Crea tavolo (400 se nome duplicato) |
| PUT | `/prenotazioni/tavoli/{tavolo_id}` | Aggiorna campi passati |
| PUT | `/prenotazioni/tavoli/batch/posizioni` | Posizioni/dimensioni di più tavoli in un colpo |
| DELETE | `/prenotazioni/tavoli/{tavolo_id}` | Disattiva (`attivo=0`), non cancella |
| GET | `/prenotazioni/tavoli/layout` | Lista layout (attivo primo) |
| POST | `/prenotazioni/tavoli/layout` | Salva layout (nome UNIQUE, `tavoli_attivi` + `posizioni` JSON) |
| PUT | `/prenotazioni/tavoli/layout/{layout_id}` | Aggiorna layout |
| PUT | `/prenotazioni/tavoli/layout/{layout_id}/attiva` | Attiva: disattiva gli altri, riattiva solo i tavoli del layout, applica posizioni salvate |
| DELETE | `/prenotazioni/tavoli/layout/{layout_id}` | Elimina layout |
| GET | `/prenotazioni/tavoli/combinazioni` | Lista combinazioni |
| POST | `/prenotazioni/tavoli/combinazioni` | Crea combinazione (`tavoli_ids` JSON, posti) |
| DELETE | `/prenotazioni/tavoli/combinazioni/{combo_id}` | Elimina combinazione |
| GET | `/prenotazioni/tavoli/mappa/{data}/{turno}` | Tavoli con prenotazione assegnata (`stato_tavolo`), prenotazioni senza tavolo, combinazioni, layout attivo |
| PUT | `/prenotazioni/tavoli/assegna/{pren_id}` | Scrive `tavolo` sulla prenotazione (stringa vuota = rimuovi) |

# 5. Stati e transizioni

Dal 2026-11-13 (prenotazioni 2.34, mig 232) stati e passaggi stanno in tabella (`prenotazioni_stati`, `prenotazioni_stati_transizioni` in clienti.sqlite3) e il codice li legge da `app/services/prenotazioni_stati.py` (default uguali al seed se la tabella manca). Prima erano copiati a mano in una decina di file.

12 stati: i 10 dell'export TheFork + 2 solo TRGB (`solo_trgb`: TheFork non li conosce). Si mettono anche sulle prenotazioni TheFork: la sincronizzazione non li riscrive quando TheFork dice solo «prenotata» (C-P-047).

| Codice | Etichetta | Gruppi | Note |
|---|---|---|---|
| WAITLIST | Lista d'attesa | — (non occupa) | solo TRGB (TheFork non lo sa); avviso quando nel turno si libera un posto |
| REQUESTED | Da confermare | occupa | tocca a noi (richiesta dal sito oltre N persone, TheFork) |
| OPTION | In opzione | occupa, incerta | solo TRGB (TheFork non lo sa); tocca al cliente; `tenuto_fino_al`; coperti a parte |
| RECORDED | Confermata | occupa | |
| ARRIVED / PARTIALLY_ARRIVED / SEATED / BILL / LEFT | Arrivato / Parziale / Seduto / Al conto / Completata | occupa, venuto | |
| CANCELED / NO_SHOW / REFUSED | Cancellata / No-show / Rifiutata | fuori | |

Gruppi: **occupa** = tiene il tavolo (le query usano `stato NOT IN non_occupano()`, così uno stato sconosciuto conta come prima); **venuto**; **fuori** (sezione «Cancellate» del Planning); **incerta** = tiene il tavolo ma i coperti si contano a parte.

Passaggi permessi (seed):

| Da | A |
|---|---|
| REQUESTED | RECORDED, OPTION, WAITLIST, REFUSED, CANCELED |
| OPTION | RECORDED, CANCELED (la proroga cambia la data, non lo stato) |
| WAITLIST | OPTION, RECORDED, CANCELED |
| RECORDED | ARRIVED, SEATED, OPTION, CANCELED, NO_SHOW, REFUSED |
| ARRIVED | SEATED, CANCELED, NO_SHOW |
| SEATED | LEFT, RECORDED (passo indietro) — «Al conto» tolto il 2026-11-26 (mig 251): non si usa; se arriva da TheFork si scrive LEFT |
| BILL | LEFT, SEATED (solo uscita: non ci si arriva più) |
| PARTIALLY_ARRIVED | SEATED, LEFT |
| CANCELED / NO_SHOW / REFUSED | RECORDED (ripristino) |
| LEFT | — (terminale) |

I passaggi automatici dal preventivo (C-P-045) e la sincronizzazione TheFork non passano da questa tabella. Il `PUT /{id}` (form, connettore `prenotazione_aggiorna`, che ha anche `tenuto_fino_al`) accetta qualsiasi stato valido senza controllare i passaggi (come prima); passando a «In opzione» senza data mette la proposta di config.

Decisioni di Marco (2026-11-13): alla scadenza dell'opzione il tavolo NON si libera da solo (avviso, decide lui — come le pratiche); i coperti in opzione si mostrano separati («48 coperti + 12 in opzione»); al cliente non parte niente da questi stati.

# 6. Configurazione (`prenotazioni_config`)

Chiavi seed (da `init_clienti_db()` + migr. 050): `capienza_pranzo` (35), `capienza_cena` (50), `slot_pranzo` / `slot_cena` (JSON array orari), `soglia_pranzo_cena` (15:00 — prima = pranzo, dopo = cena), `giorni_anticipo_max` (60), `giorni_anticipo_min_ore` (2), `giorno_chiusura` (3), `durata_media_tavolo_min` (90, legacy), `durata_pranzo` (90) e `durata_cena` (120) (migr. 050), `widget_attivo` (0), `widget_messaggio_pieno`, `template_wa_conferma`, `template_wa_reminder`. Dalla mig 192: `cliente_frequente_visite` (5) — soglia del bollino «Frequente» (Impostazioni → Capienza & Turni → Bollino cliente). Dalla mig 232: `opzione_giorni_default` (7) — giorni proposti per «tenuto fino al»; `avvisi_prenotazioni_ruoli` (admin,capo_sala) — chi riceve gli avvisi di opzione scaduta e posto liberato (Impostazioni → Capienza & Turni → In opzione e Lista d'attesa).

UI: `/prenotazioni/impostazioni`, sidebar a 4 sezioni — **Capienza & Turni** (capienze, soglia, giorno chiusura, durate medie), **Slot Orari** (chips add/remove con anteprima), **Template Messaggi** (WA conferma/reminder con variabili e anteprima), **Widget Pubblico** (placeholder "In arrivo — Fase 3", checkbox disabilitata).

# 7. Schema DB (clienti.sqlite3)

Tabelle create idempotentemente da `init_clienti_db()` in `app/models/clienti_db.py` (non da migrazioni numerate, salvo 050 e 068):

- **`clienti_prenotazioni`** — base storica TheFork (data/ora pasto, stato, pax, tavolo, canale, occasione, note, yums/imprint, thefork_booking_id UNIQUE, thefork_customer_id, allergie_segnalate, tavolo_esterno, seggioloni, waiting_list…) + colonne del modulo: `turno` (pranzo/cena), `fonte` (manuale/thefork/widget), `creato_da`, `conferma_inviata`, `reminder_inviato`, `token_cancellazione`, `updated_at`, `nome_ospite`/`cognome_ospite` (snapshot migr. 068 per prenotazioni senza `cliente_id`), `tenuto_fino_al` e `opzione_avvisata` (mig 232: data dell'opzione e ultima scadenza già avvisata). Indici su cliente, data, stato, thefork_*, turno, fonte, token.
- **`tavoli`** — nome UNIQUE, zona, posti_min/max, combinabile, posizione_x/y, larghezza/altezza, forma, attivo, note, ordine.
- **`tavoli_combinazioni`** — nome, `tavoli_ids` JSON, posti, uso_frequente, note.
- **`tavoli_layout`** — nome UNIQUE, `tavoli_attivi` JSON, `posizioni` JSON, attivo.
- **`prenotazioni_config`** — chiave/valore/descrizione (§6).
- **`prenotazioni_stati`**, **`prenotazioni_stati_transizioni`** (mig 232) — stati, gruppi e passaggi permessi (§5).
- **`prenotazioni_email_log`** — predisposta per la Fase 4, **mai scritta da nessun codice** (0 righe).
- **`prenotazioni_thefork_eventi`** (mig 189) — registro degli avvisi TheFork: tipo, uuid, payload grezzo, `stato` (ricevuto/fatto/ignorato/in_attesa/errore), tentativi, esito, ultimo errore (§12).

Migrazioni dedicate: `050_prenotazioni_durata_turni.py` (chiavi durata_pranzo/durata_cena), `068_prenotazioni_nome_ospite.py` (snapshot nome ospite, ~22% delle righe import senza Customer ID).

# 8. Integrazioni e mattoni

- **M.C WhatsApp composer** — usato: `from app.utils.whatsapp import build_wa_link, fill_template` nell'endpoint wa-link (C-P-010). I template sono in config, editabili da Impostazioni.
- **M.A Notifiche** — NON usato dal modulo (nessuna `crea_notifica`).
- **M.B PDF / M.D Email / M.F Alert** — non usati (niente PDF, niente email, nessun checker prenotazioni in `alert_engine`).
- **Widget Home / DashboardSala** — `GET /dashboard/home` include `prenotazioni` (count+pax pranzo/cena, lista con ora/nome/pax/nota/stato/turno, stati attivi RECORDED/SEATED/LEFT/ARRIVED/BILL) e la card modulo (line1 "N pax oggi", badge = n. prenotazioni). `DashboardSala.jsx` mostra la stessa lista filtrata per turno. Nota: il turno nel widget usa soglia fissa "15:00", non legge la config.
- **Import TheFork** — vive nel modulo Clienti (import XLSX `tfm-search-results`); il planning si limita a leggerne i dati e a backfillare `turno`/`fonte`.
- **Webhook TheFork (B2B API)** — §12. Scrive con le stesse funzioni dell'import XLSX (`app/services/clienti_thefork_service.py`), stessi id (uuid): niente doppioni con lo storico.

## 8.1 Piantina (prenotazioni 2.7, mig 193)

La **sala** è `tavoli.zona` (testo libero; le sale si ordinano col minimo `ordine` dei loro tavoli). `tavoli.forma`: `rect` | `circle` | `diamond`. Gli elementi che non si prenotano stanno in **`tavoli_elementi`** (zona, forma rect/circle, posizione, misure, colore, etichetta) e non compaiono mai nei menu di assegnazione. Componenti condivisi in `frontend/src/pages/prenotazioni/components/Piantina.jsx` (`FormaTavolo`, `FormaElemento`, `SchedeSale`, tela 1000×600). La piantina dell'osteria (31 tavoli, 23 elementi, copiata dagli screenshot di TheFork Manager il 16/10/2026) è in `locali/tregobbi/seeds/piantina_tavoli.json` e si carica da Editor Tavoli → «Importa piantina». Fix collegato: `GET /prenotazioni/tavoli` non restituiva posizione/misure/forma, quindi l'Editor non poteva disegnare i tavoli esistenti.

## 8.2 Tavoli bloccati (prenotazioni 2.10, mig 194)

`tavoli_blocchi` (data_pasto, turno, tavolo_id, motivo, creato_da; UNIQUE per giorno+turno+tavolo). Il tavolo resta sulla mappa, grigio tratteggiato con «🚫 bloccato», e non si assegna né compare come scelta nel form. Vale solo in TRGB: l'API TheFork non blocca i singoli tavoli, quindi la disponibilità online si governa con la chiusura delle fasce (vedi §12).

## 8.2b Tavoli dividibili (prenotazioni 2.12, mig 196)

`tavoli.dividibile` (0/1, dall'Editor) e `tavoli_divisioni` (data_pasto, turno, tavolo_id). Per quel turno mappa e disponibilità sostituiscono il tavolo con due metà virtuali: id `"<id>A"`/`"<id>B"`, nome `<nome>A`/`<nome>B`, posti_max divisi (A arrotonda per eccesso), sagoma tagliata sul lato lungo, `diviso_da`, `divisione_id`. Le prenotazioni si assegnano col nome della metà. Non si divide un tavolo assegnato o bloccato, né se esiste già un tavolo vero chiamato come una metà; non si riunisce se una metà ha una prenotazione. Le metà non si bloccano.

## 8.2c Sale aperte, capienza dai tavoli, combinazioni (prenotazioni 2.24, mig 214)

Verso la disponibilità per tavoli. `sale_config` (zona, aperta_default) e `sale_aperture` (data, turno, zona, aperta) → `prenotazioni_sale_service.py` (`elenco`, `aperte`, `capienza` = Σ posti_max dei tavoli attivi delle sale aperte meno i bloccati; None senza tavoli → `capienza_{turno}`). Endpoint `GET /prenotazioni/sale`, `PUT /sale/{zona}/default` (admin), `PUT /sale/{zona}/giorno` (admin, sala). Planning: `sale` per turno e capienza calcolata; mappa: `sale_stato`. Combinazioni: `tavoli_combinazioni` + `posti_min`, `zona`; `GET /tavoli/combinazioni/proposte` (coppie combinabili a ≤25 px), `PUT /tavoli/combinazioni/{id}` (posti/posti_min decisi a mano, es. capotavola: non è la somma). Durata: `durata_tavolo(config, turno, data)` — `durata_pranzo_lungo` nei `giorni_pranzo_lungo` (default sab, dom), e da `gruppo_turno_intero` coperti (10) occupato tutto il turno. Prolunghe (2.25, mig 215): `tavoli_combinazioni.prolunghe` (0 = nessuna); una combinazione è valida con ≥2 tavoli, oppure 1 tavolo con almeno una prolunga (400 altrimenti, anche in `PUT` che toglie la prolunga a un tavolo solo); il nome lo compone il frontend («0+1 + prolunga»). `prenotazioni_config.prolunghe_disponibili` (vuoto = non contare) sarà il limite del motore per turno. Config per il passo dopo: `soglia_online_tavolo` (6). Prossimi passi: motore di assegnazione per tavoli (sito, form, tavolo suggerito), chiusura automatica su TheFork.

## 8.2d Motore per tavoli (prenotazioni 2.26)

`app/services/prenotazioni_tavoli_service.py`, sola lettura, niente scritto in DB. Unità = tavoli delle sale aperte (sala chiusa ma con un tavolo già scritto quel turno → conta aperta; divisi → metà A/B; bloccati esclusi) + combinazioni salvate coi tavoli tutti disponibili (posti e `posti_min` decisi da Marco, prolunghe). Intervallo = arrivo → arrivo + `durata()` (cena, pranzo, pranzo lungo nei `giorni_pranzo_lungo`), tutto il turno da `gruppo_turno_intero`. Tavolo già scritto (nomi separati da + o ,) = fisso. `risolvi()`: ricerca con ritorno indietro (più difficili prima: tutto il turno, più persone, meno alternative), massimizza chi entra e poi minimizza lo spreco; un'unità sotto il suo minimo costa `PENALITA_FORZATA` (6) e il risultato la segna «forzata»; limite `LIMITE_NODI` (40.000, ~50 ms al turno); prolunghe nello stesso momento ≤ `prolunghe_disponibili` (vuoto = non contare). `piano(conn, data, turno)` → per prenotazione `assegnato | suggerito | forzato | senza_posto`; `verifica(conn, data, turno, pax, ora, escludi_id)` → `entra` solo se la nuova trova posto senza far uscire nessuno di quelli che stavano dentro. Endpoint `GET /prenotazioni/motore/piano`, `GET /prenotazioni/motore/verifica` (admin, sala, sommelier). Prossimo: tavolo suggerito nel Planning e nella mappa, «entra/non entra» nel form e nel sito, poi chiusura automatica TheFork per fascia (`soglia_online_tavolo`).

## 8.2e Motore per tavoli in uso, online automatico (prenotazioni 2.27, mig 216)

- **Planning** (`PrenotazioniPlanning.jsx` v1.12, `CellaTavolo`): `GET /planning/{data}` → `motore.{pranzo,cena}` = `tavoli_srv.piano_sicuro()` (stati `assegnato|conflitto|suggerito|forzato|senza_posto`, `conta`). Assegna = `PUT /tavoli/assegna/{id}` col testo `suggerito.tavoli.join("+")`.
- **Form** (v1.5): `GET /motore/verifica` (300 ms dopo l'ultimo cambio, `escludi_id` in modifica). `entra` solo se la nuova trova posto senza aumentare chi resta senza posto (le «forzate» contano come dentro).
- **Sito** (`prenotazioni_sito_service.orari`): `tavoli_srv.Verificatore` una volta per turno; con tavoli in mappa decide il motore, senza tavoli la capienza in coperti.
- **Online automatico** (`app/services/prenotazioni_online_auto_service.py`): `calcola()` per fascia (passate di oggi saltate, fasce chiuse saltate): chiusa se `piena`, `online_piena` o se `verifica(soglia_online_tavolo, ora)` non entra. `applica()` salva in `prenotazioni_fasce_auto` (vuole_aperto, motivo) e, se `online_automatico = attivo`, chiama `fasce_srv.imposta_fasce(..., modo="auto", motivo=…)` sulle fasce con `online_modo` ≠ 'manuale' (al massimo due chiamate: chiudi/apri, orari consecutivi raggruppati per TheFork). `prenotazioni_fasce.online_modo`: NULL = motore, 'manuale' = scelto dalla sala (scritto da `imposta_fasce` quando cambia `online_aperta` da utente; `{"online_auto": true}` lo azzera), 'auto' = scritto dal motore. Le righe 'manuale' con online aperto non si cancellano. Trigger: dependency `_dopo_modifica` sul router (ogni non-GET), `thefork_service.elabora_evento` (reservation), `prenotazioni_sito_service.crea`; `ricalcola_presto()` = un `giro()` fra 3 s, una sola volta; thread `avvia_periodico()` ogni 10 minuti (`main.py`). `GET /fasce/{data}/{turno}` in prova ricalcola e restituisce `online_automatico`.
- **Metà dei tavoli** (`tavoli.nomi_meta`, `tavoli_srv.nomi_meta()`): unità = pezzi occupati + parti scritte; un dividibile è due pezzi (le metà); intero = entrambi; metà = uno (`mezzo`, `PENALITA_META` 1 se il tavolo quel turno non è diviso); diviso dalla mappa = solo metà. Combinazioni con id «11A»/«11B» (`_id_combinazione`). Nome scritto → pezzi con la mappa di `_contesto` («4» = metà se l'altra metà è scritta quel turno). `dividi_se_meta()` dopo assegna/crea/modifica: una prenotazione su «4C» crea la divisione del turno. `_meta_tavolo` e divisioni usano i nomi delle metà.

**Prolunga facoltativa (2.28, mig 217):** in `_unita()` una combinazione con `prolunghe = k` genera le varianti j = k…0 (chiave `c<id>p<j>`), con `posti_max`/`posti_min` meno `(k−j) × posti_prolunga` (config, default 2); la variante a 0 solo con almeno due tavoli. Nelle prenotazioni già scritte su quelle parti si conta la variante più piccola che contiene i coperti.

**Unioni del turno (2.29, mig 218):** `tavoli_unioni` (data, turno, tavoli_ids con id o metà «11A», nome, posti_min/max, prolunghe, combinazione_id). `tavoli_srv.crea_unione()` controlla tavoli esistenti, non bloccati, non già in un'altra unione del turno, intero non diviso (una metà divide il tavolo); posti da `posti_unione()`. Nel motore (`_unita`) un'unione toglie le unità che usano solo una parte dei suoi pezzi e, se nessuna combinazione ha gli stessi pezzi e posti, aggiunge la sua; `mappa[nome unione]` = i suoi pezzi. Mappa: `_unisci_in_mappa()` (router) con i gruppi dalle unioni e dalle prenotazioni su più tavoli → tavolo `L…` con `legato` ('unione' | 'prenotazione'), `unione_id`, `membri`, `non_ci_sta`, `sopra`. Endpoint `POST/PUT/DELETE /prenotazioni/tavoli/unioni` (admin, sala, sommelier). Prossimo: misure vere della sala e dei tavoli (cm) per «non ci sta» e passaggio minimo.

**Sala del turno (2.30–2.31, mig 219):** `_unisci_in_mappa` mette le tavolate nel verso della sala (`verso_tavolate`, default orizzontale), ogni tavolo col lato lungo nella fila, nel punto libero più vicino ai suoi tavoli (tavoli ed elementi come ostacoli); `posizioni` del turno vincono. `tavoli_posizioni_turno` + `_posizioni_turno()`: applicate in `GET /tavoli/mappa` prima delle unioni (`spostato`). Frontend `TavoliMappa.jsx` v2.5: `modificaSala` = assegnazione o «✋ Sposta»; trascinamento con `puntoSvg` (getScreenCTM), clic soppresso dopo un trascinamento.

## 8.2f Avviso «senza posto» e cancellazione verso TheFork (prenotazioni 2.80)

- **Perché**: 5/12/2026, sei prenotazioni vendute online a sala piena per domenica 6/12 e viste solo la sera. Il primo paracadute è l'online automatico in «attivo» (§8.2e); questo è il secondo.
- **Avviso** (`app/services/prenotazioni_senza_posto_service.py`): `controlla(pren_id)` → `tavoli_srv.piano_sicuro()` del turno; se la prenotazione è `senza_posto`, notifica urgente `prenotazione_senza_posto` (push accesa di partenza) ai ruoli di `avvisi_prenotazioni_ruoli`, con le altre senza posto e gli orari ancora in vendita online. Chiamato da `thefork_service._sincronizza_prenotazione` quando l'esito è «inserita» o cambiano giorno, ora o persone. Una volta per prenotazione + giorno/ora/persone (stesso titolo). Non scrive niente sulle prenotazioni, non manda niente al cliente. Le prenotazioni prese a mano non passano di qui: il form avvisa già chi inserisce.
- **Cancellazione** (`thefork_invio_service.dopo_modifica`): nata su TheFork + «Cancellata» in TRGB → `prenota.cancella_prenotazione()`; nota «Cancellata anche su TheFork» o «ATTENZIONE: cancellazione NON arrivata…». Interruttore `thefork_cancella_native` (acceso se manca). Rifiuto e no-show non partono.

## 8.3 Fasce orarie del servizio (prenotazioni 2.11, mig 195)

TRGB decide il servizio, TheFork è un canale. Le fasce sono gli slot di `slot_pranzo`/`slot_cena` più quelli in più del giorno della settimana (`slot_pranzo_giorni`/`slot_cena_giorni`, JSON {"6": ["19:15"]}, 0=dom … 6=sab, `fasce_srv.slot_del_giorno`, dal 29/11/2026); una prenotazione conta nella fascia dell'ultimo slot non successivo al suo orario (coperti = persone che arrivano). `prenotazioni_fasce` tiene solo le eccezioni del giorno (aperta, online_aperta, max_coperti, max_online, thefork_esito) — `max_coperti` conta tutte le prenotazioni della fascia, `max_online` solo quelle fatte da soli online (`e_online`, 2.65: portale TheFork, TripAdvisor, Booking Module, sito); con i due numeri diversi si tiene un margine per il telefono; default dei limiti in `prenotazioni_config.fascia_max_{coperti|online}_{pranzo|cena}` (vuoto = nessun limite). Ogni modifica va in `prenotazioni_fasce_log`. Service: `app/services/prenotazioni_fasce_service.py`.

Cosa arriva a TheFork: solo apri/chiudi online (`PUT /v1/restaurants/{id}/availabilities/override`, orari consecutivi a 15' in una chiamata). Chiudere la fascia in TRGB chiude anche l'online. I limiti per fascia valgono solo in TRGB (l'API non espone il pacing) e oggi **avvisano** nel form, non bloccano. Verifica: `GET /v1/restaurants/{id}/timeslots?date&partySize=2` (orari prenotabili online). Un errore TheFork resta scritto sulla fascia (⚠️) e nel registro.

**Turni chiusi (2.37):** un turno chiuso nel calendario chiusure chiude le sue fasce (`online_modo = 'chiusura'`) e l'online su TheFork per tutto il turno; riaperto, torna com'era. Dettagli in C-P-049. Le prenotazioni a mano sul turno chiuso sono bloccate (C-P-048).

## 8.4 Recensioni TheFork (prenotazioni 2.14, mig 197)

`thefork_recensioni` (una riga per `review_uuid`: voti globale/cibo/servizio/ambiente, prezzo/attesa/rumore, occasione, commento e stato di moderazione, risposta e suo stato, `letta`, json originale). Service `app/services/thefork_recensioni_service.py`; endpoint in `prenotazioni_thefork_router.recensioni_router` (`/prenotazioni/recensioni`). Arrivano: dal webhook se TheFork manda `entityType=review`; dal thread TheFork al massimo una volta l'ora (pasti degli ultimi 14 giorni: nuove + recenti + risposte ancora in moderazione); a mano dalla pagina (storico). `GET /v1/reviews` restituisce solo uuid → un `GET /v1/reviews/{id}` per recensione. Le date del filtro sono in UTC; `data_pasto` è convertita in ora locale. Collegamenti: `customerUuid` → cliente (alias compresi, il merge clienti sposta anche le recensioni), `reservationUuid` → prenotazione. Risposta: `PUT /v1/reviews/{id}/reply` nella lingua del cliente; torna in moderazione TheFork. Avviso M.A agli admin per una recensione nuova sotto `recensioni_soglia_avviso` (default 8/10).

## 8.5 Prenotazioni dal sito (prenotazioni 2.20, mig 205; percorso unico 2.60)

Service `app/services/prenotazioni_sito_service.py`, router pubblico `app/routers/prenotazioni_pubblico_router.py` (`/public/prenota`, nessun login), pagina `frontend/src/pages/public/Prenota.jsx` (rotte pubbliche `/prenota` e `/prenota/annulla/:token` in `App.jsx`, fuori dal login come `/carta`).

- **Percorso unico (2.60, 27/11/2026).** Marco: «form e sito devono ragionare nello stesso modo». Ogni prenotazione presa da TRGB (form, walk-in, connettore Q, sito) passa da `app/services/prenotazioni_inserimento_service.py`: (1) giorno e turno (calendario chiusure + `giorno_chiusura`: blocca tutti), (2) posto (`_Turno.motivi`: passata, chiusa, online_chiusa, tetto_coperti, tetto_online, sale_chiuse, capienza o motore `tavolo`, thefork_chiusa via `fasce_srv.confronto_thefork`), (3) stato, (4) cliente, (5) riga, (6) dopo (tavolo diviso, `thefork_invio_service.dopo_creazione`, ricalcolo online, doppioni; dal sito avviso staff ed email). La tabella `REGOLE` dice per ogni motivo e per chi (`operatore` / `cliente`) se blocca, avvisa o non conta. Il form salva con gli avvisi (in risposta `avvisi`, oggi non mostrati); il confronto con TheFork al salvataggio si fa solo per il cliente. Il router `crea_prenotazione` e `prenotazioni_sito_service.crea/orari/calendario` sono porte sottili.
- **Disponibilità (2.60)**: nessun anticipo minimo né massimo (Marco 27/11: «online se c'è disponibilità posso farlo, tanto il controllo è immediato»): conta che il servizio sia aperto; le fasce già passate non si vendono online. `giorni_anticipo_max` e `giorni_anticipo_min_ore` restano in config ma non sono più letti né mostrati; `/info` dà `giorni_max: null`. Il calendario del mese non chiede a TheFork (lo si guarda all'apertura del giorno).
- **Orari e lista d'attesa (2.60)**: il cliente vede solo gli orari liberi; per gli altri del turno (pieni, chiusi per l'online, chiusi su TheFork; mai una fascia chiusa dallo staff né una passata) `orari[].attesa = true` e può chiedere `lista_attesa: true` → WAITLIST, email «attesa», avviso staff; quando lo staff la conferma parte l'email «accettata».
- **Stati**: fino a `widget_max_automatica` → RECORDED; fino a `widget_max_richiesta` → REQUESTED (badge NUOVA nel Planning; accettare/rifiutare manda l'email al cliente via `dopo_cambio_stato` in `PATCH /{id}/stato`); oltre → «chiamaci». `fonte='sito'`, `canale='Sito'`, icona 🏠.
- **TheFork (2.60)**: le prenotazioni dal sito partono per TheFork come quelle del form (`FONTI_TRGB` = manuale, sito). REQUESTED e WAITLIST (come OPTION) restano `sospesa` e partono alla conferma; rifiutate o cancellate prima di partire → `no`. L'annullamento dal link nell'email chiama `dopo_modifica` e la cancella anche su TheFork.
- **Cliente (2.60)**: stesso riconoscimento del form (`clienti_riconosci_service.riconosci`, numero normalizzato col prefisso). Vince il numero; si completano solo i campi vuoti (telefono, email, lingua, titolo). Nome diverso da quello della scheda → `persona_nome` e persona aggiunta alla scheda. Numero di una scheda ed email di un'altra → la scheda del numero, l'email non si scrive, nota «⚠️ Dal sito: l'email … è della scheda …» sulla prenotazione e nell'avviso. Scheda nuova: `origine='sito'`, lingua dal sito (it_IT, en_GB, fr_FR…), titolo se dato.
- **Email** (M.D `email_service`, testo semplice IT/EN): conferma, richiesta, accettata, rifiutata, promemoria (thread, ogni giorno dopo `widget_ora_promemoria`, per domani), annullata; in `prenotazioni_email_log`, una per tipo. Link di annullamento `{widget_url_pubblico}/prenota/annulla/{token_cancellazione}`.
- **Difese**: campo esca, tempo minimo 3 s, max 5 invii/10' per IP e 3/giorno per telefono, 240 letture/10' per IP; lock sul salvataggio (niente doppio ultimo posto). Con `widget_attivo=0` risponde solo a un admin loggato (anteprima).
- **Pagina (2.67, fase 3, proposta A)**: una colonna, un passo dopo l'altro. Solo gli orari liberi; «Vuoi un altro orario? Mettiti in lista d'attesa» mostra gli orari con `attesa=true` (bordo tratteggiato) e manda `lista_attesa: true`; un giorno «pieno» del calendario si apre e propone subito la lista. Titolo facoltativo (`mr`/`mrs`). Font EB Garamond + Courier Prime in `frontend/public/fonts/prenota/` (`prenota-font.css`, OFL, da @fontsource 5.3.0), colori del sito (#FBF8F3, #1A1714, #9A6B3C). Email in 6 lingue: `lingua_email()` dalla lingua della scheda (sconosciuta → inglese, vuota → italiano).
- **Iframe**: la pagina manda `postMessage({type:'trgb-prenota-altezza'})`; codice da incollare in Impostazioni › Dal sito. Indirizzo pubblico dedicato **prenota.tregobbi.it** (2.21): su quell'host `App.jsx` apre solo la prenotazione e la pagina chiama `/api/public/prenota` sullo stesso indirizzo; nginx (`deploy/sites/prenota.tregobbi.it/nginx.conf`) inoltra solo quello, ogni altro `/api/` è 404, e permette l'iframe solo da tregobbi.it. Vedi deploy.md §«Prenotazioni dal sito». Le prenotazioni dal sito esistono solo in TRGB: TheFork non le vede.

# 9. Limiti noti e incoerenze

1. ~~**`giorno_chiusura`: mapping UI ≠ backend.**~~ Risolto in 2.13: la select usa la codifica del backend (0=domenica … 6=sabato, -1=nessuno); il valore in produzione era già corretto (3 = mercoledì).
2. ~~**Restrizione admin solo frontend.**~~ Risolto in 2.13: `PUT /config`, CRUD tavoli (`POST/PUT/DELETE /tavoli`, `PUT /tavoli/batch/posizioni`), layout e combinazioni richiedono admin lato server (M.G `solo_admin`). Le letture e l'assegnazione dei tavoli restano aperte a chi è loggato.
3. **Combinazioni tavoli senza UI.** Endpoint CRUD presenti (C-P-016) ma nessuna pagina li usa: `TavoliEditor` carica le combinazioni e non le mostra; si gestiscono solo via API. In compenso mappa e disponibilità spacchettano le combinazioni scritte a mano nel campo `tavolo` ("4+5").
4. **Campi Fase 4 inerti.** `token_cancellazione` viene generato a ogni POST ma mai consumato; `reminder_inviato` è usato dalla riconferma WhatsApp (2.8), `conferma_inviata` ancora no; `prenotazioni_email_log` mai scritta. Serviranno con widget + M.D Email.
5. ~~**REQUESTED senza produttore.**~~ Superato: lo creano le prenotazioni dal sito oltre N persone (2.20) e TheFork.
7. **Liste «venuti» ancora scritte a mano.** Le query di visite/statistiche (`stato IN ('SEATED','LEFT','ARRIVED','BILL')` in prenotazioni, clienti, statistiche) non leggono ancora il gruppo `venuto` della tabella (che include anche PARTIALLY_ARRIVED): da allineare quando si toccano.
8. **Lista d'attesa e TheFork.** L'avviso «posto liberato» parte dalle azioni in TRGB e dalla cancellazione dal sito, non dalle cancellazioni che arrivano dalla sincronizzazione TheFork.
10. ~~**Tetto online e invio a TheFork.**~~ Risolto il 28/11/2026 (2.65): «online» conta solo chi ha prenotato da solo online (`fasce_srv.e_online`: canale TheFork, TripAdvisor, Booking Module, Sito, o fonte sito/widget). Prima contava ogni prenotazione con codice TheFork, quindi anche le «Offline» scritte su TheFork Manager, i walk-in e, dal 26/11, le telefonate mandate da TRGB. Marco: due tetti diversi, per tenere un margine di tavoli per le prenotazioni prese da noi.
6. Il widget Home calcola il turno con soglia hardcoded "15:00" invece della config (vedi §8).

# 10. Non implementato (dalla spec 2026-04) → roadmap §PR

- **Widget pubblico `/prenota`** (Fase 3): nessun endpoint `/public/prenotazioni/*`, pagina pubblica, CAPTCHA o rate limiting. → PR.1
- **Email transazionali** (Fase 4): conferma/reminder/cancellazione richiedono il mattone M.D. → PR.2 (il lato WA manuale c'è già: C-P-010)
- **Distacco TheFork Manager** (Fase 5). → PR.5. Dal 2026-10-16 le prenotazioni di TFM arrivano in tempo reale (§12): l'import XLSX non serve più per tenerle aggiornate, TFM resta il canale d'inserimento.
- No-show tracking su scheda CRM (PR.3), dashboard "stasera" (PR.4), lista d'attesa (PR.6), reminder automatico 24h (PR.9).

# 11. Storico — spec originale (2026-04-06), sintesi

La progettazione completa (721 righe) è nella history git di questo file (pre 2026-08). Punti che restano utili:

- **Obiettivo strategico:** eliminare la dipendenza da TheFork Manager (abbonamento + commissioni), tenendo TheFork solo come vetrina. TRGB come sistema unico per prenotazioni dirette, widget proprio sul sito, planning e conferme.
- **Dati del locale (analisi DB, aprile 2026):** ~450-540 prenotazioni/mese in alta stagione, 64% cena, 56% da 2 pax; canali storici: 60% offline, 24% portale TheFork, 7,5% walk-in, 7% widget TF; no-show 0,7%, cancellazioni 12,5% (niente anti-no-show aggressivo); 14 tavoli interni + 20 esterni stagionali + ~20 combinazioni; orari di punta 20:00-20:30 e 13:00.
- **Fasi:** 1 Agenda ✅ · 2 Mappa tavoli ✅ · 3 Widget pubblico ⏳ (slot precisi a cena, fascia libera a pranzo; disponibilità = capienza turno − coperti prenotati; stato `REQUESTED` da confermare; Cloudflare Turnstile + rate limiting; finestra min 2h / max 60gg) · 4 Conferme ⏳ (email via M.D con log in `prenotazioni_email_log`; WA prima manuale poi eventuale Business API) · 5 Distacco TFM ⏳ (import XLSX giornaliero, 2 settimane di parallelo, disdetta).
- **Decisioni prese (2026-04-06):** tutto in `clienti.sqlite3`, stessa tabella del CRM; tema indigo; conferme email + link WA manuale; layout salvabili obbligatori perché la sala cambia spesso.

# 12. Integrazione TheFork — webhook B2B API (2026-10-16)

TheFork ha dato all'osteria l'accesso alla B2B API (incluso nel piano Enterprise di TheFork Manager). TheFork avvisa TRGB a ogni prenotazione o cliente creato/modificato; TRGB rilegge i dettagli dall'API e aggiorna agenda e CRM.

**Flusso.** `POST https://trgb.tregobbi.it/prenotazioni/thefork/webhook?token=<THEFORK_WEBHOOK_TOKEN>` → controllo token (confronto a tempo costante) → riga in `prenotazioni_thefork_eventi` → risposta `{}` 200 subito → in background: token OAuth2 (client credentials, `https://auth.thefork.io/oauth/token`, audience `https://api.thefork.io`, valido 8600 s, in cache in memoria) → `GET /v1/reservations/{uuid}?include=tables,creditCardGuaranteeDetails` + `GET /v1/customers/{uuid}` su `https://api.thefork.io/manager` → `upsert_cliente` + `upsert_prenotazione`. Un'elaborazione alla volta (lock), per non avere doppi INSERT quando «creata» e «aggiornata» arrivano insieme.

**Sicurezza.** TheFork **non firma** i messaggi (niente HMAC nella documentazione): l'unica prova è il token nell'URL, scelto da noi e comunicato a TheFork una volta. Token sbagliato o assente → 401; token non configurato → 503 (webhook spento). Il payload contiene solo tipo e uuid: i dati veri arrivano sempre dall'API con le nostre credenziali, quindi un avviso falso non può scrivere dati inventati. Il token compare nei log di accesso di nginx (è nella query).

**Configurazione** (`.env` sul VPS, mai nel codice né nel DB): `THEFORK_WEBHOOK_TOKEN`, `THEFORK_CLIENT_ID`, `THEFORK_CLIENT_SECRET`; facoltativi `THEFORK_RESTAURANT_UUID` (scarta eventi di altri ristoranti del gruppo, serve al recupero periodo; se manca si usa l'ultimo visto), `THEFORK_API_URL`, `THEFORK_AUTH_URL`. Senza credenziali gli avvisi restano `in_attesa` e si rielaborano dopo con «Rielabora in sospeso».

**Mappatura** (stessi formati dell'import XLSX):

| TheFork API | TRGB |
|---|---|
| `reservationUuid` / `customerUuid` | `thefork_booking_id` / `thefork_customer_id` (gli stessi uuid dell'export XLSX) |
| `mealDate` | convertito nell'ora del locale (`locale.json` → `timezone`) → `data_pasto` `YYYY-MM-DD`, `ora_pasto` `HH:MM:SS`, `turno` dalla soglia in config. **Attenzione:** la documentazione dice «con l'offset del ristorante», ma in produzione arriva in UTC (16/10/2026: prima versione salvava le cene 2 ore prima; corretto in prenotazioni 2.4) |
| `status` + `mealStatus` | `stato`: CANCELED/NO_SHOW/REFUSED/REQUESTED da `status`, altrimenti l'avanzamento in sala (`mealStatus`) se c'è, altrimenti `status` — come la colonna unica «Status» dell'XLSX |
| `partySize`, `reservationChannel`, `restaurantNote`, `customerNote` | `pax`, `canale`, `nota_ristorante`, `nota_cliente` |
| `createdAt` | `data_prenotazione` nell'ora del locale (`locale.json` → `timezone`) |
| `tables[].name` | `tavolo` «4+5» — **solo se TheFork ne ha assegnati**: non cancella il tavolo dato in TRGB |
| `billAmount` | `importo_conto` «182.5 EUR» |
| `offerDetails` | `menu_preset` (menu preimpostato, nome it_IT) / `offerta_speciale` (promozione) |
| `creditCardGuaranteeDetails` | `imprint`, `importo_imprint` |
| `customFields` | `degustazione`, `allergie_segnalate`, `tavolo_esterno`, `seggioloni` (match sull'etichetta, come l'XLSX) |
| cliente | `clienti` con le regole dell'import: protetto → solo campi TheFork + vuoti + differenze in revisione; non protetto → sovrascrive. Tag VIP automatico. Data di nascita `dd/mm/yyyy`, paese per esteso, allergie/restrizioni unite con « \| » |

Solo all'inserimento: `fonte` (`widget` se canale «Booking Module», altrimenti `thefork`), `prenotato_da` (TheFork / Booking Module), `creato_da = 'thefork-api'`. Non toccati: `occasione`, `yums`, `waiting_list`, `sconto`, `spending_behaviour` (l'API non li dà o li dà in altra forma).

**Possibili doppioni** (prenotazioni 2.5, `app/services/prenotazioni_doppioni_service.py`). Una prenotazione TheFork e una senza id TheFork (inserita a mano), stesso giorno, entrambe attive, sono segnalate se coincide il **telefono** (anche il secondo numero), l'**email** o il **nome** (stesso primo nome + una parola del cognome in comune; se un nome manca, basta il cognome con gli stessi coperti). Calcolato al momento, niente stato salvato: badge «DOPPIONE?» nel Planning su tutte e due le righe (dettagli nella riga espansa), riga «⚠️ possibile doppione di #…» nell'esito dell'evento e notifica M.A agli admin quando la prenotazione TheFork è nuova. Non unisce niente: si cancella a mano quella in più. Sullo storico 2025-26 segnala una sola coppia (Petersen, 16/10/2026).

**Clienti inseriti a mano** (prenotazioni 2.5, `collega_cliente_esistente`). Se da TheFork arriva un cliente che TRGB non conosce per id, ma nel CRM c'è **un solo** cliente senza id TheFork con lo stesso telefono o la stessa email, gli si assegna l'id TheFork e viene aggiornato (regole dei protetti) invece di crearne un altro. Con più candidati non si collega niente. Telefoni dall'API: se arrivano già internazionali («+45…») si tengono così (prima `normalize_phone` metteva «39» davanti anche ai numeri esteri).

**Recupero automatico** (prenotazioni 2.6). Thread di sfondo nel backend (`avvia_recupero_periodico`, avviato da `main.py` se il modulo è attivo): ogni `THEFORK_RECUPERO_MINUTI` (default 15, `0` = spento; primo giro 5 minuti dopo l'avvio) rilegge le prenotazioni **modificate su TheFork ieri e oggi** e sistema solo quelle diverse da TRGB (`solo_se_cambia`: se i campi coincidono non chiede nemmeno il cliente). Nel registro finiscono solo quelle corrette, come `recupero_automatico`. Serve perché TheFork non rimanda un avviso perso (TRGB spento per push o riavvio). Stato e ultimo giro in Impostazioni → TheFork.

**Giro veloce** (prenotazioni 2.79, 2026-12-04). Fra un recupero completo e l'altro, ogni `THEFORK_RECUPERO_VELOCE_MINUTI` (default 2, `0` = spento) `recupero_automatico(veloce=True)` chiede il solo elenco delle modificate ieri e oggi (una chiamata) e legge soltanto gli uuid che l'ultimo giro non aveva (`_visti_recupero`, in memoria). Una prenotazione nuova o toccata per la prima volta entra in ~2 minuti; una seconda modifica alla stessa prenotazione e i tavoli (data del pasto) restano al giro completo. Nato perché gli avvisi diretti non arrivano dal 16/10 e 15 minuti di ritardo sono rischiosi (Marco). Stato in Impostazioni → TheFork, riga «Giro veloce».

**Stati dell'evento.** `fatto` (con esito: «prenotazione inserita #id…»), `ignorato` (recensioni, altro ristorante, 404 su TheFork), `in_attesa` (credenziali mancanti), `errore` (API giù, 429…: TheFork non riprova dopo il nostro 200, si riprova dalle Impostazioni).

**UI.** Impostazioni Prenotazioni → **🍴 TheFork** (solo admin): stato collegamento, indirizzo webhook (token mascherato), «Prova connessione», «Rielabora in sospeso», «Recupera un periodo» (per data modifica o data pasto, max un anno / 2.000 prenotazioni), registro avvisi con «Riprova».

**Non fatto (di proposito).** Recensioni (gli avvisi arrivano e si ignorano); scrittura verso TheFork (creare/modificare prenotazioni da TRGB: l'API lo consente, scope `tfm-restaurant:reservations`); notifica M.A allo staff a ogni prenotazione nuova.

**Provato** su copia del DB con un finto server TheFork: token errato/assente 401, non configurato 503, JSON rotto 400; evento senza credenziali → in_attesa → rielaborato; prenotazione già importata da XLSX aggiornata senza doppioni (cliente collegato); prenotazione + cliente nuovi; cancellazione; recensione ignorata; 404; altro ristorante; recupero periodo; API irraggiungibile → errore → riprova; un solo token per tutta la prova; ruolo sala → 403; integrity_check ok. Import XLSX clienti e prenotazioni: risultati identici byte per byte fra codice vecchio e nuovo.
