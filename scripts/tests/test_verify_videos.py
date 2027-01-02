"""Tests hors ligne : python3 -m unittest discover -s scripts/tests"""
import copy, datetime as dt, io, json, sys, tempfile, unittest, urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verify_videos as vv

SOURCE = vv.charger()
V = "aaaaaaaaaaa"


def erreur_http(code):
    def f(u, delai=0):
        raise urllib.error.HTTPError(u, code, "", {}, io.BytesIO())
    return f


class Donnees(unittest.TestCase):
    def setUp(self):
        self.d = copy.deepcopy(SOURCE)
        self.actives = [i for i, v in self.d["videos"].items() if v["status"] == "active"]
        self.v = self.d["videos"][self.actives[0]]

    def refuse(self, extrait):
        err = vv.valider(self.d)
        self.assertTrue(any(extrait in e for e in err), f"« {extrait} » non détecté : {err}")

    def test_source_valide(self):
        self.assertEqual(vv.valider(self.d), [])

    def test_etape_absente(self):
        del self.d["steps"]["C2"]
        self.refuse("étape C2 absente")

    def test_video_inconnue(self):
        self.d["steps"]["S1"]["videos"].append(V)
        self.refuse("inconnue")

    def test_video_retiree_encore_utilisee(self):
        self.v.update(status="rejected", reason="essai")
        self.refuse("non active")

    def test_video_active_orpheline(self):
        self.d["videos"][V] = copy.deepcopy(self.v)
        self.refuse("dans aucune étape")

    def test_retrait_sans_raison(self):
        self.d["videos"][V] = {**self.v, "status": "rejected"}
        self.refuse("retrait sans raison")

    def test_indisponible_active(self):
        self.v["availability"] = "unavailable"
        self.refuse("active mais indisponible")

    def test_inconnu_doit_etre_explicite(self):
        del self.v["duration_s"]
        self.refuse("écrire null si inconnu")

    def test_preuve_visuelle_a_decrire(self):
        self.v.update(evidence=["full_review"], evidence_note=None)
        self.refuse("preuve non décrite")

    def test_preuve_inventee(self):
        self.v["evidence"] = ["vu"]
        self.refuse("preuve absent ou inconnu")

    def test_passage_apres_la_fin(self):
        self.v.update(duration_s=60, segments=[{"start": 50, "end": 70, "label": "x", "source": "initial_research"}])
        self.refuse("après la fin")

    def test_passage_inverse(self):
        self.v["segments"] = [{"start": 50, "end": 20, "label": "x", "source": "initial_research"}]
        self.refuse("passage incohérent")

    def test_chapitres_sans_preuve(self):
        self.v.update(evidence=["metadata"], segments=[{"start": 1, "end": 2, "label": "x", "source": "author_chapters"}])
        self.refuse("sans la preuve")

    def test_longue_sans_passage(self):
        self.v.update(duration_s=1300, segments=[])
        self.refuse("plus de 20 min")

    def test_manque_sans_requetes(self):
        e = next(e for e, s in self.d["steps"].items() if s["coverage"] != "covered")
        self.d["steps"][e]["queries"] = ["une seule"]
        self.refuse("deux requêtes")

    def test_date_future(self):
        self.v["checked_on"] = dt.date.today() + dt.timedelta(days=30)
        self.refuse("futur")


