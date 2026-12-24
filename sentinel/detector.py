from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

FENETRE = timedelta(minutes=5)
SEUIL_ECHECS = 5
SEUIL_COMPTES = 3


@dataclass(frozen=True)
class Alerte:
    regle: str
    ip: str
    debut: datetime
    fin: datetime
    echecs: int
    comptes: int
    score: int


def _alerte(regle, ip, evts, score):
    return Alerte(regle, ip, evts[0].date, evts[-1].date,
                  sum(not e.succes for e in evts),
                  len({e.utilisateur for e in evts}), score)


def _rafales(echecs):
    groupe = []
    for e in echecs:
        if groupe and e.date - groupe[-1].date > FENETRE:
            yield groupe
            groupe = []
        groupe.append(e)
    if groupe:
        yield groupe


def _atteint_seuil(groupe):
    return any(groupe[i + SEUIL_ECHECS - 1].date - groupe[i].date <= FENETRE
               for i in range(len(groupe) - SEUIL_ECHECS + 1))


def detecter(evenements):
    par_ip = defaultdict(list)
    for e in sorted(evenements, key=lambda e: e.date):
        par_ip[e.ip].append(e)

    alertes = []
    for ip, evts in par_ip.items():
        echecs = [e for e in evts if not e.succes]
        for groupe in _rafales(echecs):
            comptes = len({e.utilisateur for e in groupe})
            if comptes >= SEUIL_COMPTES:
                alertes.append(_alerte("balayage_comptes", ip, groupe, 60))
            elif _atteint_seuil(groupe):
                alertes.append(_alerte("force_brute", ip, groupe, 50))

        for e in evts:
            if not e.succes:
                continue
            avant = [x for x in echecs if timedelta(0) <= e.date - x.date <= FENETRE]
            if len(avant) >= SEUIL_ECHECS:
                score = 100 if e.utilisateur == "root" else 90
                alertes.append(_alerte("succes_apres_echecs", ip, avant + [e], score))
    return sorted(alertes, key=lambda a: (-a.score, a.debut))
