#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["yt-dlp[default]", "pyyaml"]
# ///
"""Récupère métadonnées et transcriptions des vidéos du guide, puis commit et push.

  uv run scripts/fetch_videos.py
  uv run scripts/fetch_videos.py --cookies-from-browser firefox   # si YouTube demande de se connecter

Sans uv : pip install "yt-dlp[default]" pyyaml, puis python3 scripts/fetch_videos.py
Tout arrêt (blocage, erreur, Ctrl+C) commit et pousse ce qui est déjà récupéré ; relancer reprend la suite.
Les cookies ne sont ni copiés ni commités.
"""
import argparse, json, os, signal, subprocess, sys, tempfile, time
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "docs/training/videos.yaml"
SORTIE = RACINE / "docs/training/transcripts"
BRANCHE = "docs/videos-apprentissage"
CHAMPS = ("id", "title", "channel", "duration", "upload_date", "language", "availability", "chapters", "description")
BLOCAGE = ("not a bot", "Sign in to confirm", "HTTP Error 429", "Too Many Requests")

ATTENTES = (60,)  # secondes avant de réessayer une vidéo refusée
BLOCAGES_MAX = 3  # vidéos refusées de suite avant l'arrêt : une seule ne doit pas bloquer les autres


def git(*a, capture=False):
    r = subprocess.run(["git", "-C", str(RACINE), *a], check=True, text=True, stdout=subprocess.PIPE if capture else None)
    return r.stdout.strip() if capture else None


