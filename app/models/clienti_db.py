# @version: v1.3-clienti-wal-protected
# -*- coding: utf-8 -*-
"""
Database Clienti — TRGB Gestionale (modulo CRM)

Contiene:
- Tabella clienti (anagrafica importata da TheFork + campi extra CRM)
- Tabella clienti_tag (categorie personalizzabili: VIP, abituale, ecc.)
- Tabella clienti_tag_assoc (associazione many-to-many cliente ↔ tag, con flag auto/manuale)
- Tabella clienti_note (diario interazioni: telefonate, preferenze, eventi)
- Tabella clienti_prenotazioni (storico prenotazioni da TheFork)
- Tabella clienti_alias (merge duplicati: mappa thefork_id secondari al cliente principale)
"""

import sqlite3

from app.utils.locale_data import locale_data_path

# R6.5 — path tenant-aware. Modulo: clienti (CRM + prenotazioni + preventivi).
DB_PATH = locale_data_path("clienti.sqlite3")


def get_clienti_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    # Fix 1.11.2 (sessione 52) — vedi nota in bevande_db.py
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA busy_timeout=30000")
    return conn


def init_clienti_db() -> None:
    """
    Inizializza il DB clienti.
    Crea le tabelle con IF NOT EXISTS per sicurezza su DB nuovi e vecchi.
    """
    conn = get_clienti_conn()
    cur = conn.cursor()

    # ── TABELLA CLIENTI ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            thefork_id      TEXT UNIQUE,

            -- Anagrafica
            titolo          TEXT,
            nome            TEXT NOT NULL,
            cognome         TEXT NOT NULL,
            email           TEXT,
            telefono        TEXT,
            telefono2       TEXT,
            data_nascita    TEXT,
            lingua          TEXT DEFAULT 'it_IT',

            -- Indirizzo
            indirizzo       TEXT,
            cap             TEXT,
            citta           TEXT,
            paese           TEXT DEFAULT 'Italy',

            -- CRM
            vip             INTEGER NOT NULL DEFAULT 0,
            rank            TEXT,
            promoter        INTEGER NOT NULL DEFAULT 0,
            newsletter      INTEGER NOT NULL DEFAULT 0,
            risk_level      TEXT,
            spending_behaviour REAL,

            -- Preferenze ristorante
            pref_cibo       TEXT,
            pref_bevande    TEXT,
            pref_posto      TEXT,
            restrizioni_dietetiche TEXT,
            allergie        TEXT,

            -- Note generali (importate da TheFork)
            note_thefork    TEXT,

            -- Stato
            attivo          INTEGER NOT NULL DEFAULT 1,
            origine         TEXT DEFAULT 'thefork',

            -- Date
            thefork_created TEXT,
            thefork_updated TEXT,
            created_at      TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            updated_at      TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # Trigger per aggiornare updated_at
    cur.execute("""
        CREATE TRIGGER IF NOT EXISTS clienti_update_ts
        AFTER UPDATE ON clienti
        FOR EACH ROW
        BEGIN
          UPDATE clienti
          SET updated_at = datetime('now','localtime')
          WHERE id = OLD.id;
        END
    """)

    # ── TABELLA TAG (categorie personalizzabili) ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_tag (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            nome    TEXT NOT NULL UNIQUE,
            colore  TEXT NOT NULL DEFAULT '#0d9488',
            ordine  INTEGER NOT NULL DEFAULT 0
        )
    """)

    # Tag di default
    cur.execute("""
        INSERT OR IGNORE INTO clienti_tag (nome, colore, ordine) VALUES
        ('VIP',        '#7c3aed', 1),
        ('Abituale',   '#0d9488', 2),
        ('Occasionale','#6b7280', 3),
        ('Aziendale',  '#2563eb', 4),
        ('Turista',    '#d97706', 5),
        ('Stampa',     '#dc2626', 6),
        ('Amico',      '#059669', 7)
    """)

    # ── ASSOCIAZIONE CLIENTE ↔ TAG ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_tag_assoc (
            cliente_id  INTEGER NOT NULL REFERENCES clienti(id) ON DELETE CASCADE,
            tag_id      INTEGER NOT NULL REFERENCES clienti_tag(id) ON DELETE CASCADE,
            PRIMARY KEY (cliente_id, tag_id)
        )
    """)

    # ── DIARIO NOTE / INTERAZIONI ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_note (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id  INTEGER NOT NULL REFERENCES clienti(id) ON DELETE CASCADE,
            tipo        TEXT NOT NULL DEFAULT 'nota',
            testo       TEXT NOT NULL,
            data        TEXT NOT NULL DEFAULT (date('now','localtime')),
            autore      TEXT,
            created_at  TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # ── PRENOTAZIONI (storico TheFork) ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_prenotazioni (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id      INTEGER REFERENCES clienti(id) ON DELETE SET NULL,
            thefork_customer_id TEXT,
            thefork_booking_id  TEXT UNIQUE,

            -- Dettagli prenotazione
            data_pasto      TEXT NOT NULL,
            ora_pasto       TEXT,
            stato           TEXT NOT NULL,
            pax             INTEGER NOT NULL DEFAULT 2,
            tavolo          TEXT,
            canale          TEXT,
            occasione       TEXT,

            -- Note
            nota_ristorante TEXT,
            nota_cliente    TEXT,

            -- Booking info
            data_prenotazione TEXT,
            prenotato_da    TEXT,

            -- Economico
            importo_conto   TEXT,
            sconto          REAL,
            menu_preset     TEXT,
            offerta_speciale INTEGER DEFAULT 0,

            -- Yums / Imprint
            yums            INTEGER DEFAULT 0,
            imprint         INTEGER DEFAULT 0,
            importo_imprint TEXT,

            -- Risposte form personalizzati
            degustazione    TEXT,
            allergie_segnalate TEXT,
            tavolo_esterno  INTEGER DEFAULT 0,
            seggioloni      TEXT,

            -- Waiting list / walk-in
            waiting_list    INTEGER DEFAULT 0,

            created_at      TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # ── ALIAS per merge duplicati ──
    # Quando mergiamo due clienti, il thefork_id del "secondario" finisce qui
    # così l'import TheFork continua a riconoscere entrambi gli ID
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_alias (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id      INTEGER NOT NULL REFERENCES clienti(id) ON DELETE CASCADE,
            thefork_id      TEXT NOT NULL UNIQUE,
            merged_from_id  INTEGER,
            created_at      TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # ── ESCLUSIONI DUPLICATI ──
    # Coppie di clienti che l'utente ha esplicitamente marcato come "non duplicati"
    # (es. marito e moglie con stesso telefono)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_no_duplicato (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_a   INTEGER NOT NULL REFERENCES clienti(id) ON DELETE CASCADE,
            cliente_b   INTEGER NOT NULL REFERENCES clienti(id) ON DELETE CASCADE,
            motivo      TEXT,
            created_at  TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            UNIQUE(cliente_a, cliente_b)
        )
    """)

    # ── CODA REVISIONE IMPORT (diff tra CRM e TheFork) ──
    # Quando un campo è diverso tra CRM (protetto) e TheFork, la differenza
    # viene salvata qui. Marco la revisiona dalla UI e decide se applicarla o ignorarla.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_import_diff (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id      INTEGER NOT NULL REFERENCES clienti(id) ON DELETE CASCADE,
            campo           TEXT NOT NULL,
            valore_crm      TEXT,
            valore_thefork  TEXT,
            data_import     TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            stato           TEXT NOT NULL DEFAULT 'pending',
            risolto_at      TEXT,
            UNIQUE(cliente_id, campo, stato)
        )
    """)

    # ── IMPOSTAZIONI CRM (soglie segmenti, configurazioni varie) ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_impostazioni (
            chiave      TEXT PRIMARY KEY,
            valore      TEXT NOT NULL,
            descrizione TEXT
        )
    """)
    # Valori di default per le soglie dei segmenti marketing
    cur.execute("""
        INSERT OR IGNORE INTO clienti_impostazioni (chiave, valore, descrizione) VALUES
        ('seg_abituale_min',       '5',   'Visite minime negli ultimi N mesi per essere "abituale"'),
        ('seg_occasionale_min',    '1',   'Visite minime negli ultimi N mesi per essere "occasionale"'),
        ('seg_nuovo_giorni',       '90',  'Giorni dalla prima visita per essere "nuovo"'),
        ('seg_nuovo_max_visite',   '2',   'Max visite per restare "nuovo"'),
        ('seg_perso_giorni',       '365', 'Giorni senza visite per essere "perso"'),
        ('seg_finestra_mesi',      '12',  'Finestra in mesi per contare le visite (abituale/occasionale)'),
        ('preventivi_luoghi',      '["Sala","Giardino","Dehor"]', 'Luoghi disponibili per preventivi eventi (JSON array)')
    """)

    # ── ALTER TABLE sicuri per DB esistenti ──

    # Campo 'protetto' su clienti: se 1, l'import TheFork NON sovrascrive i campi anagrafica
    try:
        cur.execute("ALTER TABLE clienti ADD COLUMN protetto INTEGER NOT NULL DEFAULT 0")
    except sqlite3.OperationalError:
        pass  # colonna già esistente

    # Campo 'auto' su clienti_tag_assoc: 0=manuale (CRM), 1=automatico (import)
    # I tag manuali NON vengono toccati dall'import
    try:
        cur.execute("ALTER TABLE clienti_tag_assoc ADD COLUMN auto INTEGER NOT NULL DEFAULT 0")
    except sqlite3.OperationalError:
        pass  # colonna già esistente

    # Campi nome2/cognome2 per coppie (moglie/marito sullo stesso contatto)
    try:
        cur.execute("ALTER TABLE clienti ADD COLUMN nome2 TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        cur.execute("ALTER TABLE clienti ADD COLUMN cognome2 TEXT")
    except sqlite3.OperationalError:
        pass

    # Stella oro (la mette solo il superadmin) + profilo calcolato (mig 236, 2026-11-16).
    # Qui per le installazioni nuove: la migrazione salta se clienti.sqlite3 non c'era ancora.
    cols_cl = {r[1] for r in cur.execute("PRAGMA table_info(clienti)").fetchall()}
    for col, tipo in (("stella_oro", "INTEGER NOT NULL DEFAULT 0"), ("stella_oro_da", "TEXT"), ("stella_oro_il", "TEXT"),
                      ("stella_oro_tolta", "INTEGER NOT NULL DEFAULT 0")):  # mig 237: tolta a un VIP TheFork
        if col not in cols_cl:
            cur.execute(f"ALTER TABLE clienti ADD COLUMN {col} {tipo}")
    if not cur.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='clienti_profilo'").fetchone():
        cur.execute("""
            CREATE TABLE IF NOT EXISTS clienti_profilo (
                cliente_id      INTEGER PRIMARY KEY,
                segmento        TEXT NOT NULL,
                punti           INTEGER NOT NULL DEFAULT 0,
                stelle_nere     INTEGER NOT NULL DEFAULT 0,
                stelle_argento  INTEGER NOT NULL DEFAULT 0,
                scontrino_medio REAL,
                conti_cassa     INTEGER NOT NULL DEFAULT 0,
                visite          INTEGER NOT NULL DEFAULT 0,
                visite_recenti  INTEGER NOT NULL DEFAULT 0,
                prima_visita    TEXT,
                ultima_visita   TEXT,
                no_show         INTEGER NOT NULL DEFAULT 0,
                eventi          INTEGER NOT NULL DEFAULT 0,
                attenzione      INTEGER NOT NULL DEFAULT 0,
                aggiornato_at   TEXT
            )
        """)

    # Rubrica del telefono (CardDAV, mig 238): un accesso per telefono
    if not cur.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='clienti_rubrica_accessi'").fetchone():
        cur.execute("""
            CREATE TABLE IF NOT EXISTS clienti_rubrica_accessi (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                nome            TEXT NOT NULL,
                utente          TEXT NOT NULL UNIQUE,
                password_hash   TEXT NOT NULL,
                creato_il       TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                creato_da       TEXT,
                ultimo_accesso  TEXT,
                attivo          INTEGER NOT NULL DEFAULT 1
            )
        """)

    # ── PRENOTAZIONI: colonne aggiuntive per modulo Prenotazioni ──
    pren_cols = [
        ("turno", "TEXT"),                       # 'pranzo' / 'cena'
        ("fonte", "TEXT"),                       # 'manuale' / 'thefork' / 'widget'
        ("creato_da", "TEXT"),                   # username TRGB
        ("conferma_inviata", "INTEGER DEFAULT 0"),
        ("reminder_inviato", "INTEGER DEFAULT 0"),
        ("reminder_at", "TEXT"),                 # quando è stato toccato «Riconferma su WhatsApp» (mig 252)
        ("token_cancellazione", "TEXT"),
        ("updated_at", "TEXT"),
        # Snapshot nome ospite da TheFork (fallback quando cliente_id e' NULL,
        # es. prenotazioni anonimizzate o senza Customer ID) — vedi migraz. 068
        ("nome_ospite", "TEXT"),
        ("cognome_ospite", "TEXT"),
        # Ultimo tavolo detto da TheFork (2026-11-26): se `tavolo` è uguale, il tavolo
        # segue TheFork; se è diverso è stato messo a mano in TRGB e resta quello.
        ("tavolo_thefork", "TEXT"),
        ("stato_thefork", "TEXT"),               # ultimo stato detto da TheFork (mig 254)
        ("pax_thefork", "INTEGER"),              # ultime persone dette da TheFork (mig 257)
        ("ora_thefork", "TEXT"),                 # ora mandata a TheFork se diversa da quella vera (mig 256)
        ("provenienza", "TEXT"),                 # da dove arriva chi prenota dal widget: instagram, google… (mig 261)
    ]
    existing_pren = [r[1] for r in cur.execute("PRAGMA table_info(clienti_prenotazioni)").fetchall()]
    for col_name, col_type in pren_cols:
        if col_name not in existing_pren:
            try:
                cur.execute(f"ALTER TABLE clienti_prenotazioni ADD COLUMN {col_name} {col_type}")
            except sqlite3.OperationalError:
                pass

    # ── TABELLA TAVOLI ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tavoli (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            nome            TEXT NOT NULL UNIQUE,
            zona            TEXT NOT NULL DEFAULT 'sala',
            posti_min       INTEGER NOT NULL DEFAULT 2,
            posti_max       INTEGER NOT NULL DEFAULT 4,
            combinabile     INTEGER NOT NULL DEFAULT 1,
            posizione_x     REAL DEFAULT 0,
            posizione_y     REAL DEFAULT 0,
            larghezza       REAL DEFAULT 60,
            altezza         REAL DEFAULT 60,
            forma           TEXT DEFAULT 'rect',
            attivo          INTEGER NOT NULL DEFAULT 1,
            note            TEXT,
            ordine          INTEGER DEFAULT 0
        )
    """)

    # ── COMBINAZIONI TAVOLI ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tavoli_combinazioni (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            nome            TEXT NOT NULL,
            tavoli_ids      TEXT NOT NULL,
            posti           INTEGER NOT NULL,
            uso_frequente   INTEGER DEFAULT 0,
            note            TEXT
        )
    """)

    # ── LAYOUT TAVOLI ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tavoli_layout (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            nome            TEXT NOT NULL UNIQUE,
            descrizione     TEXT,
            tavoli_attivi   TEXT NOT NULL,
            posizioni       TEXT,
            attivo          INTEGER DEFAULT 0,
            created_at      TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    # ── CONFIGURAZIONE PRENOTAZIONI ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS prenotazioni_config (
            chiave      TEXT PRIMARY KEY,
            valore      TEXT NOT NULL,
            descrizione TEXT
        )
    """)
    cur.execute("""
        INSERT OR IGNORE INTO prenotazioni_config (chiave, valore, descrizione) VALUES
        ('capienza_pranzo',         '35',    'Coperti massimi pranzo'),
        ('capienza_cena',           '50',    'Coperti massimi cena'),
        ('slot_pranzo',             '["12:00","12:15","12:30","12:45","13:00","13:15","13:30","14:00"]', 'Slot orari pranzo'),
        ('slot_cena',               '["19:00","19:30","19:45","20:00","20:15","20:30","21:00","21:30"]', 'Slot orari cena'),
        ('slot_pranzo_giorni',      '{}',    'Orari in più di pranzo per giorno della settimana, JSON {"6": ["11:45"]} (0=dom … 6=sab)'),
        ('slot_cena_giorni',        '{}',    'Orari in più di cena per giorno della settimana, JSON {"6": ["19:15"]} (0=dom … 6=sab)'),
        ('soglia_pranzo_cena',      '15:00', 'Ora che separa pranzo da cena'),
        ('giorni_anticipo_max',     '60',    'Max giorni in avanti per widget'),
        ('giorni_anticipo_min_ore', '2',     'Min ore prima per widget'),
        ('giorno_chiusura',         '3',     'Giorno chiuso (0=dom … 6=sab, 3=mer, -1=nessuno)'),
        ('durata_media_tavolo_min', '90',    'Durata media permanenza minuti'),
        ('widget_attivo',           '0',     'Widget pubblico attivo (0/1)'),
        ('widget_messaggio_pieno',  'Siamo al completo per questa data. Contattaci telefonicamente per verificare disponibilita.', 'Messaggio widget pieno'),
        ('template_wa_conferma',    'Ciao {nome}, confermiamo la prenotazione per {pax} persone il {data} alle {ora}. Vi aspettiamo! - Osteria Tre Gobbi', 'Template WA conferma'),
        ('template_wa_reminder',    'Ciao {nome}, vi ricordiamo la prenotazione per domani alle {ora} ({pax} persone). A presto! - Osteria Tre Gobbi', 'Template WA reminder')
    """)

    # ── LOG EMAIL PRENOTAZIONI ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS prenotazioni_email_log (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            prenotazione_id     INTEGER NOT NULL,
            tipo                TEXT NOT NULL,
            destinatario        TEXT,
            inviata_at          TEXT,
            errore              TEXT,
            FOREIGN KEY (prenotazione_id) REFERENCES clienti_prenotazioni(id)
        )
    """)

    # ── INDICI ──
    cur.execute("CREATE INDEX IF NOT EXISTS idx_clienti_cognome ON clienti(cognome)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_clienti_telefono ON clienti(telefono)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_clienti_email ON clienti(email)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_clienti_vip ON clienti(vip)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_clienti_nascita ON clienti(data_nascita)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_clienti_thefork ON clienti(thefork_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_clienti_note_cliente ON clienti_note(cliente_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_clienti_tag_assoc_cliente ON clienti_tag_assoc(cliente_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_clienti_tag_assoc_tag ON clienti_tag_assoc(tag_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_pren_cliente ON clienti_prenotazioni(cliente_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_pren_data ON clienti_prenotazioni(data_pasto)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_pren_stato ON clienti_prenotazioni(stato)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_pren_thefork_cust ON clienti_prenotazioni(thefork_customer_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_pren_thefork_book ON clienti_prenotazioni(thefork_booking_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_alias_cliente ON clienti_alias(cliente_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_alias_thefork ON clienti_alias(thefork_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_diff_cliente ON clienti_import_diff(cliente_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_diff_stato ON clienti_import_diff(stato)")

    # Indici prenotazioni aggiuntivi
    cur.execute("CREATE INDEX IF NOT EXISTS idx_pren_turno ON clienti_prenotazioni(turno)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_pren_fonte ON clienti_prenotazioni(fonte)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_pren_token ON clienti_prenotazioni(token_cancellazione)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_tavoli_zona ON tavoli(zona)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_tavoli_attivo ON tavoli(attivo)")

    # ── PREVENTIVI (modulo 10 — sessione 31) ──

    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_preventivi (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            numero            TEXT NOT NULL,
            cliente_id        INTEGER,

            titolo            TEXT NOT NULL,
            tipo              TEXT NOT NULL DEFAULT 'cena_privata',
            data_evento       TEXT,
            ora_evento        TEXT,
            n_persone         INTEGER,
            luogo             TEXT DEFAULT 'sala',

            stato             TEXT NOT NULL DEFAULT 'bozza',
            versione          INTEGER NOT NULL DEFAULT 1,

            note_interne      TEXT,
            note_cliente      TEXT,
            condizioni        TEXT,

            scadenza_conferma TEXT,
            canale            TEXT DEFAULT 'telefono',

            prenotazione_id   INTEGER,
            template_id       INTEGER,

            totale_calcolato  REAL DEFAULT 0,

            -- Menu proposto (ristorante-oriented — sessione 32)
            menu_nome            TEXT,
            menu_prezzo_persona  REAL DEFAULT 0,
            menu_descrizione     TEXT,

            creato_da         TEXT NOT NULL,
            created_at        TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            updated_at        TEXT NOT NULL DEFAULT (datetime('now','localtime')),

            FOREIGN KEY (cliente_id) REFERENCES clienti(id) ON DELETE SET NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_preventivi_righe (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            preventivo_id   INTEGER NOT NULL,
            ordine          INTEGER NOT NULL DEFAULT 0,
            descrizione     TEXT NOT NULL,
            qta             REAL DEFAULT 1,
            prezzo_unitario REAL DEFAULT 0,
            totale_riga     REAL DEFAULT 0,
            tipo_riga       TEXT DEFAULT 'voce',
            FOREIGN KEY (preventivo_id) REFERENCES clienti_preventivi(id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_preventivi_template (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            nome            TEXT NOT NULL,
            tipo            TEXT DEFAULT 'cena_privata',
            righe_json      TEXT,
            condizioni_default TEXT,
            attivo          INTEGER DEFAULT 1,
            created_at      TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            updated_at      TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # Trigger updated_at preventivi
    cur.execute("""
        CREATE TRIGGER IF NOT EXISTS trg_preventivi_updated
        AFTER UPDATE ON clienti_preventivi
        FOR EACH ROW
        BEGIN
            UPDATE clienti_preventivi SET updated_at = datetime('now','localtime') WHERE id = NEW.id;
        END
    """)

    cur.execute("""
        CREATE TRIGGER IF NOT EXISTS trg_preventivi_tpl_updated
        AFTER UPDATE ON clienti_preventivi_template
        FOR EACH ROW
        BEGIN
            UPDATE clienti_preventivi_template SET updated_at = datetime('now','localtime') WHERE id = NEW.id;
        END
    """)

    # ── Aggiunta colonne menu a clienti_preventivi (DB esistenti) ──
    existing_prev = {r[1] for r in cur.execute("PRAGMA table_info(clienti_preventivi)").fetchall()}
    for col_name, col_type in [
        ("menu_nome",           "TEXT"),
        ("menu_prezzo_persona", "REAL DEFAULT 0"),
        ("menu_descrizione",    "TEXT"),
    ]:
        if col_name not in existing_prev:
            try:
                cur.execute(f"ALTER TABLE clienti_preventivi ADD COLUMN {col_name} {col_type}")
            except sqlite3.OperationalError:
                pass

    # Indici preventivi
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prev_cliente ON clienti_preventivi(cliente_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prev_stato ON clienti_preventivi(stato)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prev_data ON clienti_preventivi(data_evento)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prev_numero ON clienti_preventivi(numero)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prev_righe_prev ON clienti_preventivi_righe(preventivo_id)")

    # ══════════════════════════════════════════════════════════════
    # GIFT CARD (modulo: clienti) — [core]
    #
    # Modello a USO UNICO: una gift card si emette, si scarica in un
    # colpo solo, oppure si annulla. Nessun saldo residuo parziale.
    #
    # NOTA SEMANTICA (stessa lezione di stato_pagamento_unificato §15):
    # `stato` descrive SOLO il ciclo di vita (attiva/usata/annullata).
    # La SCADENZA e' una dimensione separata, derivata da
    # `data_scadenza` a runtime: NON esiste lo stato 'scaduta'.
    # Una card scaduta resta `stato='attiva'` con `scaduta=true`
    # calcolato in API. Non mescolare le due cose.
    # ══════════════════════════════════════════════════════════════
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_giftcard (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            codice            TEXT NOT NULL UNIQUE,

            -- 'valore' = buono in euro | 'esperienza' = prestazione (es. cena per 2)
            tipo              TEXT NOT NULL DEFAULT 'valore',
            importo           REAL,
            descrizione       TEXT,

            -- Intestatario: cliente CRM se esiste, altrimenti nome libero.
            -- Nullable per permettere l'import dello storico (clienti non in anagrafica)
            cliente_id        INTEGER REFERENCES clienti(id) ON DELETE SET NULL,
            intestatario_nome TEXT,

            -- Ciclo di vita, NON la scadenza
            stato             TEXT NOT NULL DEFAULT 'attiva',

            data_emissione    TEXT NOT NULL DEFAULT (date('now','localtime')),
            data_scadenza     TEXT,
            data_utilizzo     TEXT,

            emessa_da         TEXT,
            utilizzata_da     TEXT,
            note              TEXT,

            created_at        TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            updated_at        TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # Log append-only di tutto cio' che succede a una card.
    # Serve a rispondere a "chi l'ha scaricata e quando" senza ambiguita'.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clienti_giftcard_movimenti (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            giftcard_id  INTEGER NOT NULL REFERENCES clienti_giftcard(id) ON DELETE CASCADE,

            -- 'emissione' | 'scarico' | 'annullo' | 'riattivazione' | 'modifica' | 'import'
            azione       TEXT NOT NULL,
            stato_prima  TEXT,
            stato_dopo   TEXT,
            utente       TEXT,
            note         TEXT,
            created_at   TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    cur.execute("CREATE INDEX IF NOT EXISTS idx_gc_codice ON clienti_giftcard(codice)")
    # UNIQUE sulla forma normalizzata: il vincolo UNIQUE sulla colonna e'
    # case-sensitive, quindi 'TG-1234' e 'tg1234' passerebbero come diversi
    # pur essendo lo stesso buono in mano al cliente. Qui li blocchiamo a DB,
    # non solo nel router.
    try:
        cur.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_gc_codice_norm
            ON clienti_giftcard(REPLACE(REPLACE(UPPER(codice),'-',''),' ',''))
        """)
    except sqlite3.OperationalError:
        # SQLite troppo vecchio per gli indici su espressione: resta il
        # controllo applicativo nel router.
        pass
    # Chiave casuale del QR sull'etichetta (2026-10-25, mig 213): il QR NON
    # porta il codice (B126-354 si indovina in sequenza) ma questa chiave.
    gc_cols = {r[1] for r in cur.execute("PRAGMA table_info(clienti_giftcard)").fetchall()}
    if "token_pubblico" not in gc_cols:
        cur.execute("ALTER TABLE clienti_giftcard ADD COLUMN token_pubblico TEXT")
    cur.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_gc_token "
        "ON clienti_giftcard(token_pubblico) WHERE token_pubblico IS NOT NULL"
    )
    cur.execute("CREATE INDEX IF NOT EXISTS idx_gc_stato ON clienti_giftcard(stato)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_gc_cliente ON clienti_giftcard(cliente_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_gc_scadenza ON clienti_giftcard(data_scadenza)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_gc_mov_card ON clienti_giftcard_movimenti(giftcard_id)")

    cur.execute("""
        CREATE TRIGGER IF NOT EXISTS trg_giftcard_updated
        AFTER UPDATE ON clienti_giftcard
        FOR EACH ROW
        BEGIN
            UPDATE clienti_giftcard SET updated_at = datetime('now','localtime') WHERE id = NEW.id;
        END
    """)

    # Impostazioni gift card — soglie configurabili da UI, mai hardcoded nel codice
    cur.execute("""
        INSERT OR IGNORE INTO clienti_impostazioni (chiave, valore, descrizione) VALUES
        ('giftcard_prefisso',       'B',   'Lettera di serie dei codici gift card (schema <lettera>1<anno>-<progressivo>, es. B126-354). Cambiare quando cambia bollettario'),
        ('giftcard_validita_mesi',  '12',  'Mesi di validita di default di una nuova gift card (0 = senza scadenza)'),
        ('giftcard_alert_giorni',   '30',  'Giorni prima della scadenza in cui far scattare l alert'),
        ('giftcard_importi_rapidi', '[25,50,100,150,200]', 'Importi proposti come bottoni rapidi in emissione (JSON array)')
    """)

    # Registro delle comunicazioni + recapiti collegati (mig 266, 2026-12-11). Qui per le
    # installazioni nuove: la migrazione salta se clienti.sqlite3 non c'era ancora.
    crea_tabelle_comunicazioni(conn)

    conn.commit()
    conn.close()


