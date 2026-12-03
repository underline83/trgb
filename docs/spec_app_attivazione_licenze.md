# Spec — App unica, attivazione col QR e licenza a dispositivi

> Scritta il 2026-12-03. Stato: **BOZZA DA GUARDARE — nessun codice scritto.**
> Classificazione: `[core]` (vale per ogni locale; niente di specifico Tre Gobbi).
> Regola di lavoro: pezzo grosso → prima struttura e schermate, poi codice. I «Punti aperti» in fondo li decide Marco, uno alla volta.

## 1. Cosa ha deciso Marco (3 dicembre 2026)

| # | Decisione | Parole sue |
|---|---|---|
| D1 | **Un'app sola** «TRGB» sullo store; al primo avvio si collega al sistema del locale e si attiva. Poi profilo e PIN come oggi. | «B. Al primo login si connette al sistema… una volta connessa si attiva» |
| D2 | **Effetto scenico** al collegamento, come l'abbinamento dell'Apple Watch. | «mi piacerebbe un effetto scenico come quando Apple Watch si collega all'iPhone» |
| D3 | **Si attiva con un QR** emesso da chi installa TRGB e consegnato al cliente (stampato o mandato sul cellulare). | «un QR che viene stampato la prima volta, e dato al cliente oppure inviato al suo cellulare» |
| D4 | **Un QR per locale, rigenerabile.** | «QR per locale rigenerabile» |
| D5 | **Licenza a dispositivi**: il locale può attivare tot dispositivi; si vendono tagli diversi. | «il locale può installare la app su tot dispositivi, così posso vendere più licenze o licenze diverse» |
| D6 | **Il tetto vale per tutto**, browser compreso. | «sì, vale per tutto» |
| D7 | **I posti li gestisce l'admin del locale** (stacca un dispositivo); quanti posti ha la licenza lo decide chi vende. | «admin del locale può gestire gli slot» |
| D8 | **Lo stesso telefono può essere collegato a più locali.** | «sì» |
| D9 | **Rigenerare il QR non stacca nessuno**: vale per le attivazioni future, il vecchio smette di funzionare. «Stacca tutti» è un tasto a parte, raro, con conferma. | «concordo» |

Scartate: un'app per ogni locale (un invio ad Apple per cliente); account centrale con email e password (sistema di accessi nuovo: si può aggiungere sopra più avanti).

Dati per buoni da Claude, non contestati (da confermare, vedi P1): le pagine pubbliche non contano; il connettore non occupa un posto; i dispositivi che l'osteria usa già entrano attivati d'ufficio.

## 2. Com'è oggi (letto dal codice il 2026-12-03)

