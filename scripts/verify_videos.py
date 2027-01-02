#!/usr/bin/env python3
"""Ressources vidéo : contrôle, audit réseau et génération depuis docs/training/videos.yaml.

  verify_videos.py check           contrôle hors ligne : données, guide et sections à jour, liens
  verify_videos.py generate        réécrit le guide et les sections balisées des documents
  verify_videos.py audit           interroge YouTube (oEmbed) et les références
  verify_videos.py audit --yt-dlp  ajoute durée, date et chapitres (yt-dlp installé, à lancer de chez soi)
  verify_videos.py report          bilan en Markdown

Codes de retour : 0 bon, 1 erreur à corriger, 2 audit non concluant (réseau).
"""
import argparse, datetime as dt, json, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
SOURCE = "docs/training/videos.yaml"
TRANSCRIPTIONS = "docs/training/transcripts"
GUIDE = "docs/training/GUIDE_VIDEO.md"
GUIDE_ARCHIVE = "docs/archive-batterie/GUIDE_VIDEO.md"   # étapes de la phase « archive »
ETAPES = "S1 S2 S3 S4 S5 S6 S7 S8 C1 C2 E1 E2 E3 E4 B1 B2 M1 M2 A1 A2 A3".split()
PREUVES = {"metadata": "titre et chaîne", "chapters": "chapitres", "transcript": "transcription",
           "visual_sample": "quelques images", "full_review": "visionnage complet"}
STATUTS = ("active", "replaced", "rejected")
COUVERTURES = {"covered": "couverte", "partial": "partielle", "missing": "manquante"}
DISPOS = ("available", "unavailable", "unknown")
ORIGINES = {"transcript": "transcription", "author_chapters": "chapitres de l'auteur", "auto_chapters": "chapitres automatiques de YouTube",
            "initial_research": "non confirmé"}
BALISE = re.compile(r"(<!-- videos:(?P<nom>[\w-]+):debut[^\n]*-->\n)(?P<corps>.*?)(<!-- videos:(?P=nom):fin -->)", re.S)
LIEN_YT = re.compile(r"https?://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?(?:[^\s)\]]*&)?v=|embed/|shorts/)|youtu\.be/)([\w-]{11})")


# --- Lecture et formats -------------------------------------------------------

def charger(racine=RACINE):
    return yaml.safe_load((racine / SOURCE).read_text("utf-8"))


def horodatage(s):
    h, m, s = s // 3600, s // 60 % 60, s % 60
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def url(vid, debut=None):
    return f"https://www.youtube.com/watch?v={vid}" + (f"&t={debut}s" if debut else "")


def duree(v):
    if v.get("duration_s"):
        return horodatage(v["duration_s"])
    if v.get("claimed_duration_s"):
        return f"~{max(1, round(v['claimed_duration_s'] / 60))} min"
    return "durée inconnue"


def ancre(titre):
    return re.sub(r"[^\w\- ]", "", re.sub(r"[*`]", "", titre).strip().lower()).replace(" ", "-")


# --- Contrôle hors ligne ------------------------------------------------------

