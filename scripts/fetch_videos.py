#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["yt-dlp[default]", "pyyaml"]
# ///
"""Récupère métadonnées et transcriptions des vidéos du guide, puis commit et push.

  uv run scripts/fetch_videos.py
  uv run scripts/fetch_videos.py --cookies-from-browser firefox   # si YouTube bloque

Sans uv : pip install "yt-dlp[default]" pyyaml, puis python3 scripts/fetch_videos.py
Relancer reprend là où le script s'est arrêté. Les cookies ne sont ni copiés ni commités.
"""
import argparse, json, subprocess, sys, tempfile, time
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "docs/training/videos.yaml"
SORTIE = RACINE / "docs/training/transcripts"
BRANCHE = "docs/videos-apprentissage"
CHAMPS = ("id", "title", "channel", "duration", "upload_date", "language", "availability", "chapters", "description")
BLOCAGE = ("not a bot", "Sign in to confirm", "HTTP Error 429", "Too Many Requests")


def git(*a, capture=False):
    r = subprocess.run(["git", "-C", str(RACINE), *a], check=True, text=True, stdout=subprocess.PIPE if capture else None)
    return r.stdout.strip() if capture else None


def yt_dlp(args, cookies):
    return subprocess.run([sys.executable, "-m", "yt_dlp", "--ignore-config", "--skip-download", "--no-playlist",
                           "--ignore-no-formats-error", *cookies, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def choisir_piste(info, langue):
    """Sous-titres de l'auteur d'abord, sinon automatiques, dans la langue parlée (jamais une traduction)."""
    manuels = [k for k in info.get("subtitles") or {} if k != "live_chat"]
    autos = list(info.get("automatic_captions") or {})
    for code in dict.fromkeys(x.split("-")[0] for x in (info.get("language"), langue) if x):
        for k in manuels:
            if k.split("-")[0] == code:
                return k, "auteur"
        for k in (f"{code}-orig", code):
            if k in autos:
                return k, "automatique"
    return next(((k, "automatique") for k in autos if k.endswith("-orig")), (None, None))


def horodatage(s):
    h, m, s = s // 3600, s // 60 % 60, s % 60
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def texte(json3, pas=10):
    """Une ligne « [m:ss] texte » toutes les 10 s environ."""
    lignes, debut, mots = [], None, []
    for e in json3.get("events", []):
        t = "".join(x.get("utf8", "") for x in e.get("segs") or []).replace("\n", " ").strip()
        if not t:
            continue
        s = e.get("tStartMs", 0) // 1000
        if debut is not None and s - debut >= pas:
            lignes.append(f"[{horodatage(debut)}] {' '.join(mots)}")
            debut, mots = None, []
        debut = s if debut is None else debut
        mots.append(t)
    if mots:
        lignes.append(f"[{horodatage(debut)}] {' '.join(mots)}")
    return "\n".join(lignes) + "\n" if lignes else ""


def recuperer(i, langue, cookies):
    """Écrit ID.json et ID.txt. Renvoie (état, détail) ; état : ok, sans, bloque, erreur."""
    def echec(r):
        lignes = [x for x in r.stderr.splitlines() if x.startswith("ERROR") or "429" in x] or r.stderr.splitlines() or ["erreur inconnue"]
        return ("bloque" if any(b in r.stderr for b in BLOCAGE) else "erreur"), lignes[-1][:200]

    r = yt_dlp(["-J", f"https://www.youtube.com/watch?v={i}"], cookies)
    try:
        info = json.loads(r.stdout)
    except ValueError:
        info = None
    if r.returncode or not info or not info.get("duration"):
        return echec(r)
    piste, origine = choisir_piste(info, langue)
    # yt-dlp peut réduire un blocage à un avertissement : ne pas conclure « aucun sous-titre ».
    if not piste and any(b in r.stderr for b in (*BLOCAGE, "missing subtitles")):
        return echec(r)
    contenu = ""
    if piste:
        with tempfile.TemporaryDirectory() as tmp:
            brut = Path(tmp) / "info.json"
            brut.write_text(r.stdout, encoding="utf-8")
            r = yt_dlp(["--load-info-json", str(brut), "--write-subs" if origine == "auteur" else "--write-auto-subs",
                        "--sub-langs", piste, "--sub-format", "json3", "-o", f"{tmp}/sub.%(ext)s"], cookies)
            f = next(Path(tmp).glob("sub.*.json3"), None)
            if r.returncode or not f:
                return echec(r)
            contenu = texte(json.loads(f.read_text(encoding="utf-8")))
            if not contenu:
                return "erreur", "sous-titres vides"
    # Champs choisis un par un : la réponse brute contient des liens signés avec l'adresse IP.
    meta = {k: info.get(k) for k in CHAMPS}
    meta["transcript"] = {"track": piste, "source": origine} if piste else None
    meta["fetched_on"] = time.strftime("%Y-%m-%d")
    if contenu:
        (SORTIE / f"{i}.txt").write_text(contenu, encoding="utf-8")
    (SORTIE / f"{i}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return ("ok", f"{piste}, {origine}") if piste else ("sans", "aucun sous-titre")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    c = p.add_mutually_exclusive_group()
    c.add_argument("--cookies-from-browser", metavar="NAVIGATEUR", help="firefox, chrome, edge, safari…")
    c.add_argument("--cookies", metavar="FICHIER", help="fichier cookies.txt")
    p.add_argument("--pause", type=float, default=5, help="secondes entre deux vidéos (5)")
    p.add_argument("--no-push", action="store_true", help="ni commit ni push")
    a = p.parse_args()
    sys.stdout.reconfigure(errors="replace")
    cookies = (["--cookies-from-browser", a.cookies_from_browser] if a.cookies_from_browser else
               ["--cookies", str(Path(a.cookies).expanduser().resolve())] if a.cookies else [])

    if not a.no_push:
        if git("branch", "--show-current", capture=True) != BRANCHE:
            sys.exit(f"Se placer d'abord sur la branche de la PR 16 : git switch {BRANCHE}")
        git("pull", "--ff-only", "origin", BRANCHE)

    videos = {i: v for i, v in yaml.safe_load(SOURCE.read_text(encoding="utf-8"))["videos"].items() if v["status"] == "active"}
    SORTIE.mkdir(exist_ok=True)
    bilan, blocages, arret = {"ok": 0, "sans": 0, "bloque": 0, "erreur": 0}, 0, False
    for n, (i, v) in enumerate(videos.items(), 1):
        if (SORTIE / f"{i}.json").exists():
            continue
        etat, detail = recuperer(i, v["language"], cookies)
        bilan[etat] += 1
        print(f"[{n}/{len(videos)}] {etat:7} {i} {v['title'][:50]} ({detail})", flush=True)
        blocages = blocages + 1 if etat == "bloque" else 0
        if blocages == 3:
            arret = True
            print("\nYouTube bloque. Relancer avec : --cookies-from-browser firefox (ou chrome, edge, safari)")
            break
        time.sleep(a.pause)

    faits = sum((SORTIE / f"{i}.json").exists() for i in videos)
    print(f"\n{faits}/{len(videos)} vidéos récupérées, dont {len(list(SORTIE.glob('*.txt')))} transcriptions.")
    if not a.no_push:
        chemin = str(SORTIE.relative_to(RACINE))
        if faits:
            git("add", "--", chemin)
        if faits and git("status", "--porcelain", "--", chemin, capture=True):
            git("commit", "-m", f"Ajoute les transcriptions et metadonnees video ({faits}/{len(videos)})", "--", chemin)
        # Pousse aussi un commit resté local après un push raté.
        if git("log", "--oneline", f"origin/{BRANCHE}..HEAD", "--", chemin, capture=True):
            git("push", "origin", BRANCHE)
            print("Envoyé sur la PR 16.")
    return 1 if arret or faits < len(videos) else 0


if __name__ == "__main__":
    sys.exit(main())