def yt_dlp(args, cookies):
    return subprocess.run([sys.executable, "-m", "yt_dlp", "--ignore-config", "--skip-download", "--no-playlist",
                           "--ignore-no-formats-error", *cookies, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def choisir_piste(info, langue):
    """Sous-titres de l'auteur d'abord, sinon automatiques, dans la langue parlée.

    Une piste automatique sans « -orig » peut être une traduction, que YouTube refuse souvent (429).
    """
    manuels = [k for k in info.get("subtitles") or {} if k != "live_chat"]
    originaux = [k for k in info.get("automatic_captions") or {} if k.endswith("-orig")]
    for code in dict.fromkeys(x.split("-")[0] for x in (info.get("language"), langue) if x):
        for pistes, origine in ((manuels, "auteur"), (originaux, "automatique")):
            for k in pistes:
                if k.split("-")[0] == code:
                    return k, origine
    return (originaux[0], "automatique") if originaux else (manuels[0], "auteur") if manuels else (None, None)


def ecrire(chemin, contenu):
    """Écriture en une fois : une interruption ne laisse pas de fichier tronqué."""
    tmp = chemin.with_suffix(chemin.suffix + ".tmp")
    tmp.write_text(contenu, encoding="utf-8")
    os.replace(tmp, chemin)


def terminee(i):
    f = SORTIE / f"{i}.json"
    return f.exists() and not json.loads(f.read_text(encoding="utf-8")).get("transcript_pending")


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
    """Écrit ID.json et ID.txt. Renvoie (état, détail) ; état : ok, sans, bloque, erreur.

    Si seule la transcription échoue, les métadonnées sont gardées avec transcript_pending.
    """
    def echec(r):
        bloque = [x for x in r.stderr.splitlines() if any(b in x for b in BLOCAGE)]
        lignes = bloque or [x for x in r.stderr.splitlines() if x.strip()] or ["erreur inconnue"]
        return ("bloque" if bloque else "erreur"), lignes[-1].split("; trying with URL")[0][:200]

    r = yt_dlp(["-J", f"https://www.youtube.com/watch?v={i}"], cookies)
    try:
        info = json.loads(r.stdout)
    except ValueError:
        info = None
    if r.returncode or not info or not info.get("duration"):
        return echec(r)
    # Champs choisis un par un : la réponse brute contient des liens signés avec l'adresse IP.
    meta = {k: info.get(k) for k in CHAMPS}
    meta["fetched_on"] = time.strftime("%Y-%m-%d")

    def enregistrer(**champs):
        ecrire(SORTIE / f"{i}.json", json.dumps({**meta, **champs}, ensure_ascii=False, indent=2) + "\n")

    piste, origine = choisir_piste(info, langue)
    if not piste:
        # yt-dlp peut réduire un blocage à un avertissement : ne pas conclure « aucun sous-titre ».
        if any(b in r.stderr for b in (*BLOCAGE, "missing subtitles")):
            enregistrer(transcript=None, transcript_pending=True)
            return echec(r)
        enregistrer(transcript=None)
        return "sans", "aucun sous-titre"
    enregistrer(transcript=None, transcript_pending=True)
    with tempfile.TemporaryDirectory() as tmp:
        brut = Path(tmp) / "info.json"
        # Après un refus, yt-dlp relance toute la demande sur webpage_url, ce qui aggrave la limitation :
        # une adresse invalide l'en empêche et garde le message d'erreur d'origine.
        brut.write_text(json.dumps({**info, "webpage_url": "about:blank"}), encoding="utf-8")
        r = yt_dlp(["--load-info-json", str(brut), "--write-subs" if origine == "auteur" else "--write-auto-subs",
                    "--sub-langs", piste, "--sub-format", "json3", "-o", f"{tmp}/sub.%(ext)s"], cookies)
        f = next(Path(tmp).glob("sub.*.json3"), None)
        if r.returncode or not f:
            return echec(r)
        contenu = texte(json.loads(f.read_text(encoding="utf-8")))
    if not contenu:
        return "erreur", "sous-titres vides"
    ecrire(SORTIE / f"{i}.txt", contenu)
    enregistrer(transcript={"track": piste, "source": origine})
    return "ok", f"{piste}, {origine}"


def recuperer_tout(videos, cookies, pause):
    refus = 0
    for n, (i, v) in enumerate(videos.items(), 1):
        if terminee(i):
            continue
        for attente in (*ATTENTES, None):
            try:
                etat, detail = recuperer(i, v["language"], cookies)
            except Exception as e:  # une vidéo illisible ne doit pas arrêter les autres
                etat, detail = "erreur", f"{type(e).__name__} : {e}"[:200]
            print(f"[{n}/{len(videos)}] {etat:7} {i} {v['title'][:50]} ({detail})", flush=True)
            if etat != "bloque" or attente is None:
                break
            print(f"    Refus de YouTube : nouvel essai dans {attente} s (Ctrl+C : arrêter et envoyer l'acquis)", flush=True)
            time.sleep(attente)
        refus = refus + 1 if etat == "bloque" else 0
        if refus == BLOCAGES_MAX:
            print("\nPlusieurs refus de suite. Relancer dans quelques heures, avec --pause 20.")
            return
        time.sleep(pause)


def publier(faits, total):
    """Commit puis push de l'acquis. Un push raté laisse le commit en local, envoyé au prochain lancement."""
    chemin = str(SORTIE.relative_to(RACINE))
    try:
        if any(SORTIE.glob("*.json")):
            git("add", "--", f"{chemin}/*.json", *([f"{chemin}/*.txt"] if any(SORTIE.glob("*.txt")) else []))
            if git("diff", "--cached", "--name-only", "--", chemin, capture=True):
                git("commit", "-q", "-m", f"Ajoute les transcriptions et metadonnees video ({faits}/{total})", "--", chemin)
        if git("log", "--oneline", f"origin/{BRANCHE}..HEAD", "--", chemin, capture=True):
            git("push", "origin", BRANCHE)
            print("Envoyé sur la PR 16.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\nÉchec de git {e.cmd[3]}. Rien n'est perdu : les fichiers sont dans {chemin}. Corriger puis relancer.")
        return False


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
        try:
            git("pull", "--ff-only", "origin", BRANCHE)
        except subprocess.CalledProcessError:
            print("Mise à jour de la branche impossible ; la récupération continue.")

    videos = {i: v for i, v in yaml.safe_load(SOURCE.read_text(encoding="utf-8"))["videos"].items() if v["status"] == "active"}
    SORTIE.mkdir(exist_ok=True)
    def stop(*_):
        raise KeyboardInterrupt
    for nom in ("SIGTERM", "SIGHUP"):  # arrêt du processus, fermeture du terminal
        if hasattr(signal, nom):
            signal.signal(getattr(signal, nom), stop)
    publie = True
    try:
        recuperer_tout(videos, cookies, a.pause)
    except KeyboardInterrupt:
        print("\nInterrompu.")
    finally:
        for nom in ("SIGINT", "SIGTERM", "SIGHUP"):  # ne pas couper le commit
            if hasattr(signal, nom):
                signal.signal(getattr(signal, nom), signal.SIG_IGN)
        faits = sum(map(terminee, videos))
        reste = [i for i in videos if not terminee(i)]
        if reste:
            print(f"\nReste à récupérer : {', '.join(reste)}")
        print(f"\n{faits}/{len(videos)} vidéos terminées, dont {len(list(SORTIE.glob('*.txt')))} transcriptions.", flush=True)
        if not a.no_push:
            publie = publier(faits, len(videos))
    return 0 if publie and faits == len(videos) else 1


if __name__ == "__main__":
    sys.exit(main())
