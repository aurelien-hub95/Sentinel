import argparse
import json
import sqlite3
import urllib.request
from contextlib import closing
from pathlib import Path

FICHES = Path(__file__).parent / "fiches"
URL_OLLAMA = "http://localhost:11434/api/generate"


def lire_fiche(regle):
    lignes = (FICHES / f"{regle}.md").read_text(encoding="utf-8").splitlines()
    return f"{lignes[0]}\n{lignes[1]}", "\n".join(lignes[2:]).strip()


def construire_prompt(alerte, texte):
    faits = {c: alerte[c] for c in
             ("regle", "ip", "debut", "fin", "echecs", "comptes", "score")}
    if alerte["regle"] == "succes_apres_echecs" and alerte["score"] == 100:
        faits["compte_reussi"] = "root (administrateur)"
    return ("Tu aides un administrateur. Explique cette alerte en français, en 5 phrases "
            "au plus, puis propose une vérification. Utilise uniquement les faits et la "
            "fiche. Si une information manque, dis-le.\n\n"
            f"FAITS : {json.dumps(faits, ensure_ascii=False)}\n\nFICHE : {texte}")


def appeler_ollama(prompt, modele):
    corps = json.dumps({"model": modele, "prompt": prompt, "stream": False}).encode()
    requete = urllib.request.Request(URL_OLLAMA, corps, {"Content-Type": "application/json"})
    with urllib.request.urlopen(requete, timeout=600) as reponse:
        return json.load(reponse)["response"]


def expliquer(alerte, llm=None):
    source, texte = lire_fiche(alerte["regle"])
    explication = llm(construire_prompt(alerte, texte)).strip() if llm else texte
    return f"{explication}\n\n{source}"


def lire_alertes(base, limite):
    uri = Path(base).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.row_factory = sqlite3.Row
        return [dict(r) for r in db.execute(
            "SELECT * FROM alertes ORDER BY score DESC, debut LIMIT ?", (limite,))]


def main():
    p = argparse.ArgumentParser(description="Explique les alertes de SENTINEL")
    p.add_argument("base", help="base sentinel.db")
    p.add_argument("--modele", default="mistral")
    p.add_argument("--limite", type=int, default=5)
    p.add_argument("--sans-llm", action="store_true", help="affiche la fiche seule")
    args = p.parse_args()

    llm = None if args.sans_llm else (lambda prompt: appeler_ollama(prompt, args.modele))
    for a in lire_alertes(args.base, args.limite):
        print(f"\n=== [{a['score']}] {a['regle']} depuis {a['ip']} ===")
        print(f"Faits : {a['echecs']} échecs, du {a['debut']} au {a['fin']}")
        if a["regle"] == "succes_apres_echecs" and a["score"] == 100:
            print("ATTENTION : connexion réussie sur root")
        try:
            print(expliquer(a, llm))
        except OSError as erreur:
            print(f"LLM indisponible ({erreur}). Fiche seule :\n")
            print(expliquer(a))


if __name__ == "__main__":
    main()