def valider(d):
    """Erreurs de cohérence de la source, sans réseau."""
    err, videos, etapes, refs = [], d.get("videos") or {}, d.get("steps") or {}, d.get("references") or {}

    def date(ou, x):
        if not isinstance(x, dt.date):
            err.append(f"{ou} : date absente ou invalide ({x})")
        elif x > dt.date.today() + dt.timedelta(days=1):
            err.append(f"{ou} : date dans le futur ({x})")

    for e in ETAPES:
        if e not in etapes:
            err.append(f"étape {e} absente")
    for e, s in etapes.items():
        if e not in ETAPES:
            err.append(f"étape {e} : hors nomenclature")
        if s.get("coverage") not in COUVERTURES:
            err.append(f"étape {e} : couverture inconnue ({s.get('coverage')})")
        if not s.get("title") or s.get("phase") not in (d.get("phases") or {}):
            err.append(f"étape {e} : titre ou phase invalide")
        for v in s.get("videos") or []:
            if v not in videos:
                err.append(f"étape {e} : vidéo {v} inconnue")
            elif videos[v].get("status") != "active":
                err.append(f"étape {e} : vidéo {v} non active")
        for r in s.get("references") or []:
            if r not in refs:
                err.append(f"étape {e} : référence {r} inconnue")
        if s.get("coverage") == "missing":
            if s.get("videos"):
                err.append(f"étape {e} : manquante mais avec des vidéos")
        elif not s.get("videos"):
            err.append(f"étape {e} : couverte sans vidéo")
        if s.get("coverage") != "covered":
            if len(s.get("queries") or []) != 2:
                err.append(f"étape {e} : deux requêtes attendues")
            if not s.get("references"):
                err.append(f"étape {e} : référence officielle attendue")
            if not s.get("gap"):
                err.append(f"étape {e} : manque non décrit")

    utilisees = {v for s in etapes.values() for v in s.get("videos") or []}
    for i, v in videos.items():
        ou = f"vidéo {i}"
        if not re.fullmatch(r"[\w-]{11}", str(i)):
            err.append(f"{ou} : identifiant invalide")
        for c in ("title", "channel", "language", "summary", "limits"):
            if not v.get(c):
                err.append(f"{ou} : champ {c} vide")
        if v.get("status") not in STATUTS:
            err.append(f"{ou} : statut inconnu")
        if v.get("availability") not in DISPOS:
            err.append(f"{ou} : disponibilité inconnue")
        date(ou, v.get("checked_on"))
        for c in ("published", "duration_s"):
            if c not in v:
                err.append(f"{ou} : {c} absent (écrire null si inconnu)")
        if v.get("published") is not None:
            date(f"{ou} publication", v["published"])
        preuves = v.get("evidence") or []
        if not preuves or set(preuves) - set(PREUVES):
            err.append(f"{ou} : niveau de preuve absent ou inconnu")
        if {"visual_sample", "transcript", "full_review"} & set(preuves) and not v.get("evidence_note"):
            err.append(f"{ou} : preuve non décrite (evidence_note)")
        if v.get("status") == "active":
            if i not in utilisees:
                err.append(f"{ou} : active mais dans aucune étape")
            if v.get("availability") == "unavailable":
                err.append(f"{ou} : active mais indisponible")
        elif not v.get("reason"):
            err.append(f"{ou} : retrait sans raison")
        if v.get("status") == "replaced" and v.get("replaced_by") not in videos:
            err.append(f"{ou} : remplaçante inconnue")
        fin_max = v.get("duration_s") or v.get("claimed_duration_s")
        for s in v.get("segments") or []:
            a, b = s.get("start"), s.get("end")
            if type(a) is not int or a < 0 or (b is not None and (type(b) is not int or b <= a)):
                err.append(f"{ou} : passage incohérent ({a}–{b})")
            elif fin_max and (b or a) > fin_max:
                err.append(f"{ou} : passage après la fin ({horodatage(b or a)})")
            if s.get("source") not in ORIGINES or not s.get("label"):
                err.append(f"{ou} : passage sans origine ou sans libellé")
            elif s["source"] == "transcript" and "transcript" not in preuves:
                err.append(f"{ou} : passage issu de la transcription sans la preuve « transcript »")
            elif s["source"].endswith("_chapters") and "chapters" not in preuves:
                err.append(f"{ou} : passage issu de chapitres sans la preuve « chapters »")
        if v.get("status") == "active" and (fin_max or 0) > 1200 and not v.get("segments"):
            err.append(f"{ou} : plus de 20 min sans passage utile")

    for r, x in refs.items():
        if not str(x.get("url", "")).startswith("https://") or not x.get("title"):
            err.append(f"référence {r} : titre ou URL invalide")
        if x.get("status") not in ("verified", "unverified"):
            err.append(f"référence {r} : statut inconnu")
        date(f"référence {r}", x.get("checked_on"))
    if not d.get("priorities"):
        err.append("priorités absentes")
    for e in (l.get("step") for l in d.get("priorities") or []):
        if e not in etapes or not etapes[e].get("videos"):
            err.append(f"priorité {e} : étape sans vidéo")
        elif etapes[e].get("phase") == "archive":
            err.append(f"priorité {e} : étape de l'ancienne carte")
    for b, x in (d.get("blocks") or {}).items():
        if x.get("style") not in STYLES:
            err.append(f"section {b} : style inconnu")
        for l in x.get("rows") or []:
            if l.get("step") not in etapes:
                err.append(f"section {b} : étape {l.get('step')} inconnue")
    place = {l.get("step") for x in (d.get("blocks") or {}).values() for l in x.get("rows") or []}
    err += [f"étape {e} : dans aucune section de document" for e in ETAPES if e in etapes and e not in place]
    return err


