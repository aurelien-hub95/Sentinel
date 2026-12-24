# SENTINEL

Détecte des connexions SSH suspectes dans `auth.log`, les note et les enregistre dans SQLite.
Python 3.9 ou plus, sans dépendance.

    python3 main.py exemples/auth.log
    python3 -m unittest discover tests

| Règle | Condition | Score |
|---|---|---|
| force_brute | 5 échecs en 5 min depuis une IP | 50 |
| balayage_comptes | 3 comptes différents dans une rafale d'échecs | 60 |
| succes_apres_echecs | succès après 5 échecs en 5 min | 90 (100 si root) |

## Limites
- Testé uniquement sur un journal fictif. Seuils non calibrés sur des données réelles.
- Lit un fichier à la demande, pas en continu.
- Ne voit pas les attaques lentes (un essai toutes les 10 minutes) ni réparties sur plusieurs IP.
- Ignore les messages « message repeated N times ».
- L'ancien format syslog n'a pas d'année : un journal à cheval sur deux années sera mal trié.
