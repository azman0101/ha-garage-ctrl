"""Tests hors ligne de fetch_videos.py."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fetch_videos as f


class Piste(unittest.TestCase):
    def test_auteur_avant_automatique(self):
        self.assertEqual(f.choisir_piste({"subtitles": {"live_chat": [], "en-US": []}, "automatic_captions": {"en-orig": []}}, "en"), ("en-US", "auteur"))

    def test_langue_parlee_pas_traduction(self):
        self.assertEqual(f.choisir_piste({"automatic_captions": {"en": [], "fr": [], "fr-orig": []}}, "fr"), ("fr-orig", "automatique"))

    def test_langue_de_la_source_fausse(self):
        self.assertEqual(f.choisir_piste({"language": "es", "automatic_captions": {"en": [], "es-orig": []}}, "en")[0], "es-orig")

    def test_aucune(self):
        self.assertEqual(f.choisir_piste({}, "en"), (None, None))


class Texte(unittest.TestCase):
    def test_regroupe_et_horodate(self):
        e = lambda s, t: {"tStartMs": s * 1000, "segs": [{"utf8": t}]}
        self.assertEqual(f.texte({"events": [{"tStartMs": 0}, e(1, "un"), e(5, "\n"), e(6, "deux"), e(12, "trois"), e(3700, "fin")]}),
                         "[0:01] un deux\n[0:12] trois\n[1:01:40] fin\n")

    def test_vide(self):
        self.assertEqual(f.texte({"events": []}), "")


if __name__ == "__main__":
    unittest.main()
