import argparse

from detector import detecter
from parser import analyser_fichier
from storage import enregistrer


def main():
    p = argparse.ArgumentParser(description="SENTINEL : connexions SSH suspectes")
    p.add_argument("journal", help="chemin du fichier auth.log")
    p.add_argument("--base", default="sentinel.db")
    p.add_argument("--annee", type=int, help="année des dates sans année")
    args = p.parse_args()

    evenements = analyser_fichier(args.journal, args.annee)
    alertes = detecter(evenements)
    enregistrer(args.base, alertes)
    print(f"{len(evenements)} connexions lues, {len(alertes)} alertes")
    for a in alertes:
        print(f"[{a.score:3}] {a.regle:20} {a.ip:15} {a.debut}  "
              f"échecs={a.echecs} comptes={a.comptes}")


if __name__ == "__main__":
    main()