def liens(racine, fichiers):
    """Fichiers et ancres introuvables."""
    err = []
    for f in fichiers:
        texte = re.sub(r"```.*?```", "", (racine / f).read_text("utf-8"), flags=re.S)
        for cible, a in re.findall(r"\]\((?!https?:|mailto:)([^)#\s]*)(?:#([^)\s]+))?\)", texte):
            p = (racine / f).parent / cible if cible else racine / f
            if not p.exists():
                err.append(f"{f} : lien mort {cible}")
            elif a and p.suffix == ".md":
                titres = [ancre(t) for t in re.findall(r"^#+ (.*)$", p.read_text("utf-8"), re.M)]
                if a not in titres:
                    err.append(f"{f} : ancre morte {cible}#{a}")
    return err


# --- Génération ---------------------------------------------------------------

def lien(d, i):
    v = d["videos"][i]
    s = next(iter(v.get("segments") or []), None)
    titre = v.get("short_title") or v["title"]
    titre = titre.replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")
    return f"[{titre}]({url(i, s and s['start'])}) ({v['channel'].replace('|', chr(92) + '|')}, {v['language'].upper()}, {duree(v)})"


def ligne(d, i):
    v = d["videos"][i]
    return lien(d, i) + (f" : {v['note']}" if v.get("note") else "")


def reference(d, r):
    x = d["references"][r]
    return f"[{x['title']}]({x['url']})" + ("" if x["status"] == "verified" else " (lien non vérifié)")


def contenu(d, l):
    s = d["steps"][l["step"]]
    out = [ligne(d, i) for i in s.get("videos") or []]
    if s.get("references"):
        out.append(f"À lire : {', '.join(reference(d, r) for r in s['references'])}")
    return out


def style_liste(d, b):
    out = ["**Vidéos**", ""]
    for l in b["rows"]:
        out += [f"- {x}" for x in contenu(d, l)]
    return out


def style_tableau(d, b):
    out = ["| Étape | Vidéos |", "|---|---|"]
    return out + [f"| {l['label']} | {'<br>'.join(contenu(d, l))} |" for l in b["rows"]]


def style_priorites(d, b):
    return [f"{n}. {lien(d, d['steps'][l['step']]['videos'][0])} : {l['label']}" for n, l in enumerate(b["rows"], 1)]


STYLES = {"list": style_liste, "table": style_tableau, "priorities": style_priorites}


def mention(d, b):
    """Dit au lecteur ce qui a réellement été contrôlé dans la section."""
    lignes = [d["steps"][l["step"]]["videos"] or [] for l in b["rows"]]
    ids = {i for v in lignes for i in (v[:1] if b["style"] == "priorities" else v)}
    n = {p: sum(p in d["videos"][i]["evidence"] for i in ids) for p in ("full_review", "transcript")}
    vues = f"Vues en entier : {n['full_review']} sur {len(ids)}" if n["full_review"] else "Vidéos non visionnées"
    return f"*{vues}. Transcription lue : {n['transcript']} sur {len(ids)}. Les autres passages viennent des chapitres YouTube.*"


def rendre_sections(d, nom_fichier, texte):
    """Remplace uniquement le contenu entre balises ; tout le reste est conservé."""
    attendues = {n for n, b in d["blocks"].items() if b["file"] == nom_fichier}
    trouvees = Counter(m["nom"] for m in BALISE.finditer(texte))
    if set(trouvees) != attendues or any(n > 1 for n in trouvees.values()) or \
            texte.count("<!-- videos:") != 2 * len(attendues):
        raise ValueError(f"{nom_fichier} : balises attendues {sorted(attendues)}, trouvées {sorted(trouvees.elements())}")

    def f(m):
        b = d["blocks"][m["nom"]]
        return m[1] + "\n" + "\n".join(STYLES[b["style"]](d, b)) + f"\n\n{mention(d, b)}\n\n" + m[4]
    return BALISE.sub(f, texte)