# ── REGISTRO DELLE COMUNICAZIONI + RECAPITI COLLEGATI (mig 266, 2026-12-11) ──
# Una riga per comunicazione col cliente (mail, chat WhatsApp del giorno, prenotazione, preventivo,
# recensione): la scrive clienti_comunicazioni_service allineandosi alle fonti, che restano
# l'originale. Doc: docs/modulo_clienti_crm.md § Comunicazioni.
COMUNICAZIONI_IMPOSTAZIONI = (
    ("com_allinea_minuti", "10",
     "Comunicazioni: ogni quanti minuti il registro si riallinea da solo alle fonti (posta, WhatsApp, prenotazioni)"),
    ("com_righe_lettura", "40",
     "Comunicazioni: quante righe dà una lettura se non lo si chiede (le altre si contano)"),
    ("com_frase_caratteri", "110",
     "Comunicazioni: lunghezza massima della frase corta di ogni riga"),
)

_COMUNICAZIONI_INDICI = {
    "idx_ccom_cliente": "CREATE INDEX idx_ccom_cliente ON clienti_comunicazioni(cliente_id, quando)",
    "idx_ccom_quando": "CREATE INDEX idx_ccom_quando ON clienti_comunicazioni(quando)",
    "idx_ccom_pren": "CREATE INDEX idx_ccom_pren ON clienti_comunicazioni(prenotazione_id)",
    "idx_ccomchi_valore": "CREATE INDEX idx_ccomchi_valore ON clienti_comunicazioni_chi(valore)",
    "idx_crec_valore": "CREATE INDEX idx_crec_valore ON clienti_recapiti(valore)",
    "idx_crec_cliente": "CREATE INDEX idx_crec_cliente ON clienti_recapiti(cliente_id)",
}


