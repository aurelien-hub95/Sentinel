import re
from dataclasses import dataclass
from datetime import datetime

LIGNE = re.compile(
    r"^(?P<date>\d{4}-\d\d-\d\dT\S+|[A-Z][a-z]{2} [ \d]\d \d\d:\d\d:\d\d) "
    r"\S+ sshd(?:-session)?\[\d+\]: "
    r"(?P<resultat>Failed|Accepted) (?P<methode>password|publickey) for "
    r"(?P<inconnu>invalid user )?(?P<user>.*) "
    r"from (?P<ip>[0-9a-fA-F.:]+) port \d+ ssh2(?:: .*)?$"
)


@dataclass(frozen=True)
class Evenement:
    date: datetime
    utilisateur: str
    ip: str
    succes: bool
    methode: str
    utilisateur_inconnu: bool


def lire_date(texte, annee):
    if texte[0].isdigit():
        return datetime.fromisoformat(texte.replace("Z", "+00:00")).replace(tzinfo=None)
    return datetime.strptime(f"{annee} {texte}", "%Y %b %d %H:%M:%S")


def analyser_ligne(ligne, annee):
    m = LIGNE.match(ligne.rstrip("\r\n"))
    if not m:
        return None
    return Evenement(
        date=lire_date(m["date"], annee),
        utilisateur=m["user"],
        ip=m["ip"],
        succes=m["resultat"] == "Accepted",
        methode=m["methode"],
        utilisateur_inconnu=bool(m["inconnu"]),
    )


def analyser_fichier(chemin, annee=None):
    annee = annee or datetime.now().year
    with open(chemin, encoding="utf-8", errors="replace") as f:
        return [e for ligne in f if (e := analyser_ligne(ligne, annee))]
