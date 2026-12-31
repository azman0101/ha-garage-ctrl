"""Tests hors ligne de fetch_videos.py."""
import json, sys, tempfile, unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fetch_videos as f


class Piste(unittest.TestCase):
    def test_auteur_avant_automatique(self):
        self.assertEqual(f.choisir_piste({"subtitles": {"live_chat": [], "en-US": []}, "automatic_captions": {"en-orig": []}}, "en"), ("en-US", "auteur"))

    def test_langue_parlee_pas_traduction(self):
        self.assertEqual(f.choisir_piste({"automatic_captions": {"en": [], "fr": [], "fr-orig": []}}, "fr"), ("fr-orig", "automatique"))

    def test_langue_de_la_source_fausse(self):
        self.assertEqual(f.choisir_piste({"language": "es", "automatic_captions": {"en": [], "es-orig": []}}, "en")[0], "es-orig")

    def test_traduction_jamais_choisie(self):
        self.assertEqual(f.choisir_piste({"automatic_captions": {"en": [], "zh-orig": [], "zh": []}}, "en"), ("zh-orig", "automatique"))
        self.assertEqual(f.choisir_piste({"automatic_captions": {"en": []}}, "en"), (None, None))

    def test_aucune(self):
        self.assertEqual(f.choisir_piste({}, "en"), (None, None))


class Texte(unittest.TestCase):
    def test_regroupe_et_horodate(self):
        e = lambda s, t: {"tStartMs": s * 1000, "segs": [{"utf8": t}]}
        self.assertEqual(f.texte({"events": [{"tStartMs": 0}, e(1, "un"), e(5, "\n"), e(6, "deux"), e(12, "trois"), e(3700, "fin")]}),
                         "[0:01] un deux\n[0:12] trois\n[1:01:40] fin\n")

    def test_vide(self):
        self.assertEqual(f.texte({"events": []}), "")


class Reprise(unittest.TestCase):
    INFO = json.dumps({"id": "x", "duration": 5, "webpage_url": "https://y", "automatic_captions": {"en-orig": []}})
    REFUS = "WARNING: Unable to download video subtitles: HTTP Error 429: Too Many Requests; trying with URL about:blank\nERROR: about"

    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        for cible, valeur in (("SORTIE", Path(t.name)), ("ATTENTES", (0,))):
            m = mock.patch.object(f, cible, valeur); m.start(); self.addCleanup(m.stop)

    def test_refus_des_sous_titres_garde_les_metadonnees(self):
        with mock.patch.object(f, "yt_dlp", side_effect=[CompletedProcess([], 0, self.INFO, ""), CompletedProcess([], 1, "", self.REFUS)]):
            etat, detail = f.recuperer("x", "en", [])
        self.assertEqual(etat, "bloque"); self.assertIn("429", detail)
        self.assertTrue((f.SORTIE / "x.json").exists()); self.assertFalse(f.terminee("x"))

    def essais(self, etats):
        videos = {i: {"language": "en", "title": i} for i in "abcdef"}
        with mock.patch.object(f, "recuperer", side_effect=lambda i, *_: (etats.get(i, "ok"), "")) as r, mock.patch("builtins.print"):
            f.recuperer_tout(videos, [], 0)
        return "".join(c.args[0] for c in r.call_args_list)

    def test_une_video_refusee_ne_bloque_pas_les_autres(self):
        self.assertEqual(self.essais({"b": "bloque"}), "abbcdef")

    def test_refus_repetes_arretent(self):
        self.assertEqual(self.essais(dict.fromkeys("abcdef", "bloque")), "aabbcc")


if __name__ == "__main__":
    unittest.main()