def crea_tabelle_comunicazioni(conn) -> None:
    """Crea (solo se mancano) le tabelle del registro. Nessuna scrittura su sqlite_master a regime."""
    ci = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type IN ('table','index')")}
    if "clienti_comunicazioni" not in ci:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS clienti_comunicazioni (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                chiave          TEXT NOT NULL UNIQUE,
                quando          TEXT NOT NULL,
                cliente_id      INTEGER,
                recapito        TEXT,
                canale          TEXT NOT NULL,
                verso           TEXT,
                natura          TEXT NOT NULL DEFAULT 'a_mano',
                argomento       TEXT NOT NULL DEFAULT 'altro',
                argomento_da    TEXT NOT NULL DEFAULT 'auto',
                frase           TEXT,
                frase_da        TEXT NOT NULL DEFAULT 'auto',
                fonte           TEXT NOT NULL,
                fonte_id        TEXT,
                rif             TEXT,
                presso          TEXT,
                caselle         TEXT,
                prenotazione_id INTEGER,
                preventivo_id   INTEGER,
                n               INTEGER NOT NULL DEFAULT 1,
                impronta        TEXT,
                fonte_sparita   INTEGER NOT NULL DEFAULT 0,
                creata_at       TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                aggiornata_at   TEXT
            )
        """)
    if "clienti_comunicazioni_chi" not in ci:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS clienti_comunicazioni_chi (
                com_id  INTEGER NOT NULL REFERENCES clienti_comunicazioni(id) ON DELETE CASCADE,
                tipo    TEXT NOT NULL,
                valore  TEXT NOT NULL,
                PRIMARY KEY (com_id, valore)
            )
        """)
    if "clienti_recapiti" not in ci:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS clienti_recapiti (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id  INTEGER NOT NULL REFERENCES clienti(id) ON DELETE CASCADE,
                tipo        TEXT NOT NULL CHECK (tipo IN ('email','telefono')),
                valore      TEXT NOT NULL,
                nota        TEXT,
                creato_da   TEXT,
                creato_at   TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                UNIQUE (cliente_id, tipo, valore)
            )
        """)
    for nome, sql in _COMUNICAZIONI_INDICI.items():
        if nome not in ci:
            conn.execute(sql)
    try:
        for chiave, valore, descr in COMUNICAZIONI_IMPOSTAZIONI:
            if not conn.execute("SELECT 1 FROM clienti_impostazioni WHERE chiave = ?", (chiave,)).fetchone():
                conn.execute("INSERT INTO clienti_impostazioni (chiave, valore, descrizione) VALUES (?, ?, ?)",
                             (chiave, valore, descr))
    except sqlite3.OperationalError:
        pass  # clienti_impostazioni non c'è ancora: i valori di ripiego stanno nel service