- L'indirizzo del server è **scritto nella build**: `VITE_API_BASE_URL`. Lo leggono direttamente 6 file (`config/api.js`, `LoginForm.jsx`, `CambioPIN.jsx`, `ChiusuraTurno.jsx`, `ChiusureTurnoLista.jsx`, `CorrispettiviGestione.jsx`); altri 232 passano da `API_BASE` di `config/api.js`.
- Il server riconosce **l'utente** (token dopo profilo + PIN, tenuto in `localStorage`), **non il dispositivo**.
- `GET /auth/tiles` (i nomi dei profili per la pagina di login) è **pubblico**: chiunque apra `app.tregobbi.it` vede i nomi dello staff.
- Esiste già `notifiche_dispositivi` (push, 2026-11-24): un dispositivo si registra per ricevere le notifiche. È un'altra cosa rispetto all'attivazione, ma va collegata (stesso dispositivo, una riga sola per l'admin).
- Le origini ammesse dal server (CORS) sono un elenco fisso in `main.py`: l'app impacchettata ne ha una sua, da aggiungere.
- Branding e testi arrivano già dal server del locale (`/locale/branding.json`, `/locale/strings.json`): l'app può «vestirsi» dopo il collegamento senza lavoro nuovo.

## 3. I tre pezzi

```
   trgb.it  (REGISTRO)              server del LOCALE                 DISPOSITIVO
   ───────────────────              ─────────────────                 ───────────
   locale → dov'è il server         elenco dei dispositivi            app TRGB / browser
   quanti posti ha la licenza       conta i posti, li libera          tiene: quale locale,
   il QR in vigore                  controlla OGNI richiesta          la sua «tessera»
```

**A. Registro su trgb.it** — piccolo, lo gestisce chi vende. Per ogni locale: codice, indirizzo del server, posti della licenza, QR in vigore. Da qui si emette e si rigenera il QR. Non contiene dati del ristorante.

**B. Server del locale** — tabella nuova dei dispositivi attivati (nome, tipo, attivato quando e da chi, ultimo accesso, stato). Ogni richiesta porta la «tessera» del dispositivo: senza tessera valida il server non risponde, nemmeno con i nomi dei profili. È qui che si contano i posti.

**C. Dispositivo** — al primo avvio non sa niente. Inquadra il QR → chiede al registro dov'è il server → si presenta al server del locale → se c'è posto riceve la tessera e si attiva. Da lì l'indirizzo del server lo legge da ciò che ha salvato, non dalla build.

## 4. Il giro dell'attivazione

1. Chi installa crea il locale nel registro, sceglie i posti, emette il QR (PDF da stampare + link da mandare).
2. Il dispositivo apre l'app (o `app.<dominio>` dal browser): schermata «Collega il tuo locale», nuvola di puntini.
3. Inquadra il QR (dal browser del PC: incolla il link o scrive il codice).
4. Il registro risponde: nome del locale, indirizzo del server.
5. Il dispositivo si presenta al server del locale col segreto del QR.
6. Il server controlla: QR in vigore? posti liberi? → registra il dispositivo, gli dà la tessera. La nuvola si chiude nell'anello col nome del locale (D2).
7. Chiede un nome al dispositivo («iPad sala», «iPhone di Marco»), proposto in automatico e modificabile.
8. Scelta del profilo e PIN, come oggi.

Se non c'è posto: «Licenza al completo — N dispositivi su N. Chiedi all'amministratore di liberare un posto.» Nessun dato del locale viene mostrato.

## 5. Le schermate (da disegnare prima del codice)

| Schermata | Dove | Chi |
|---|---|---|
| S1 «Collega il tuo locale» + effetto | app e browser, primo avvio | chiunque |
| S2 «Dai un nome a questo dispositivo» | subito dopo | chiunque |
| S3 «Licenza al completo» | al posto di S1 riuscita | chiunque |
| S4 «Questo dispositivo è stato scollegato» | quando l'admin lo stacca | chiunque |
| S5 Impostazioni › **Dispositivi**: elenco, ultimo accesso, «Stacca», contatore «7 su 10» | gestionale | admin del locale |
| S6 Cambio locale (per chi ne ha più d'uno, D8) | app | chiunque |
| S7 Registro: locali, posti, «Emetti QR», «Rigenera», «Stacca tutti» | trgb.it | chi vende |
| S8 Il foglio col QR da stampare / il messaggio da mandare | PDF / link | chi vende → cliente |

## 6. Cosa cambia nel gestionale di oggi

1. **Indirizzo del server scelto all'avvio** (non più nella build): un punto solo da cui tutti lo leggono; i 6 file che lo leggono per conto loro passano da lì. Per `app.tregobbi.it` nel browser resta un valore di partenza, così non cambia niente per chi lo usa oggi finché non si accende il controllo.
2. **Tessera del dispositivo su ogni richiesta** + controllo lato server, con l'elenco di ciò che resta aperto (P1).
3. **`/auth/tiles` non più pubblico**: i nomi dei profili solo a un dispositivo attivato.
4. **Pagina Impostazioni › Dispositivi** (S5), con permesso suo nella matrice (M.G).
5. **Passaggio dell'osteria**: un periodo in cui il controllo è «solo osserva» (registra i dispositivi che entrano, non blocca nessuno); poi Marco guarda l'elenco, toglie gli estranei, e si accende il blocco. Nessuno resta chiuso fuori.
6. **Interruttore per locale**: il controllo si accende locale per locale (come i moduli), così l'istanza pulita e la demo possono fare da cavia prima dell'osteria.

## 7. Ordine dei lavori proposto

| Fase | Cosa | Tocca la produzione? |
|---|---|---|
| 0 | Schermate S1–S8 da guardare e scegliere | no |
| 1 | Indirizzo del server scelto all'avvio (punto 6.1), senza cambiare comportamento | sì, ma invisibile |
| 2 | Dispositivi sul server del locale in modalità «solo osserva» + pagina S5 | sì, non blocca |
| 3 | Registro su trgb.it + emissione QR (serve l'istanza pulita accesa) | no |
| 4 | Attivazione vera (S1–S4) provata su **pulita** e **demo** | no |
| 5 | Accensione del blocco sull'osteria, dopo la pulizia dell'elenco | sì |
| 6 | App impacchettata (Capacitor) con lo stesso giro, QR dalla fotocamera | — |

Le fasi 1–5 valgono anche senza app: la licenza a dispositivi funziona già dal browser. L'app arriva per ultima e trova tutto pronto.

## 8. Punti aperti — li decide Marco

- **P1. Cosa NON conta come dispositivo.** Proposta: pagine pubbliche (prenotazioni dal sito, carta vini, sito), connettore (Q/Claude), ponte di stampa. E lo **schermo di cucina** e un eventuale **iPad kiosk in sala**? Occupano un posto (proposta: sì, sono dispositivi come gli altri).
- **P2. Lo stesso iPhone può contare più volte.** Su iPhone il browser, l'icona sulla Home e l'app tengono memorie separate: lo stesso telefono, usato in due modi, occuperebbe due posti. Si conta «un'installazione» o si prova a riconoscere il telefono? (Riconoscerlo con certezza dal browser non si può.)
- **P3. Dispositivi dimenticati.** Un posto occupato da un telefono che non entra più da mesi si libera da solo dopo un periodo (regolabile, per locale) o solo a mano?
- **P4. Se trgb.it non risponde.** Proposta: i dispositivi già attivati continuano a lavorare (parlano solo col server del locale); senza registro non si possono solo fare attivazioni nuove.
- **P5. Dove vive il numero dei posti.** Nel registro (si cambia da trgb.it e il server del locale lo legge) o scritto nel server del locale (più semplice, ma lo cambia chi ha accesso al server)?
- **P6. Chi può attivare.** Basta il QR (chiunque lo inquadri prende un posto, se c'è), o dopo il QR serve il PIN di un admin la prima volta su quel dispositivo? Con solo il QR, un foglio in giro può riempire i posti; l'admin li libera, ma è una seccatura.
- **P7. Cancellare i dati del browser** fa perdere la tessera: il posto resta occupato finché l'admin non lo libera. Accettabile? (Alternativa: nessuna semplice.)
- **P8. L'effetto (D2).** La prima prova è piaciuta come direzione? Più vicino all'Apple Watch (nuvola a tutto schermo da inquadrare) o va bene l'anello?
- **P9. Prezzi e tagli** (2, 5, 10 posti…): fuori da questa spec, ma il registro deve poterli rappresentare.

## 9. Rischi

| Rischio | Come si copre |
|---|---|
| Chiudere fuori lo staff in servizio | fase «solo osserva», accensione a osteria chiusa, tasto di emergenza lato server per spegnere il controllo |
| Tessera copiata da un dispositivo all'altro | la tessera è legata al dispositivo che l'ha ricevuta; l'admin vede «ultimo accesso» e stacca; non è una cassaforte, è un contatore onesto |
| Revisione Apple | locale «demo» con QR/codice dedicato da dare ad Apple; serve l'istanza demo |
| Toccare 238 file per l'indirizzo del server | si cambia il punto unico (`config/api.js`) e i 6 che fanno da sé; gli altri non si toccano |

## 10. Riferimenti

- Q: decisione #470 (questa), obiettivo #467 (tre istanze), #464 (frontend statico), #81 (Capacitor).
- `docs/piano_frontend_statico.md`, `docs/analisi_app_apple.md`, `docs/spec_notifiche_push.md`, `docs/architettura_locale.md`.