class Generation(unittest.TestCase):
    def test_depot_a_jour(self):
        self.assertEqual(vv.controler(), [])

    def test_idempotente(self):
        un = vv.generer(SOURCE)
        with tempfile.TemporaryDirectory() as t:
            for f, texte in un.items():
                (Path(t) / f).parent.mkdir(parents=True, exist_ok=True)
                (Path(t) / f).write_text(texte, "utf-8")
            self.assertEqual(vv.generer(SOURCE, Path(t)), un)

    def test_texte_hors_balises_intact(self):
        for f in {b["file"] for b in SOURCE["blocks"].values()}:
            avant = (vv.RACINE / f).read_text("utf-8")
            vide = vv.BALISE.sub(lambda m: m[1] + "ancien\n" + m[4], avant)
            apres = vv.rendre_sections(SOURCE, f, vide)
            self.assertEqual(vv.BALISE.sub("", apres), vv.BALISE.sub("", avant))
            self.assertEqual(apres, avant)

    def test_balise_manquante_refusee(self):
        f = next(iter(SOURCE["blocks"].values()))["file"]
        with self.assertRaises(ValueError):
            vv.rendre_sections(SOURCE, f, "# sans balise\n")
        texte = (vv.RACINE / f).read_text("utf-8")
        with self.assertRaises(ValueError):
            vv.rendre_sections(SOURCE, f, texte.replace(":fin -->", ":fini -->", 1))

    def test_toutes_les_videos_actives_dans_le_guide(self):
        g = vv.rendre_guide(SOURCE) + vv.rendre_guide_archive(SOURCE)
        for i, v in SOURCE["videos"].items():
            self.assertIn(i, g)

    def test_ancienne_carte_hors_du_guide(self):
        self.assertNotIn("archive-batterie", vv.rendre_guide(SOURCE))
        self.d = copy.deepcopy(SOURCE)
        self.d["priorities"] = [{"step": "S2", "label": "U1"}]
        self.assertIn("priorité S2 : étape de l'ancienne carte", vv.valider(self.d))

    def test_horodatages(self):
        self.assertEqual([vv.horodatage(x) for x in (5, 65, 3767)], ["0:05", "1:05", "1:02:47"])
        self.assertTrue(vv.url(V, 65).endswith("&t=65s"))
        self.assertNotIn("&t", vv.url(V, 0))

    def test_liens_morts(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "a.md").write_text("# Été là\n[x](b.md) [y](#absent) [z](#été-là)", "utf-8")
            self.assertEqual(len(vv.liens(Path(t), ["a.md"])), 2)

    def test_formes_de_liens_youtube(self):
        for u in ("https://youtu.be/", "https://www.youtube.com/watch?v=", "https://m.youtube.com/watch?t=3&v=", "https://www.youtube.com/shorts/"):
            self.assertEqual(vv.LIEN_YT.findall(f"[x]({u}{V})"), [V])


class Audit(unittest.TestCase):
    def sonde(self, http):
        return vv.oembed(V, http=http, attente=lambda s: None)["state"]

    def test_indisponible_et_incident_reseau_distincts(self):
        attendu = {404: "unavailable", 400: "unavailable", 401: "restricted", 403: "restricted",
                   429: "network_error", 500: "network_error", 503: "network_error"}
        for code, etat in attendu.items():
            self.assertEqual(self.sonde(erreur_http(code)), etat, code)

        def coupe(u):
            raise urllib.error.URLError("coupé")

        def lent(u):
            raise TimeoutError
        self.assertEqual(self.sonde(coupe), "network_error")
        self.assertEqual(self.sonde(lent), "network_error")
        self.assertEqual(self.sonde(lambda u: (200, b"<html>")), "network_error")

    def test_nouvel_essai(self):
        appels = []

        def http(u):
            appels.append(u)
            if len(appels) < 3:
                raise urllib.error.HTTPError(u, 429, "", {}, io.BytesIO())
            return 200, json.dumps({"title": "T", "author_name": "C"}).encode()
        self.assertEqual(vv.oembed(V, http=http, attente=lambda s: None), {"state": "available", "title": "T", "channel": "C"})

    def test_audit(self):
        d = copy.deepcopy(SOURCE)
        act = [i for i, v in d["videos"].items() if v["status"] == "active"]
        etats = {act[0]: {"state": "unavailable", "detail": "HTTP 404"}, act[1]: {"state": "network_error", "detail": "HTTP 429"},
                 act[2]: {"state": "available", "title": "Autre", "channel": d["videos"][act[2]]["channel"]}}
        bon = lambda i: {"state": "available", "title": d["videos"][i]["title"], "channel": d["videos"][i]["channel"]}
        e, r = vv.auditer(d, sonde=lambda i: etats.get(i) or bon(i), page=lambda u: (200, b""))
        self.assertEqual((len(e), len(r)), (2, 1))
        self.assertIn(act[0], e[0])
        self.assertIn("title changé", e[1])
        self.assertIn("disponibilité inconnue", r[0])

    def test_references(self):
        d = {**SOURCE, "videos": {}}
        n = len(d["references"])
        self.assertEqual([len(x) for x in vv.auditer(d, page=erreur_http(404))], [n, 0])
        self.assertEqual([len(x) for x in vv.auditer(d, page=erreur_http(403))], [0, n])

    def test_ytdlp_s_arrete_si_bloque(self):
        appels = []

        def bloque(i):
            appels.append(i)
            return {"error": "Sign in to confirm"}
        infos, reseau = vv.comparer_ytdlp(SOURCE, sonde=bloque, attente=lambda s: None)
        self.assertEqual((infos, len(appels)), ([], 3))
        self.assertIn("arrêt", reseau[-1])


if __name__ == "__main__":
    unittest.main()