def fiches(d, phase):
    """Fiches détaillées des étapes d'une phase."""
    v, etapes, o = d["videos"], d["steps"], []
    for e in [x for x in ETAPES if etapes[x]["phase"] == phase]:
        s = etapes[e]
        o += [f"### {e} – {s['title']}", "", f"Couverture : **{COUVERTURES[s['coverage']]}**. Dans le projet : [{s['doc']['label']}]({s['doc']['path']}).", ""]
        if s.get("warning"):
            o += [f"**Attention :** {s['warning']}", ""]
        for i in s.get("videos") or []:
            x = v[i]
            o += [f"- **{lien(d, i)}**", f"  - {x['summary']}", f"  - Limites : {x['limits']}"]
            for g in x.get("segments") or []:
                fin = f"–{horodatage(g['end'])}" if g.get("end") else ""
                o.append(f"  - Passage : [{horodatage(g['start'])}{fin}]({url(i, g['start'])}) {g['label']} ({ORIGINES[g['source']]})")
            pub = x["published"].isoformat() if x["published"] else "date inconnue"
            o.append(f"  - Contrôlé : {', '.join(PREUVES[k] for k in x['evidence'])}. Publiée : {pub}.")
        if s.get("videos"):
            o.append("")
        if s.get("gap"):
            o += [f"**Manque :** {s['gap']}", ""]
        if s.get("references"):
            o += ["À lire : " + ", ".join(reference(d, r) for r in s["references"]) + ".", ""]
        if s.get("queries"):
            o += ["À chercher sur YouTube : " + ", ".join(f"`{q}`" for q in s["queries"]) + ".", ""]
    return o


def rendre_guide_archive(d):
    return "\n".join(["# Guide vidéo de l'ancienne carte", "", "> **Carte sur batterie, à ne pas commander.** Carte suivie : [guide vidéo de la Rev D](../training/GUIDE_VIDEO.md).", "",
                      f"<!-- Fichier généré depuis {SOURCE} : python3 scripts/verify_videos.py generate -->", "", *fiches(d, "archive")])


def rendre_guide(d):
    v = d["videos"]
    o = ["# Guide vidéo", "", f"<!-- Fichier généré depuis videos.yaml : python3 {Path('scripts/verify_videos.py')} generate -->", "",
         "Vidéos d'apprentissage, classées par phase du projet. **En cas de différence, suivre la documentation du projet.**", "",
         "## À regarder d'abord", ""]
    b = {"rows": d["priorities"], "style": "priorities"}
    o += style_priorites(d, b) + ["", mention(d, b), "", "## Lire les fiches", "",
          "**Aucune vidéo n'a été visionnée en entier.**" if not any("full_review" in x["evidence"] for x in v.values())
          else "Les vidéos visionnées en entier portent la mention « visionnage complet ».", "",
          "- **Contrôlé** : ce qui a servi à vérifier la vidéo. « Quelques images » : images fixes extraites par YouTube, le plus souvent trois.",
          "- **~10 min** : durée annoncée, non confirmée. **9:47** : durée confirmée.",
          "- **Passage non confirmé** : repère issu de la recherche initiale, à ajuster.", ""]
    for p, titre in d["phases"].items():
        if p != "archive":
            o += [f"## {titre}", ""] + fiches(d, p)
    retirees = [(i, x) for i, x in v.items() if x["status"] != "active"]
    if retirees:
        o += ["## Vidéos écartées", "", "| Vidéo | Raison | Remplacée par |", "|---|---|---|"]
        for i, x in retirees:
            r = x.get("replaced_by")
            o.append(f"| {lien(d, i)} | {x['reason']} | {lien(d, r) if r else '—'} |")
        o.append("")
    o += ["## Maintenance", "", f"Modifier `{SOURCE}`, puis :", "", "```bash", "pip install pyyaml==6.0.3",
          "python3 scripts/verify_videos.py generate", "python3 scripts/verify_videos.py check",
          "python3 scripts/verify_videos.py audit            # YouTube répond-il toujours ?",
          "python3 scripts/verify_videos.py audit --yt-dlp   # durées et chapitres, depuis chez soi", "```", ""]
    return "\n".join(o)


