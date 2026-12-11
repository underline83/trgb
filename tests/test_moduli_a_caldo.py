# -*- coding: utf-8 -*-
"""
Moduli a caldo — il «portiere» di app/platform/module_loader.py v1.1 (2026-12-09).

Si lancia con pytest oppure da solo:  python3 tests/test_moduli_a_caldo.py
Non tocca il repo: costruisce una radice finta in una cartella temporanea.
"""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi import APIRouter, FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.platform import module_loader  # noqa: E402


def _radice(moduli):
    root = Path(tempfile.mkdtemp(prefix="trgb_portiere_"))
    for mid, routers in (("vini", ["vini_router"]), ("cassa", ["cassa_router"]), ("platform", ["auth_router"])):
        d = root / "core" / "moduli" / mid
        d.mkdir(parents=True)
        (d / "module.json").write_text(json.dumps({"id": mid, "router_files": routers}), encoding="utf-8")
    (root / "locali" / "prova").mkdir(parents=True)
    _scrivi(root, moduli)
    return root


def _scrivi(root, moduli, grezzo=None):
    f = root / "locali" / "prova" / "moduli_attivi.json"
    f.write_text(grezzo if grezzo is not None else json.dumps({"moduli": moduli}), encoding="utf-8")
    # data del file sempre diversa, anche se la misura resta uguale
    t = time.time_ns() + _scrivi.giro * 1_000_000
    _scrivi.giro += 1
    os.utime(f, ns=(t, t))


_scrivi.giro = 1


def _app(root, modo):
    os.environ["TRGB_LOCALE"] = "prova"
    os.environ["TRGB_MODULI_PORTIERE"] = modo
    module_loader._REPO_ROOT = root
    module_loader.reset_cache()
    app = FastAPI()
    for nome in ("vini_router", "cassa_router", "auth_router", "senza_modulo_router"):
        r = APIRouter()

        @r.get(f"/{nome}")
        def _ok(nome=nome):
            return {"ok": nome}

        if module_loader.router_da_montare(nome):
            app.include_router(r, dependencies=module_loader.dipendenze_per(nome))
    return TestClient(app)


def test_blocca_spegne_e_riaccende_senza_riavvio():
    root = _radice(["vini"])
    c = _app(root, "blocca")
    assert c.get("/vini_router").status_code == 200
    r = c.get("/cassa_router")
    assert r.status_code == 404
    assert r.json()["detail"] == {"codice": "modulo_non_attivo", "modulo": "cassa"}
    _scrivi(root, ["vini", "cassa"])            # accendo cassa a caldo
    assert c.get("/cassa_router").status_code == 200
    _scrivi(root, ["cassa"])                    # spengo vini a caldo
    assert c.get("/vini_router").status_code == 404
    assert c.get("/cassa_router").status_code == 200


def test_platform_e_router_non_classificati_passano_sempre():
    c = _app(_radice([]), "blocca")
    assert c.get("/auth_router").status_code == 200
    assert c.get("/senza_modulo_router").status_code == 200
    assert c.get("/vini_router").status_code == 404


def test_registra_non_blocca_e_conta():
    root = _radice(["*"])
    c = _app(root, "registra")
    assert c.get("/vini_router").status_code == 200
    assert module_loader.get_portiere_info() == {"modo": "registra", "avrebbe_bloccato": {}}
    _scrivi(root, ["cassa"])                    # spengo vini: in «registra» passa lo stesso
    assert c.get("/vini_router").status_code == 200
    assert c.get("/vini_router").status_code == 200
    visto = module_loader.get_portiere_info()["avrebbe_bloccato"]
    assert visto == {"vini": {"volte": 2, "ultimo": "GET /vini_router"}}


def test_registra_monta_come_prima():
    c = _app(_radice(["vini"]), "registra")      # cassa spenta all'avvio → non montata, come la v1.0
    assert c.get("/vini_router").status_code == 200
    assert c.get("/cassa_router").status_code == 404
    assert module_loader.get_portiere_info()["avrebbe_bloccato"] == {}


def test_off_e_come_la_v1():
    root = _radice(["vini"])
    c = _app(root, "off")
    assert module_loader.dipendenze_per("vini_router") == []
    _scrivi(root, [])                            # spengo vini: senza portiere resta montato fino al riavvio
    assert c.get("/vini_router").status_code == 200


def test_asterisco_tutto_attivo():
    c = _app(_radice(["*"]), "blocca")
    assert c.get("/vini_router").status_code == 200
    assert c.get("/cassa_router").status_code == 200


def test_file_rotto_a_caldo_tiene_l_elenco_di_prima():
    root = _radice(["vini"])
    c = _app(root, "blocca")
    assert c.get("/cassa_router").status_code == 404
    _scrivi(root, None, grezzo='{"moduli": ["vi')     # file scritto a metà
    assert c.get("/cassa_router").status_code == 404   # NON diventa «tutto attivo»
    assert c.get("/vini_router").status_code == 200
    _scrivi(root, ["cassa"])                            # file di nuovo buono
    assert c.get("/cassa_router").status_code == 200
    assert c.get("/vini_router").status_code == 404


def test_file_rotto_all_avvio_default_tutto_attivo():
    root = _radice(["vini"])
    _scrivi(root, None, grezzo="non è json")
    c = _app(root, "blocca")
    assert c.get("/cassa_router").status_code == 200


def test_lavoro_fermo_segue_il_file_senza_riavvio():
    root = _radice(["vini"])
    _app(root, "registra")
    os.environ["TRGB_MODULI_PAUSA_SPENTO"] = "0"       # nelle prove non si aspetta
    assert module_loader.lavoro_fermo("vini_router") is False
    assert module_loader.lavoro_fermo("cassa_router") is True
    assert module_loader.lavoro_fermo("auth_router") is False          # platform: mai fermo
    assert module_loader.lavoro_fermo("senza_modulo_router") is False  # non classificato: mai fermo
    _scrivi(root, ["cassa"])
    assert module_loader.lavoro_fermo("vini_router") is True
    assert module_loader.lavoro_fermo("cassa_router") is False


def test_lavoro_fermo_aspetta_la_pausa():
    root = _radice([])
    _app(root, "registra")
    os.environ["TRGB_MODULI_PAUSA_SPENTO"] = "0.2"
    t0 = time.monotonic()
    assert module_loader.lavoro_fermo("vini_router") is True
    assert time.monotonic() - t0 >= 0.19
    os.environ["TRGB_MODULI_PAUSA_SPENTO"] = "0"


def test_modo_sconosciuto_vale_registra():
    os.environ["TRGB_MODULI_PORTIERE"] = "boh"
    assert module_loader.modo_portiere() == "registra"


if __name__ == "__main__":
    prove = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for p in prove:
        p()
        print("ok  ", p.__name__)
    print(f"{len(prove)} prove passate")
