# Base de données de l’atelier

**TP4 de programmation avancée Python**  
Master Technologies Immersives · ENSAM Casablanca · Année universitaire 2026–2027  
**Auteure** — Marwa Maqsoudi

## Présentation

Ce projet prolonge le TP2 consacré à l’analyse des relevés d’un atelier industriel. Au TP2, le programme relisait les fichiers de données et recalculait les résultats à chaque lancement. Le TP4 introduit une base SQLite pour structurer les données et conserver l’historique des relevés et des interventions.

Le programme lit les fiches des machines dans `machines.json` et leurs mesures dans `releves.csv`. Il valide les données, importe les relevés valides et présente un rapport de suivi. Le jeu de données fourni contient **5 machines, 14 relevés valides et 5 lignes rejetées**.

Le TP implémente les opérations sur la base de deux façons, avec des requêtes écrites en SQL et avec l’ORM SQLAlchemy. Les deux versions produisent le même rapport sur les données fournies.

## Fonctionnalités

| Fonctionnalité | Description |
| --- | --- |
| Import des données | Lecture des fichiers JSON et CSV, validation des relevés et insertion dans SQLite. |
| Recherche d’une machine | Recherche par identifiant à l’aide d’une requête paramétrée. |
| Consultation des relevés | Affichage des mesures d’une machine par ordre chronologique. |
| Moyennes par machine | Calcul de la température moyenne et de la vibration moyenne. |
| Détection des alertes | Un relevé est en alerte si sa température ou sa vibration dépasse strictement le seuil de la machine. |
| Machines silencieuses | Identification des machines qui n’ont aucun relevé. |
| Classement des machines | Tri par nombre décroissant d’alertes, puis par identifiant en cas d’égalité. Les machines à zéro alerte sont incluses. |
| Interventions | Enregistrement d’une intervention et mise à jour de la date de dernière révision dans une même transaction. |

## Modèle de données

| Table | Données principales | Contraintes |
| --- | --- | --- |
| `machines` | Identifiant, nom, atelier, seuils de température et de vibration, date de dernière révision | L’identifiant est la clé primaire. La date de dernière révision peut être absente. |
| `releves` | Machine, horodatage, température et vibration | Chaque relevé référence une machine. La vibration doit être supérieure ou égale à zéro. |
| `interventions` | Machine, date, technicien et durée en minutes | Chaque intervention référence une machine. La durée doit être strictement positive. |

Une machine peut avoir plusieurs relevés et plusieurs interventions. Les horodatages des relevés sont stockés au format `AAAA-MM-JJ HH:MM`, ce qui permet de les trier chronologiquement.

## Architecture

| Fichier ou dossier | Rôle |
| --- | --- |
| `lecture.py` | Charge les fiches des machines, valide les lignes du CSV et sépare les relevés valides des lignes rejetées. |
| `exceptions.py` | Définit les exceptions métier, notamment celles liées aux fichiers, aux relevés et aux machines inconnues. |
| `base.py` | Crée le schéma SQLite et implémente les insertions, les requêtes et les transactions avec `sqlite3`. |
| `modeles.py` | Définit les modèles SQLAlchemy `Machine`, `Releve` et `Intervention`. |
| `depots.py` | Définit le contrat `Depot`, ses implémentations `DepotSQL` et `DepotORM`, ainsi que la fonction `rapport()`. |
| `main.py` | Orchestre l’import et choisit le dépôt selon l’option `--orm`. |
| `donnees/` | Contient les fichiers `machines.json` et `releves.csv`. |
| `tests/` | Contient les tests des étapes du TP et le test du bonus. |

### Le patron Dépôt

`Depot` définit les opérations communes que le programme peut demander à la base de données. `DepotSQL` appelle les fonctions de `base.py`. `DepotORM` utilise des modèles et des sessions SQLAlchemy.

Par exemple, `rapport(depot)` appelle `depot.moyennes()` et `depot.alertes()`. Le calcul est effectué par l’implémentation choisie au lancement. Cette interface commune permet de tester les deux dépôts avec les mêmes scénarios et de vérifier qu’ils produisent les mêmes résultats.

## Installation sous Windows

Le projet utilise Python 3. Les commandes suivantes ciblent **Python 3.13**, la version utilisée pour ce TP. SQLite est fourni par le module standard `sqlite3`. SQLAlchemy et pytest sont installés à partir de `requirements.txt`.

```powershell
git clone https://github.com/Marwa-Maqsoudi/Base-de-donnees-atelier.git
cd Base-de-donnees-atelier

py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Exécution

```powershell
# Mode sqlite3
.\.venv\Scripts\python.exe main.py

# Mode SQLAlchemy
.\.venv\Scripts\python.exe main.py --orm
```

Le mode `sqlite3` utilise `atelier.db` et le mode SQLAlchemy utilise `atelier_orm.db`. Avec les données fournies, les deux modes importent **14 relevés**, signalent **5 lignes rejetées** et affichent **6 relevés en alerte**.

Les moyennes et le classement calculés avec le jeu de données du TP sont les suivants.

| Machine | Température moyenne | Vibration moyenne | Relevés en alerte |
| --- | ---: | ---: | ---: |
| `M-01` | 63,6 | 3,86 | 2 |
| `M-02` | 72,7 | 3,73 | 2 |
| `M-03` | 49,6 | 5,57 | 1 |
| `M-04` | 83,9 | 3,17 | 1 |
| `M-05` | — | — | 0 |

`M-05` figure dans le classement avec zéro alerte. Comme elle n’a aucun relevé, il n’y a pas de moyenne à calculer pour cette machine.

## Transactions et bonus SQLAlchemy

L’enregistrement d’une intervention effectue deux écritures liées. Il ajoute l’intervention et met à jour `derniere_revision` pour la machine concernée. La transaction applique le principe **tout ou rien**.

Le bonus implémente cette opération dans `DepotORM`. Le test enregistre d’abord une intervention valide de 45 minutes, puis tente d’enregistrer une intervention de 0 minute. La contrainte de la base refuse la seconde intervention. Le test vérifie que la première intervention est toujours la seule enregistrée et que la date de révision reste celle de l’intervention valide.

## Tests

Lancer toute la suite de tests depuis la racine du projet.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Lancer uniquement le test du bonus.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_mes_tests.py -q
```