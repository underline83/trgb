# @version: v1.3 (2026-11-24) — tabella notifiche_push_regole (quali tipi diventano push); v1.2 (2026-11-24) — tabelle notifiche_dispositivi e notifiche_push_config (push sui dispositivi); v1.1-wal-protected
# -*- coding: utf-8 -*-
"""
Database Notifiche — TRGB Gestionale (mattone M.A)

Contiene:
- Tabella notifiche (notifiche automatiche dal sistema + broadcast admin)
- Tabella notifiche_lettura (tracciamento lettura per utente)
- Tabella comunicazioni (bacheca ordini di servizio admin → staff)
  + righe tipo='nota_servizio' usate dalla Lavagna (Home)
- Tabelle notifiche_dispositivi e notifiche_push_config (push sui dispositivi, notifiche_push.py)

DB separato: app/data/notifiche.sqlite3
"""

import sqlite3

from app.utils.locale_data import locale_data_path

# R6.5 — path tenant-aware. Modulo: platform/M.A notifiche.
DB_PATH = locale_data_path("notifiche.sqlite3")

# Tipi di notifica che nascono con la push accesa (decisione di Marco, 24/11/2026:
# «ok proviamole»). Tutto il resto nasce spento e si accende da Impostazioni › Notifiche.
PUSH_ACCESE_DI_PARTENZA = (
    "giro",                        # riepilogo del giro mail + WhatsApp (strumento notifica_crea)
    "preventivo_risposta",         # un cliente ha risposto a un preventivo
    "prenotazione_lista_attesa",   # si è liberato un posto per chi è in lista d'attesa
    "evento_confermato",           # evento confermato: sala e cucina
    "prenotazione_senza_posto",    # arrivata da TheFork/sito e in sala non entra (2026-12-05, dopo l'overbooking del 6/12)
)