def generer(d, racine=RACINE):
    """Contenu attendu de chaque fichier généré."""
    out = {GUIDE: rendre_guide(d), GUIDE_ARCHIVE: rendre_guide_archive(d)}
    for f in dict.fromkeys(b["file"] for b in d["blocks"].values()):
        out[f] = rendre_sections(d, f, (racine / f).read_text("utf-8"))
    return out


def controler(racine=RACINE):
    d = charger(racine)
    err = valider(d)
    for i, v in d["videos"].items():
        if "transcript" in v["evidence"] and not (racine / TRANSCRIPTIONS / f"{i}.txt").exists():
            err.append(f"vidéo {i} : transcription annoncée mais absente de {TRANSCRIPTIONS}")
    if err:
        return err
    try:
        attendu = generer(d, racine)
    except ValueError as e:
        return [str(e)]
    for f, texte in attendu.items():
        p = racine / f
        if not p.exists() or p.read_text("utf-8") != texte:
            err.append(f"{f} : pas à jour, lancer « generate »")
    if err:
        return err
    suivis = [p for p in racine.rglob("*.md") if not any(x.startswith(".") or x == "node_modules" for x in p.relative_to(racine).parts)]
    err += liens(racine, [str(p.relative_to(racine)) for p in suivis])
    for p in suivis:   # une vidéo ajoutée à la main échapperait à la maintenance
        f, texte = str(p.relative_to(racine)), p.read_text("utf-8")
        hors = BALISE.sub("", texte) if f not in (GUIDE, GUIDE_ARCHIVE) else ""
        err += [f"{f} : vidéo {i} hors section générée" for i in sorted(set(LIEN_YT.findall(hors)))]
    return err


# --- Audit réseau -------------------------------------------------------------

def http(u, delai=20):
    r = urllib.request.Request(u, headers={"User-Agent": "verify-videos/1.0", "Accept-Language": "en"})
    with urllib.request.urlopen(r, timeout=delai) as x:
        return x.status, x.read(2_000_000)


def classer(code):
    """Une réponse claire de YouTube, ou un incident qui ne prouve rien."""
    if code in (400, 404, 410):
        return "unavailable"
    if code in (401, 403):
        return "restricted"       # privée, ou intégration interdite : à vérifier à la main
    return "network_error"        # 429, 5xx, etc.


def oembed(vid, http=http, attente=time.sleep):
    u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url(vid), safe="")
    for essai in range(3):
        try:
            j = json.loads(http(u)[1])
            return {"state": "available", "title": j["title"], "channel": j["author_name"]}
        except urllib.error.HTTPError as e:
            etat, detail = classer(e.code), f"HTTP {e.code}"
        except (OSError, ValueError, KeyError) as e:
            etat, detail = "network_error", type(e).__name__
        if etat != "network_error":
            break
        if essai < 2:
            attente(5 * (essai + 1))
    return {"state": etat, "detail": detail}


def ytdlp(vid):
    try:
        r = subprocess.run(["yt-dlp", "--skip-download", "--no-warnings", "-J", "--", url(vid)], capture_output=True, text=True, timeout=90)
        if r.returncode:
            return {"error": (r.stderr.strip().splitlines() or ["échec"])[-1][:200]}
        j = json.loads(r.stdout)
        return {"duration_s": j.get("duration"), "published": j.get("upload_date"), "language": j.get("language"),
                "chapters": [(int(c["start_time"]), c["title"]) for c in j.get("chapters") or []]}
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        return {"error": type(e).__name__}


