# Spec — Sezioni aperte e bozze: lasciare un lavoro a metà

> Scritta il 2026-12-08. Stato: **BOZZA DA GUARDARE — nessun codice scritto.**
> Classificazione: `[core]`, pezzo di **platform** (vale per ogni locale e per ogni modulo; niente di specifico Tre Gobbi).
> Regola di lavoro: pezzo grosso → prima struttura e schermate, poi codice. I «Punti aperti» in fondo li decide Marco, uno alla volta.

---

## 1. Il bisogno (parole di Marco, 8 dicembre 2026)

«Con due app uguali aperte io posso passare a tempo zero per esempio dalla cassa alle prenotazioni, magari lasciando a metà una prenotazione; ora non posso, devo finire e andare a fare altro.»

Non gli serve vedere due sezioni affiancate («perderebbe senso per dimensione su iPad»). Gli serve **uscire da un lavoro a metà e ritrovarlo com'era**.

## 2. Cosa ha deciso Marco

| # | Decisione | Parole sue |
|---|---|---|
| D1 | **Si risolve dentro TRGB** («sezioni aperte» + bozze), non con due finestre della stessa app. Le due finestre su iPad restano la riserva, se la grafica non regge. | «se graficamente riusciamo a gestire bene la B mi piace, se non riusciamo a me andrebbe bene anche A» |
| D2 | **Su telefono**: le sezioni aperte stanno in cima al menu che si apre dal titolo («Aperte ora», con «Riprendi»). **Su tablet**: schede sotto la testata. | «direi 2 per iphone e 1 per ipad» |
| D3 | **Moduli da cui partire**: Cassa / presa comanda, Prenotazioni, e forse Cucina. | «Modulo Cassa/Presa comanda, Modulo prenotazioni; e forse modulo Cucina?» |
| D4 | Ordine: prima piattaforma e Prenotazioni, poi Comanda (se serve), poi Cucina. | «procedi» |
| D5 | **La bozza è del profilo che l'ha lasciata**: sull'iPad condiviso la vede solo lui, non chi entra dopo col suo PIN. (Era P1.) | «Procedi» alla proposta «solo lui» |

Scartato lo stesso giorno: dividere TRGB in un'app per modulo (resta l'app unica del 3/12, `spec_app_attivazione_licenze.md` D1).

Disegni guardati: tela «TRGB — Sezioni aperte (3 proposte)» (claude.ai, artifact di Marco): tre proposte su iPhone e le stesse tre su iPad. La proposta 3 («solo la bozza», una striscia in basso) resta come rinforzo possibile su telefono (P7).

## 3. Com'è oggi (letto dal codice il 2026-12-08)

- `App.jsx` ha un solo blocco di rotte (203 `<Route>`, pagine caricate con `lazy`). Quando si cambia sezione **la pagina di prima viene smontata**: tutto ciò che teneva in memoria (campi compilati, riga aperta, filtri) sparisce.
- **Non esiste nessun meccanismo di bozza** nel frontend.
- `Header.jsx` sa già qual è il modulo corrente (lo ricava dall'indirizzo, con `MODULES_MENU`) e apre il menu dei moduli dal titolo: è il posto dove va «Aperte ora» sul telefono.
- **Prenotazioni**: il modulo «nuova prenotazione» è `PrenotazioniForm.jsx` (23 campi, stato tutto in memoria). Si apre come riquadro da quattro punti: Servizio, Elenco/Planning, Mappa, scheda Cliente. Chiuderlo o cambiare sezione butta via quello che c'era scritto.
- **Comanda**: ogni tocco è già una chiamata al server (`ComandeConto.jsx`: righe, uscite, coperti, note). Tornando su `/comande/conti/<id>` il conto si ritrova com'era. Qui **non serve una bozza**: basta «torno dov'ero». (Da confermare alla prova i due riquadri con testo libero: prezzo libero e motivo dello storno.)
- **Cucina**: la pagina da telefono `CucinaMobile.jsx` è la più grossa (20 campi, 77 pezzi di stato); poi `CucinaProduzioni.jsx`, `CucinaFrigoriferiPanel.jsx`, `ListaSpesa.jsx`. Da guardare una per una: cosa si salva già a ogni tocco e cosa no.
- Soglie di schermo che esistono già: `hooks/useTelefono.js` (sotto 640 px) e `useSchermoLargo` (da 768 px, oggi dentro `pages/comande/comandeApi.js`, cioè dentro un modulo).

## 4. I due pezzi

Sono due cose diverse, e solo la seconda va fatta pagina per pagina.

**A. Sezioni aperte — «torno dov'ero»** (piattaforma, vale per tutti i moduli dal primo giorno)

- Per ogni modulo in cui sei entrato, TRGB ricorda **l'ultimo indirizzo** in cui eri (pagina, tavolo, giorno, filtri che stanno nell'indirizzo).
- L'elenco delle sezioni aperte vive **sul dispositivo**. Ogni voce: modulo, ultimo indirizzo, una riga di contesto («Tavolo 4», «Nuova prenotazione a metà: Rossi, 4 persone»), se ha una bozza.
- Tornare su una sezione aperta porta all'ultimo indirizzo, non alla prima pagina del modulo.
- Le pagine NON restano accese in memoria una sopra l'altra: con 203 rotte è un rifacimento rischioso e su telefono costa memoria. Lo stato si ritrova dall'indirizzo e dalla bozza. (Scelta tecnica di Claude.)
- Compaiono solo i moduli attivi per il locale e permessi al ruolo: l'elenco passa dagli stessi filtri del menu di oggi.

**B. Bozze** (un mattone, poi una pagina alla volta)