def get_notifiche_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    # Fix 1.11 (sessione 51) — WAL + synchronous NORMAL per prevenire corruzioni
    # dello sqlite_master sotto SIGTERM mid-write (incidenti 2026-04-20).
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA busy_timeout=30000")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_notifiche_db() -> None:
    """
    Inizializza il DB notifiche.
    Crea le tabelle con IF NOT EXISTS per sicurezza.
    """
    conn = get_notifiche_conn()
    cur = conn.cursor()

    # ── TABELLA NOTIFICHE ──
    # Notifiche automatiche generate dal sistema (preventivo confermato, scadenza, ecc.)
    # Ogni notifica ha un tipo (modulo sorgente), un link per navigare al contesto,
    # e puo' essere destinata a un utente specifico o a un ruolo intero.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifiche (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,

            -- Destinatario: uno dei due (o entrambi)
            dest_username   TEXT,
            dest_ruolo      TEXT,

            -- Contenuto
            tipo            TEXT NOT NULL DEFAULT 'sistema',
            titolo          TEXT NOT NULL,
            messaggio       TEXT,
            link            TEXT,
            icona           TEXT,
            urgenza         TEXT NOT NULL DEFAULT 'normale',

            -- Sorgente (modulo che ha generato la notifica)
            modulo          TEXT,
            entity_id       INTEGER,

            -- Meta
            created_at      TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            scadenza        TEXT
        )
    """)

    # ── TABELLA LETTURA ──
    # Traccia quale utente ha letto quale notifica
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifiche_lettura (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            notifica_id     INTEGER NOT NULL,
            username        TEXT NOT NULL,
            letta_at        TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (notifica_id) REFERENCES notifiche(id) ON DELETE CASCADE,
            UNIQUE(notifica_id, username)
        )
    """)

    # ── TABELLA COMUNICAZIONI (Bacheca staff — 9.2) ──
    # Messaggi broadcast da admin/superadmin verso lo staff.
    # Monodirezionale: admin scrive, staff legge.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS comunicazioni (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,

            -- Chi scrive
            autore          TEXT NOT NULL,

            -- Contenuto
            titolo          TEXT NOT NULL,
            messaggio       TEXT NOT NULL,
            urgenza         TEXT NOT NULL DEFAULT 'normale',

            -- Destinatari (ruolo o 'tutti')
            dest_ruolo      TEXT NOT NULL DEFAULT 'tutti',

            -- Validita'
            attiva          INTEGER NOT NULL DEFAULT 1,
            scadenza        TEXT,

            -- Meta
            created_at      TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            updated_at      TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # ── TABELLA LETTURA COMUNICAZIONI ──
    cur.execute("""
        CREATE TABLE IF NOT EXISTS comunicazioni_lettura (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            comunicazione_id INTEGER NOT NULL,
            username        TEXT NOT NULL,
            letta_at        TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (comunicazione_id) REFERENCES comunicazioni(id) ON DELETE CASCADE,
            UNIQUE(comunicazione_id, username)
        )
    """)

    # ── TABELLA CONFIG ALERT ENGINE (M.F) ──
    # Configurazione per ogni checker dell'alert engine.
    # Una riga per checker (es. 'fatture_scadenza', 'dipendenti_scadenze', 'vini_sottoscorta').
    cur.execute("""
        CREATE TABLE IF NOT EXISTS alert_config (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            checker         TEXT NOT NULL UNIQUE,

            -- On/off
            attivo          INTEGER NOT NULL DEFAULT 1,

            -- Soglie (interpretazione specifica per checker)
            soglia_giorni   INTEGER NOT NULL DEFAULT 7,
            antidup_ore     INTEGER NOT NULL DEFAULT 24,

            -- Destinatari
            dest_ruolo      TEXT DEFAULT 'admin',
            dest_username   TEXT,

            -- Canali abilitati
            canale_app      INTEGER NOT NULL DEFAULT 1,
            canale_wa       INTEGER NOT NULL DEFAULT 0,
            canale_email    INTEGER NOT NULL DEFAULT 0,

            -- Meta
            updated_at      TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # Seed defaults per i checker registrati
    # G.2 (2026-05-09): aggiunti i 3 livelli scadenze pagamenti CG (imminenti/avvicinamento/pianificazione).
    for checker, soglia, antidup, label in [
        ("fatture_scadenza", 7, 12, "Fatture in scadenza"),
        ("dipendenti_scadenze", 30, 24, "Documenti dipendenti"),
        ("vini_sottoscorta", 0, 24, "Vini sotto scorta"),
        ("cg_scadenze_imminenti", 7, 12, "Pagamenti urgenti (≤7gg)"),
        ("cg_scadenze_avvicinamento", 15, 24, "Pagamenti in avvicinamento (≤15gg)"),
        ("cg_scadenze_pianificazione", 30, 48, "Pagamenti in pianificazione (≤30gg)"),
        # Modulo pratiche (2026-10-08): preavviso di 3 giorni sul termine.
        ("pratiche_termini", 3, 24, "Pratiche: termini e ferme"),
    ]:
        cur.execute("""
            INSERT OR IGNORE INTO alert_config (checker, soglia_giorni, antidup_ore)
            VALUES (?, ?, ?)
        """, (checker, soglia, antidup))

    # ── SOFT-MIGRATION: campi Lavagna (nota di servizio) ──
    # La tabella comunicazioni ospita due tipi di riga:
    #   tipo = 'bacheca'       → comunicazione classica (pagina /comunicazioni)
    #   tipo = 'nota_servizio' → riga volante della Lavagna, vive un solo turno
    # ADD COLUMN idempotente: la tabella esiste gia' in produzione, non si
    # tocca nessuna migrazione gia' girata (vedi docs — schema drift).
    for _col, _ddl in (
        ("tipo",             "ALTER TABLE comunicazioni ADD COLUMN tipo TEXT NOT NULL DEFAULT 'bacheca'"),
        ("data_riferimento", "ALTER TABLE comunicazioni ADD COLUMN data_riferimento TEXT"),
        ("turno",            "ALTER TABLE comunicazioni ADD COLUMN turno TEXT"),
    ):
        try:
            cur.execute(_ddl)
        except sqlite3.OperationalError as _e:
            if "duplicate column" not in str(_e).lower():
                raise

    # ── PUSH SUI DISPOSITIVI (M.A, 2026-11-24 — app/services/notifiche_push.py) ──
    # Un dispositivo di un utente che ha attivato le notifiche. `canale` = come ci si arriva:
    # 'webpush' oggi (PWA), 'apns' quando ci sarà l'app nativa; `indirizzo` = endpoint web
    # push o token dell'app. p256dh/auth servono solo al canale webpush.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifiche_dispositivi (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            username        TEXT NOT NULL,
            canale          TEXT NOT NULL DEFAULT 'webpush',
            indirizzo       TEXT NOT NULL UNIQUE,
            p256dh          TEXT,
            auth            TEXT,
            nome            TEXT,
            user_agent      TEXT,
            attivo          INTEGER NOT NULL DEFAULT 1,
            errori_di_fila  INTEGER NOT NULL DEFAULT 0,
            ultimo_ok       TEXT,
            ultimo_errore   TEXT,
            creato_il       TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            visto_il        TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)
    # Chiave/valore: chiavi VAPID del locale (cifrate) e i valori che si possono cambiare
    # (ttl_ore, errori_max: i predefiniti stanno in notifiche_push.PREDEFINITI).
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifiche_push_config (
            chiave          TEXT PRIMARY KEY,
            valore          TEXT NOT NULL,
            aggiornato_il   TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifiche_dispositivi_user ON notifiche_dispositivi(username)")
    # Quali tipi di notifica diventano push (fase 2, 2026-11-24). Un tipo senza riga non
    # suona. I tipi accesi di partenza li mette notifiche_push.semina_regole (INSERT OR
    # IGNORE: una scelta fatta da Impostazioni non viene mai riscritta).
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifiche_push_regole (
            tipo            TEXT PRIMARY KEY,
            push            INTEGER NOT NULL DEFAULT 0,
            aggiornato_il   TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            aggiornato_da   TEXT
        )
    """)

    # ── INDICI ──
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifiche_dest_username ON notifiche(dest_username)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifiche_dest_ruolo ON notifiche(dest_ruolo)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifiche_created ON notifiche(created_at DESC)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifiche_tipo ON notifiche(tipo)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifiche_lettura_user ON notifiche_lettura(username)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_comunicazioni_attiva ON comunicazioni(attiva)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_comunicazioni_lettura_user ON comunicazioni_lettura(username)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_comunicazioni_nota ON comunicazioni(tipo, data_riferimento, turno)")

    # ── TRIGGER updated_at ──
    cur.execute("""
        CREATE TRIGGER IF NOT EXISTS trg_comunicazioni_updated
        AFTER UPDATE ON comunicazioni
        FOR EACH ROW
        BEGIN
            UPDATE comunicazioni SET updated_at = datetime('now','localtime') WHERE id = NEW.id;
        END
    """)

    for _tipo in PUSH_ACCESE_DI_PARTENZA:
        cur.execute("INSERT OR IGNORE INTO notifiche_push_regole (tipo, push, aggiornato_da) VALUES (?, 1, 'predefinito')",
                    (_tipo,))

    conn.commit()
    conn.close()
