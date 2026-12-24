# SENTINEL

Détecte des connexions SSH suspectes dans un journal Linux, puis les explique avec un LLM local.

## Fonctionnement

~~~
auth.log -> SENTINEL -> sentinel.db -> Assistant -> Ollama (Mistral) -> explication + source
~~~

**SENTINEL** (dossier `sentinel`) lit les connexions SSH, les regroupe par adresse IP et applique trois règles :

| Règle | Condition | Score |
|---|---|---|
| force_brute | 5 échecs en 5 minutes | 50 |
| balayage_comptes | 3 comptes différents dans une rafale d'échecs | 60 |
| succes_apres_echecs | succès après 5 échecs en 5 minutes | 90 (100 si root) |

**L'assistant** (dossier `assistant`) lit les alertes et choisit la fiche de la règle. Il envoie les faits et la fiche au modèle, puis ajoute la source MITRE ATT&CK.

## Ollama et Mistral

Ollama fait tourner le modèle Mistral sur la machine (`localhost:11434`). Aucune clé ni abonnement, et les alertes restent sur le PC. Les noms d'utilisateur ne sont pas envoyés au modèle, pour éviter l'injection de prompt. Si Ollama ne répond pas, la fiche seule est affichée.

## Lancer (Windows)

~~~powershell
ollama pull mistral
cd sentinel
py main.py exemples/auth.log
cd ..\assistant
py assistant.py ..\sentinel\sentinel.db
~~~

## Tests

Dans chacun des deux dossiers : `py -m unittest discover tests`

## État et limites

- SENTINEL testé sur un journal fictif, seuils non calibrés.
- Mistral répond en direct avec Ollama.
- Assistant testé avec Mistral sur une seule alerte : sur deux essais avant correction, une heure fausse (20h10 au lieu de 02h10). Les faits critiques sont désormais affichés par le code.
- Pas de surveillance en continu, pas de détection des attaques lentes ou réparties.
