# Modulo: prenotazioni — regola «misure» della vendita online automatica (2026-11-30)
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services import prenotazioni_online_auto_service as auto  # noqa: E402


class Sala:
    """Finto verificatore: in sala entrano solo le misure date."""
    def __init__(self, entrano):
        self.entrano = set(entrano)

    def verifica(self, n, ora):
        return {"entra": n in self.entrano}


class Misure(unittest.TestCase):
    def setUp(self):
        self.vende = {1, 2, 3, 4}
        auto._vende = lambda data, n: ({"20:30"} if n in self.vende else set())

    def f(self, aperta=True):
        return {"ora": "20:30", "online_aperta": aperta}

    def test_libero_solo_un_tavolo_da_due_chiude(self):
        vuole, motivo = auto._a_misure(Sala({1, 2}), "2026-11-29", self.f(), 10, 6)
        self.assertFalse(vuole)
        self.assertIn("3 e 4 persone", motivo)
        self.assertIn("[fino a 4]", motivo)

    def test_quello_che_thefork_vende_entra_resta_aperto(self):
        self.assertTrue(auto._a_misure(Sala({1, 2, 3, 4}), "2026-11-29", self.f(), 10, 6)[0])

    def test_sala_libera_non_chiede_a_thefork(self):
        auto._vende = lambda data, n: (_ for _ in ()).throw(AssertionError("non doveva chiedere"))
        self.assertTrue(auto._a_misure(Sala(range(1, 11)), "2026-11-29", self.f(), 10, 6)[0])

    def test_chiuso_riapre_solo_se_entra_tutto_fino_alla_misura_di_prima(self):
        self.assertFalse(auto._a_misure(Sala({1, 2}), "2026-11-29", self.f(False), 10, 4)[0])
        vuole, motivo = auto._a_misure(Sala({1, 2, 3, 4}), "2026-11-29", self.f(False), 10, 4)
        self.assertTrue(vuole)
        # il motivo di chi resta chiuso ricorda la misura: serve al giro dopo
        self.assertIn("[fino a 4]", auto._a_misure(Sala({1, 2}), "2026-11-29", self.f(False), 10, 4)[1])

    def test_thefork_giu_torna_la_soglia(self):
        auto._vende = lambda data, n: (_ for _ in ()).throw(RuntimeError("giù"))
        self.assertIsNone(auto._a_misure(Sala({1, 2}), "2026-11-29", self.f(), 10, 6))


if __name__ == "__main__":
    unittest.main()