def auditer(d, sonde=oembed, page=http):
    """(écarts à corriger, incidents réseau)"""
    ecarts, reseau = [], []
    actives = [i for i, v in d["videos"].items() if v["status"] == "active"]
    with ThreadPoolExecutor(4) as t:
        for i, r in zip(actives, t.map(sonde, actives)):
            v = d["videos"][i]
            if r["state"] == "network_error":
                reseau.append(f"{i} : {r['detail']}, disponibilité inconnue")
            elif r["state"] != "available":
                ecarts.append(f"{i} : {'indisponible' if r['state'] == 'unavailable' else 'accès restreint'} ({r['detail']}) – {v['title']}")
            else:
                for c in ("title", "channel"):
                    if r[c] != v[c]:
                        ecarts.append(f"{i} : {c} changé, « {v[c]} » → « {r[c]} »")

        def ref(x):
            try:
                page(x["url"])
            except urllib.error.HTTPError as e:
                return ("ecart" if e.code in (404, 410) else "reseau", f"HTTP {e.code}")
            except (OSError, ValueError) as e:
                return ("reseau", type(e).__name__)
        for n, r in zip(d["references"], t.map(ref, d["references"].values())):
            if r:
                (ecarts if r[0] == "ecart" else reseau).append(f"référence {n} : {r[1]} – {d['references'][n]['url']}")
    return ecarts, reseau


def comparer_ytdlp(d, sonde=ytdlp, attente=time.sleep):
    """Propositions à reporter dans la source ; n'écrit rien."""
    infos, reseau, echecs = [], [], 0
    for i, v in d["videos"].items():
        if v["status"] != "active":
            continue
        r = sonde(i)
        if "error" in r:
            reseau.append(f"{i} : yt-dlp, {r['error']}")
            echecs += 1
            if echecs == 3:
                reseau.append("arrêt après trois échecs de suite : YouTube limite sans doute cet accès")
                break
            continue
        echecs = 0
        if r["duration_s"] and r["duration_s"] != v["duration_s"]:
            infos.append(f"{i} : duration_s: {r['duration_s']} (source : {v['duration_s']}, annoncée : {v.get('claimed_duration_s')})")
        jour = v["published"].strftime("%Y%m%d") if v["published"] else None
        if r["published"] and r["published"] != jour:
            infos.append(f"{i} : published: {r['published']} (source : {jour})")
        if r["chapters"] and "chapters" not in v["evidence"]:
            infos.append(f"{i} : chapitres : " + " ; ".join(f"{horodatage(a)} {t}" for a, t in r["chapters"]))
        attente(5)
    return infos, reseau


def bilan(d):
    v = d["videos"]
    act = {i: x for i, x in v.items() if x["status"] == "active"}
    n = Counter(k for x in act.values() for k in x["evidence"])
    c = Counter(s["coverage"] for s in d["steps"].values())
    o = ["| Bilan | Nombre |", "|---|---:|", f"| Vidéos actives | {len(act)} |"]
    o += [f"| Contrôlées par : {t} | {n[k]} |" for k, t in PREUVES.items()]
    o += [f"| Durée confirmée | {sum(bool(x['duration_s']) for x in act.values())} |",
          f"| Date de publication confirmée | {sum(bool(x['published']) for x in act.values())} |",
          f"| Remplacées | {sum(x['status'] == 'replaced' for x in v.values())} |",
          f"| Écartées | {sum(x['status'] == 'rejected' for x in v.values())} |"]
    o += [f"| Étapes : {t} | {c[k]} |" for k, t in COUVERTURES.items()]
    return "\n".join(o)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("commande", choices=["check", "generate", "audit", "report"])
    a.add_argument("--yt-dlp", action="store_true", help="avec audit : durée, date et chapitres")
    o = a.parse_args(argv)
    if o.commande == "check":
        err = controler()
        print("\n".join(err) if err else "vidéos : données, sections et liens corrects")
        return bool(err)
    d = charger()
    err = valider(d)
    if err:
        print("\n".join(err))
        return 1
    if o.commande == "report":
        print(bilan(d))
    elif o.commande == "generate":
        for f, texte in generer(d).items():
            p = RACINE / f
            if not p.exists() or p.read_text("utf-8") != texte:
                p.write_text(texte, "utf-8")
                print("écrit :", f)
    else:
        ecarts, reseau = auditer(d)
        infos = []
        if o.yt_dlp:
            infos, r = comparer_ytdlp(d)
            reseau += r
        for titre, l in (("À corriger", ecarts), ("À reporter dans la source", infos), ("Non concluant (réseau)", reseau)):
            print(f"{titre} : {len(l)}", *[f"  - {x}" for x in l], sep="\n")
        return 1 if ecarts else 2 if reseau else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
