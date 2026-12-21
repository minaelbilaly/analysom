# 📊 ANALYSOM

**Application web d'analyse et de visualisation de données**, réalisée avec Django, Pandas et Seaborn.

> Importez un fichier CSV, TXT ou Excel, explorez-le, calculez des statistiques, filtrez, regroupez et générez des graphiques, **sans écrire une seule ligne de code**.

Projet réalisé par **Mina ELBILALY**, **Siham LOUKCH** et **Oussama LAQSOUR**
Licence Professionnelle Informatique Appliquée · Université Mundiapolis · 2026

---

## 📑 Sommaire

1. [Contexte et problématique](#1--contexte-et-problématique)
2. [Solution proposée et objectifs](#2--solution-proposée-et-objectifs)
3. [Fonctionnalités](#3--fonctionnalités)
4. [Technologies utilisées](#4--technologies-utilisées)
5. [Étude théorique](#5--étude-théorique)
6. [Conception et architecture](#6--conception-et-architecture)
7. [Structure du projet](#7--structure-du-projet)
8. [Installation et lancement rapide](#8--installation-et-lancement-rapide)
9. [Réalisation pas à pas](#9--réalisation-pas-à-pas-de-zéro-à-lapplication)
10. [Utiliser l'application et résultats](#10--utiliser-lapplication-et-résultats)
11. [Sécurité](#11--sécurité)
12. [Pistes d'amélioration](#12--pistes-damélioration)
13. [Auteurs](#13--auteurs)

---

## 1. 🎯 Contexte et problématique

- **Contexte** : de grandes quantités de données sont stockées dans des fichiers CSV, TXT et Excel. Leur exploitation demande normalement des connaissances en programmation et en statistiques.
- **Problématique** : comment faciliter l'analyse et la visualisation des données pour des utilisateurs qui ne maîtrisent pas la programmation ?
- **Solution** : une application web pour importer, explorer, analyser et visualiser des données sans écrire de code.

## 2. 💡 Solution proposée et objectifs

ANALYSOM est une application web qui permet aux utilisateurs de transformer facilement leurs fichiers en informations exploitables.

Objectifs du projet :

1. Importer des fichiers **CSV, TXT et Excel**.
2. Calculer les **statistiques descriptives**.
3. Visualiser les données avec **8 types de graphiques**.
4. **Sécuriser et administrer** la plateforme.

L'objectif général : **rendre l'analyse de données accessible à tous**.

## 3. ✨ Fonctionnalités

### 👤 Côté utilisateur (6 fonctionnalités)

| Fonctionnalité | Description |
|---|---|
| Compte et connexion | Inscription (e-mail unique), connexion, déconnexion, réinitialisation du mot de passe |
| Importation de fichiers | CSV, TXT, XLSX (10 Mo maximum) |
| Aperçu et statistiques | Informations sur les colonnes, valeurs manquantes, moyenne, médiane, variance, écart-type, quartiles |
| Sélection et regroupement | Filtrer des lignes avec une condition, regrouper et calculer par catégorie |
| Graphiques | 8 types de graphiques générés avec Seaborn |
| Historique | Liste des analyses effectuées |

### 🛠️ Côté administrateur (5 fonctionnalités)

| Fonctionnalité | Description |
|---|---|
| Gestion des fichiers | Liste des datasets, aperçu des 5 premières lignes, colonnes en lecture seule |
| Recherche et filtrage | Par nom de fichier, utilisateur, date |
| Exportation CSV | Action d'export de la sélection |
| Statistiques d'utilisation | Historique des analyses avec navigation par date |
| Tableau de bord | Nombre d'utilisateurs, de fichiers, d'analyses, outils les plus utilisés, utilisateurs les plus actifs, analyses par jour |

### 📈 Les 8 types de graphiques

`histplot` (histogramme) · `kdeplot` (densité) · `boxplot` (boîte à moustaches) · `scatterplot` (nuage de points) · `lineplot` (courbe) · `barplot` (barres) · `countplot` (comptage) · `heatmap` (corrélations)

## 4. 🧰 Technologies utilisées

| Technologie | Rôle dans le projet |
|---|---|
| **Django** | Framework web : pages, comptes, administration |
| **Pandas / NumPy** | Lecture des fichiers, calculs et statistiques |
| **Matplotlib / Seaborn** | Génération des graphiques statistiques |
| **SQLite** | Base de données |
| **HTML / CSS** | Interfaces et charte graphique |
| **openpyxl** | Lecture des fichiers Excel (.xlsx) |
| **VS Code** | Environnement de développement |

Une solution web complète, open source et en Python.

## 5. 📚 Étude théorique

### Django, le framework web

| Concept | Rôle |
|---|---|
| Model | Gestion des données |
| View | Traitement de la logique |
| Template | Affichage des pages |
| ORM | Accès à la base sans écrire de SQL |

### Les indicateurs statistiques descriptifs

| Indicateur | Définition | Formule |
|---|---|---|
| Moyenne | Somme des valeurs divisée par leur nombre | x̄ = Σxᵢ / n |
| Médiane | Valeur centrale d'une série ordonnée | — |
| Variance | Dispersion des valeurs autour de la moyenne | V = Σ(xᵢ − x̄)² / n |
| Écart-type | Éloignement des valeurs par rapport à la moyenne | σ = √V |
| Quartiles | Divisent les données ordonnées en quatre parties | Q1 (25 %), Q3 (75 %) |

> Dans le code, `ddof=0` est utilisé : on divise par *n*, comme en cours.

### Matplotlib et Seaborn

Matplotlib crée et personnalise les graphiques. Seaborn, basé dessus, est spécialisé dans la visualisation statistique (histogramme, boxplot, nuage de points, heatmap des corrélations).

## 6. 🏗️ Conception et architecture

### Architecture technique

```
Navigateur ──▶ urls.py ──▶ views.py ◀──▶ services.py ◀──▶ models.py
(Utilisateur     Routage     Logique      Pandas, NumPy     Données
 / Admin)                       │
    ▲                           ▼
    └──────────────────── Templates (HTML + CSS)
```

- `urls.py` relie une adresse à une vue.
- `views.py` lit le formulaire, appelle `services.py`, enregistre l'historique et envoie le résultat à la page.
- `services.py` contient tous les calculs (aucune connaissance du web).
- `models.py` décrit les tables.

**Principe : la logique de calcul est séparée de la logique web.**

### Modélisation des données

```
Utilisateur ──1→N──▶ Dataset ──1→N──▶ Colonne
                        │
                       1→N
                        ▼
                     Analyse (historique des opérations)
```

| Modèle | Rôle |
|---|---|
| `Dataset` | Un fichier importé : nom d'origine, nom sur disque (aléatoire), date, nb de lignes, nb de colonnes |
| `Colonne` | Une colonne d'un fichier : nom, type Pandas, nombre de valeurs manquantes |
| `Analyse` | Une ligne par outil utilisé (aperçu, statistiques, sélection, regroupement, graphiques) |

## 7. 📁 Structure du projet

```
analysom/
├── manage.py            # gestion du projet
├── requirements.txt     # dépendances
├── README.md            # documentation
├── exemples/            # fichiers de test (CSV et Excel)
├── config/              # réglages Django (settings, urls, wsgi, asgi)
└── analyse/             # l'application
    ├── models.py        # Dataset, Colonne, Analyse
    ├── services.py      # tous les calculs (Pandas, NumPy, Seaborn)
    ├── forms.py         # formulaires et validations
    ├── views.py         # vues (pages)
    ├── urls.py          # adresses
    ├── admin.py         # administration personnalisée
    ├── usage.py         # requêtes d'agrégation (analyses par jour)
    ├── tests.py         # tests
    ├── static/analyse/  # CSS
    └── templates/analyse/  # pages HTML
```

> Adaptez cet arbre si l'organisation exacte de votre dépôt diffère.

## 8. 🚀 Installation et lancement rapide

### Prérequis

- **Python 3.10 ou plus récent**
- `pip` et `venv`

### Windows (PowerShell)

```powershell
# 1. Cloner le dépôt
git clone https://github.com/<votre-compte>/analysom.git
cd analysom

# 2. Créer et activer l'environnement virtuel
py -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1

# 3. Installer les dépendances
.\venv\Scripts\python.exe -m pip install -r requirements.txt

# 4. Créer les tables de la base de données
.\venv\Scripts\python.exe manage.py makemigrations analyse
.\venv\Scripts\python.exe manage.py migrate

# 5. Créer le compte administrateur
.\venv\Scripts\python.exe manage.py createsuperuser

# 6. Lancer le serveur
.\venv\Scripts\python.exe manage.py runserver
```

### Linux / macOS

```bash
git clone https://github.com/<votre-compte>/analysom.git
cd analysom

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python manage.py makemigrations analyse
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Ouvrez ensuite **http://127.0.0.1:8000/** dans votre navigateur.

- Les fois suivantes, seule la commande `runserver` est nécessaire.
- `Ctrl + C` arrête le serveur.
- Administration : **http://127.0.0.1:8000/admin/**
- Tableau de bord administrateur : **http://127.0.0.1:8000/admin/tableau-de-bord/**

### Fichiers de test

Le dossier `exemples/` contient deux fichiers pour essayer l'application tout de suite :

| Fichier | Contenu |
|---|---|
| `notes_etudiants.csv` | 30 étudiants (Nom, Classe, Maths, Informatique, Absences), avec deux notes manquantes |
| `ventes_magasin.xlsx` | 36 lignes (Mois, Produit, Quantité, Prix) pour tester l'import Excel |

## 9. 🧱 Réalisation pas à pas, de zéro à l'application

Cette section décrit, dans l'ordre, les étapes suivies pour construire ANALYSOM.

### Étape 1 · Étude du besoin et analyse fonctionnelle

Identification de deux profils : l'**utilisateur** (6 fonctionnalités) et l'**administrateur** (5 fonctionnalités), autour d'une plateforme web et d'une couche de données (fichiers, historique, statistiques).

### Étape 2 · Choix des technologies

Django pour le web, Pandas et NumPy pour les calculs, Matplotlib et Seaborn pour les graphiques, SQLite pour les données, HTML/CSS pour l'interface.

### Étape 3 · Installation et création du projet

```bash
py -m venv venv                              # environnement virtuel : isole les bibliothèques
pip install -r requirements.txt              # Django, Pandas, NumPy, Matplotlib, Seaborn, openpyxl
django-admin startproject config .           # réglages du site
python manage.py startapp analyse            # notre application
```

Le fichier `config/settings.py` est ensuite configuré :

- `analyse` ajoutée à `INSTALLED_APPS` (avant l'administration, pour que ses templates de connexion passent en premier) ;
- base SQLite, `LANGUAGE_CODE = "fr-fr"`, `TIME_ZONE = "Africa/Casablanca"` ;
- `TAILLE_MAX_FICHIER = 10 * 1024 * 1024` (10 Mo) ;
- `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL` ;
- `EMAIL_BACKEND` console : la réinitialisation du mot de passe s'affiche dans le terminal (pas de vrai envoi).

Dans `config/urls.py`, le tableau de bord est placé **avant** `admin/` pour ne pas être capturé par l'administration :

```python
urlpatterns = [
    path("admin/tableau-de-bord/", admin.site.admin_view(tableau_de_bord), name="tableau_de_bord"),
    path("admin/", admin.site.urls),
    path("comptes/", include("django.contrib.auth.urls")),  # login, logout, mot de passe
    path("", include("analyse.urls")),
]
```

### Étape 4 · Les modèles (la base de données) : `models.py`

Un modèle est une classe Python qui décrit une table : chaque attribut est une colonne.

```python
class Dataset(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             on_delete=models.CASCADE, related_name="datasets")
    nom_original = models.CharField(max_length=255)
    fichier = models.CharField(max_length=100)          # nom aléatoire sur le disque
    date_import = models.DateTimeField(auto_now_add=True)
    nb_lignes = models.PositiveIntegerField()
    nb_colonnes = models.PositiveIntegerField()

class Colonne(models.Model):
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name="colonnes")
    nom = models.CharField(max_length=255)
    type = models.CharField("type Pandas", max_length=50)
    valeurs_manquantes = models.PositiveIntegerField(default=0)

class Analyse(models.Model):
    OUTILS = [("apercu", "Aperçu"), ("statistiques", "Statistiques"),
              ("selection", "Sélection"), ("regroupement", "Regroupement"),
              ("visualisation", "Graphiques")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             on_delete=models.CASCADE, related_name="analyses")
    dataset = models.ForeignKey(Dataset, on_delete=models.SET_NULL, null=True, blank=True)
    outil = models.CharField(max_length=20, choices=OUTILS)
    date = models.DateTimeField(auto_now_add=True)
```

Points clés :

- `CASCADE` : supprimer un utilisateur supprime ses fichiers.
- `SET_NULL` : si un fichier est supprimé, l'historique reste.
- Un **signal** `post_delete` supprime aussi le fichier du disque quand un `Dataset` est effacé (depuis le site ou l'administration).

Création des tables :

```bash
python manage.py makemigrations analyse   # écrit analyse/migrations/0001_initial.py
python manage.py migrate                  # crée les tables dans db.sqlite3
```

### Étape 5 · Les calculs : `services.py`

Tous les calculs sont dans un seul fichier, indépendant des pages web.

- **Imports** : Pandas, NumPy, Matplotlib (backend `"Agg"` : dessin en mémoire, sans fenêtre, obligatoire sur un site web) et Seaborn.
- **Enregistrer le fichier** : écrit sur le disque sous un nom aléatoire (`uuid`), morceau par morceau (`chunks()`) pour ne pas saturer la mémoire.
- **Lire le fichier** : `read_csv` devine le séparateur (`sep=None`), essaie UTF-8 puis Latin-1 pour les accents ; `read_excel` pour `.xlsx` ; erreur si le fichier est vide.
- **Informations sur les colonnes** : `select_dtypes(include="number")`, `notna()`, `isna()`.
- **Statistiques descriptives** : `mean`, `median`, `min`, `max`, `var(ddof=0)`, `std(ddof=0)`, `quantile(0.25)`, `quantile(0.75)` après `dropna()`.
- **Sélection et filtrage** : un dictionnaire d'opérateurs (`>`, `<`, `==`, …) applique un masque booléen ; `loc` garde les lignes vraies, `iloc` choisit par position. L'opérateur vient d'une liste : aucun code saisi par l'utilisateur.
- **Regroupement** : `df.groupby(colonne_groupe)[colonne_valeur].agg(fonction)`.
- **Graphiques** : dessinés avec Seaborn, enregistrés en PNG dans un tampon mémoire (`io.BytesIO`), puis encodés en **Base64** pour être affichés directement dans la page HTML.

### Étape 6 · Les formulaires : `forms.py`

| Formulaire | Page | Champs |
|---|---|---|
| `FichierForm` | Importer | fichier (extensions `.csv`, `.txt`, `.xlsx` ; 10 Mo max) |
| `InscriptionForm` | Inscription | nom, e-mail (unique), mot de passe × 2 |
| `ColonneForm` | Statistiques | une colonne |
| `SelectionForm` | Sélection | colonne, condition, valeur, lignes |
| `RegroupementForm` | Regroupement | regrouper par, colonne, calcul |
| `GraphiqueForm` | Graphiques | type, colonne X, colonne Y |

Les listes de colonnes sont remplies dynamiquement avec les colonnes du fichier de l'utilisateur : **aucun champ libre, donc aucun code saisi**.

### Étape 7 · Les vues et les adresses : `views.py`, `urls.py`

**Le décorateur `@fichier_requis`** est le cœur de la sécurité. Il : (1) exige la connexion, (2) retrouve le fichier actif parmi ceux de l'utilisateur connecté, (3) lit le fichier avec Pandas, (4) donne le `df` à la vue. Sinon, retour à la page d'import.

```python
@fichier_requis
def statistiques(request, df):
    form = ColonneForm(request.GET or None, colonnes=list(df.columns))
    contexte = {"form": form}
    if form.is_valid():
        nom = form.cleaned_data["colonne"]
        contexte["resultats"] = services.calculer_statistiques(df[nom])
        noter(request, "statistiques")        # ajoute une ligne dans l'historique
    return render(request, "analyse/statistiques.html", contexte)
```

Les actions sensibles (choisir, supprimer un fichier) utilisent `@require_POST`. Le fichier d'un autre utilisateur renvoie une **erreur 404**.

| Adresse | Vue | Rôle |
|---|---|---|
| `/` | `accueil` | Page d'accueil |
| `/inscription/` | `inscription` | Création de compte |
| `/fichiers/` | `datasets` | Liste de mes fichiers |
| `/fichiers/<id>/choisir/` | `choisir_dataset` | Activer un fichier |
| `/fichiers/<id>/supprimer/` | `supprimer_dataset` | Supprimer un fichier |
| `/historique/` | `historique` | Mes analyses |
| `/importer/` | `importer` | Import CSV / TXT / Excel |
| `/apercu/` | `apercu` | Aperçu et informations |
| `/statistiques/` | `statistiques` | Statistiques descriptives |
| `/selection/` | `selection` | Filtrage |
| `/regroupement/` | `regroupement` | Regroupement et calcul |
| `/visualisation/` | `visualisation` | Graphiques |

### Étape 8 · Les pages HTML et le design

- `base.html` : le modèle de page, écrit une fois (menu latéral, en-tête, messages). Il affiche le menu selon `user.is_authenticated`.
- Chaque page (ex. `statistiques.html`) **hérite** de la base avec `{% extends "analyse/base.html" %}` et remplit `{% block contenu %}`.
- `form.as_p` affiche tous les champs ; les résultats ne s'affichent que s'ils existent.
- La feuille de style `static/analyse/style.css` définit la charte graphique.

### Étape 9 · Les comptes utilisateurs

Inscription via `UserCreationForm` (+ e-mail unique), connexion et déconnexion par `django.contrib.auth`, réinitialisation du mot de passe (e-mail affiché dans le terminal en développement). Les données de chaque utilisateur restent **privées** : on filtre toujours par `user`.

### Étape 10 · L'administration personnalisée : `admin.py`

- `DatasetAdmin` : `list_display`, `list_filter` (date, utilisateur), `search_fields` (fichier, utilisateur), `inlines` (colonnes en lecture seule), aperçu des 5 premières lignes (`df.head(5)`), action **Exporter la sélection en CSV** (séparateur `;`, BOM UTF-8 pour qu'Excel lise les accents).
- `AnalyseAdmin` : historique avec `date_hierarchy` (navigation année, mois, jour).

Création du compte administrateur : `python manage.py createsuperuser`, puis `/admin/`.

### Étape 11 · Le tableau de bord de l'administrateur : `usage.py`

Les statistiques sont calculées par la base de données (pas en lisant toutes les lignes) :

| Statistique | Technique Django |
|---|---|
| Utilisateurs, fichiers, analyses | `count()` |
| Moyenne de lignes par fichier | `aggregate(Avg("nb_lignes"))` |
| Outils les plus utilisés | `values("outil").annotate(Count("id"))` |
| Utilisateurs les plus actifs | `annotate(Count("analyses"))` |
| Analyses par jour (14 jours) | `TruncDate("date")` + `Count("id")`, 0 les jours sans activité |

### Étape 12 · Les tests

Les tests automatiques sont dans `analyse/tests.py` et se lancent avec :

```bash
python manage.py test
```

### Étape 13 · Lancer l'application

Voir la section [Installation et lancement rapide](#8--installation-et-lancement-rapide).

## 10. 🖥️ Utiliser l'application et résultats

Scénario de démonstration avec `exemples/notes_etudiants.csv` :

1. **Créez un compte** sur `/inscription/` (vous êtes connecté automatiquement).
2. **Importez** `notes_etudiants.csv` sur `/importer/`.
3. **Aperçu** : vous voyez les 30 lignes, les colonnes, leur type et les 2 valeurs manquantes.
4. **Statistiques** : choisissez la colonne `Maths` pour obtenir moyenne, médiane, min, max, variance, écart-type, Q1 et Q3.
5. **Sélection** : par exemple `Maths > 12` pour ne garder que les lignes qui respectent la condition.
6. **Regroupement** : regroupez par `Classe` et calculez la moyenne de `Informatique`.
7. **Graphiques** : générez un histogramme, un boxplot ou une heatmap des corrélations.
8. **Historique** : retrouvez toutes vos analyses sur `/historique/`.
9. **Côté administrateur** : connectez-vous sur `/admin/` avec le compte `createsuperuser`, consultez les fichiers importés, exportez-les en CSV et ouvrez le tableau de bord.

<!-- Ajoutez ici vos captures d'écran, par exemple :
![Page d'import](docs/images/import.png)
![Statistiques](docs/images/statistiques.png)
![Graphiques](docs/images/graphiques.png)
![Tableau de bord](docs/images/tableau-de-bord.png)
-->

## 11. 🔒 Sécurité

- Authentification obligatoire pour tous les outils d'analyse (`@login_required`).
- Isolation des données : chaque requête filtre par utilisateur ; accéder au fichier d'un autre donne une 404.
- Validation des fichiers : extensions autorisées (`.csv`, `.txt`, `.xlsx`) et taille maximale de 10 Mo.
- Fichiers stockés sous un **nom aléatoire** (`uuid`).
- Aucune saisie de code : les opérateurs, colonnes et types de graphiques viennent de listes fermées.
- Actions sensibles en `POST` uniquement, avec protection CSRF de Django.
- `mark_safe` utilisé seulement sur des tableaux Pandas dont les cellules sont déjà échappées.
- ⚠️ **Avant un déploiement réel** : changer `SECRET_KEY`, mettre `DEBUG = False` et renseigner `ALLOWED_HOSTS`.

## 12. 🔭 Pistes d'amélioration

- Export des graphiques et des résultats (PNG, PDF, Excel).
- Nettoyage de données (remplir ou supprimer les valeurs manquantes).
- Régressions et tests statistiques.
- Base PostgreSQL et déploiement en ligne.
- Envoi réel d'e-mails pour la réinitialisation du mot de passe.

## 13. 👩‍💻 Auteurs

- **Mina ELBILALY**
- **Siham LOUKCH**
- **Oussama LAQSOUR**

*Licence Professionnelle Informatique Appliquée, Université Mundiapolis, 2026.*