- Un punto solo di piattaforma a cui una pagina affida «quello che sto compilando»: lo salva da solo mentre scrivi, lo restituisce quando la pagina si riapre, lo cancella quando salvi davvero o quando dici «butta».
- La pagina dichiara anche la riga di contesto che si legge in «Aperte ora».
- Prima versione: la bozza sta **sul dispositivo** (nessuna tabella nuova, nessuna migrazione). Averla anche da un altro dispositivo vuol dire salvarla sul server: è il punto P4.
- Una bozza di prenotazione contiene dati di un cliente (nome, telefono, allergie): di chi è e quanto dura sono i punti P1 e P2.

Nome provvisorio del mattone: **M.N «Bozze e sezioni aperte»** (da confermare quando entra in `architettura_mattoni.md`).

## 5. Come si vede (D2)

- **Telefono** (sotto la soglia): il titolo in testata porta un numerino quando c'è più di una sezione aperta. Il menu che si apre dal titolo ha in cima «Aperte ora»: una riga per sezione, quella con la bozza è evidenziata e ha «Riprendi» e «×» (chiudi la sezione). Sotto, «Tutti i moduli» come oggi.
- **Tablet e computer** (dalla soglia in su): una fila di schede sotto la testata, una per sezione aperta; quella con la bozza porta il pallino e la riga di contesto; «+» apre il menu dei moduli.
- La soglia è la larghezza della finestra, non il tipo di dispositivo: un browser stretto si comporta come un telefono. Si riusa una soglia che esiste (§3); `useSchermoLargo` va portato fra gli hook di piattaforma, perché la testata non può importare da un modulo.
- Con una sola sezione aperta non si vede niente di nuovo: né numerino né schede.

## 6. Ordine dei lavori proposto

| Fase | Cosa | Tocca la produzione? |
|---|---|---|
| 0 | Disegni e scelta della forma | fatto l'8/12 (D2) |
| 1 | Pezzo A: sezioni aperte + «Aperte ora» nel menu (telefono) + schede (tablet) | sì, solo frontend |
| 2 | Pezzo B: il mattone delle bozze + `PrenotazioniForm.jsx` (da tutti e quattro i punti da cui si apre) | sì, solo frontend |
| 3 | Comanda: prova sul conto; bozza solo se i due riquadri con testo libero la chiedono | forse niente |
| 4 | Cucina: una pagina alla volta, partendo da `CucinaMobile.jsx` | sì, solo frontend |
| 5 | Altri moduli quando serve. La Cassa, quando si disegna, nasce già con le bozze | — |

Le fasi 1 e 2 si possono pushare separate: la 1 da sola dà già «torno dov'ero».

## 7. Punti aperti — li decide Marco

- ~~P1. Di chi è la bozza.~~ **Deciso l'8/12 (D5): solo del profilo che l'ha lasciata.**
- **P2. Quanto dura una bozza.** Fino a quando la riprendi o la butti, oppure scade da sola (a fine servizio, a fine giornata, dopo N ore)? Il valore non va scritto nel codice: se scade, la durata è un'impostazione.
- ~~P3. Quante sezioni aperte.~~ **Chiuso da solo (scelta tecnica di Claude):** una sezione aperta è un modulo, quindi al massimo ce ne sono tante quanti i moduli attivi. Nessun tetto da impostare. Resta il «×» per chiuderne una.
- **P4. Bozza anche da un altro dispositivo.** Comincio la prenotazione sull'iPhone e la finisco sull'iPad: serve? Vuol dire salvarla sul server (tabella nuova, migrazione, permessi). Proposta: non nella prima versione.
- **P5. Più bozze dello stesso tipo.** Due prenotazioni a metà insieme (squilla il telefono mentre ne scrivi una): una sola bozza per tipo, o un elenco?
- **P6. Cambio profilo e uscita.** Proposta, come conseguenza di D5: anche le sezioni aperte sono del profilo. Chi entra dopo non vede quelle di prima; chi rientra ritrova le sue e le sue bozze. Da confermare.
- **P7. Rinforzo sul telefono.** Se il numerino accanto al titolo non basta a ricordare la bozza, si aggiunge la striscia «Hai lasciato a metà…» (proposta 3) solo quando c'è una bozza. Da decidere dopo averlo usato.
- **P8. La riserva (D1).** Le due finestre della stessa app su iPad si riguardano quando c'è l'app impacchettata, non prima.

## 8. Rischi

| Rischio | Come si copre |
|---|---|
| Una bozza vecchia riapre dati che non valgono più (tavolo ormai occupato, fascia chiusa) | alla ripresa il modulo rifà i suoi controlli come su una prenotazione nuova; la bozza dice quando è stata lasciata |
| Dati di un cliente lasciati su un dispositivo condiviso | P1 e P2; la bozza si cancella al salvataggio e con «butta» |
| La memoria del browser viene svuotata (iPhone sotto pressione, dati cancellati) | la bozza sul dispositivo si perde: è il limite della prima versione, si toglie solo con P4 |
| La testata si affolla | niente di nuovo con una sola sezione; su telefono zero spazio in più |

## 9. Riferimenti

- Q: decisione #497 (questa).
- `docs/spec_app_attivazione_licenze.md` (app unica; un dispositivo = un posto, anche con più sezioni aperte), `docs/architettura_mattoni.md`, `docs/styleguide.md`.
- Codice letto: `frontend/src/App.jsx`, `components/Header.jsx`, `config/modulesMenu.js`, `pages/prenotazioni/PrenotazioniForm.jsx`, `pages/comande/ComandeConto.jsx`, `pages/cucina/CucinaMobile.jsx`, `hooks/useTelefono.js`.
