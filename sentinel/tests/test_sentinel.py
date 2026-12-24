import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from detector import detecter
from parser import analyser_fichier, analyser_ligne
from storage import enregistrer


class TestSentinel(unittest.TestCase):
    def test_nom_piege(self):
        ligne = ("Dec 20 02:00:00 srv sshd[1]: Failed password for invalid user "
                 "x from 10.0.0.1 port 22 ssh2 from 203.0.113.9 port 4000 ssh2")
        self.assertEqual(analyser_ligne(ligne, 2026).ip, "203.0.113.9")

    def test_exemple(self):
        alertes = detecter(analyser_fichier(RACINE / "exemples/auth.log"))
        self.assertEqual([a.regle for a in alertes],
                         ["succes_apres_echecs", "balayage_comptes", "force_brute"])
        self.assertNotIn("192.0.2.10", [a.ip for a in alertes])

    def test_pas_de_doublon(self):
        import sqlite3
        alertes = detecter(analyser_fichier(RACINE / "exemples/auth.log"))
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "t.db"
            enregistrer(base, alertes)
            enregistrer(base, alertes)
            db = sqlite3.connect(base)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM alertes").fetchone()[0], 3)
            db.close()


if __name__ == "__main__":
    unittest.main()
