# ANALYSOM — Plateforme d'analyse de données (Django)

Application web simple pour analyser un fichier de données (CSV, TXT ou Excel .xlsx).
Elle applique les cours : **NumPy, Pandas, Matplotlib, Seaborn** et les **statistiques descriptives**
(moyenne, médiane, mode, variance, écart-type, quartiles).

## 1. Installation et lancement

### Windows (PowerShell), dans le dossier du projet
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py makemigrations analyse
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Si PowerShell refuse d'activer l'environnement : `Set-ExecutionPolicy -Scope Process Bypass`, puis relancer l'activation.

### macOS / Linux
```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python manage.py makemigrations analyse
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Ouvrir ensuite : **http://127.0.0.1:8000/**

| Adresse | Contenu |
|---|---|
| `/` | Accueil (visiteur) ou tableau de bord (connecté) |
| `/inscription/` , `/comptes/login/` | Créer un compte, se connecter |
| `/admin/` | Administration Django (compte créé avec `createsuperuser`) |
| `/admin/tableau-de-bord/` | Tableau de bord d'administration (statistiques d'usage) |

**Tests** : `python manage.py test` (26 tests).
**Fichiers d'exemple** à importer : dossier `exemples/` (`notes_etudiants.csv`, `ventes_magasin.xlsx`).

## 2. Les interfaces

**Pages publiques**
- *Accueil visiteur* : présentation et boutons Connexion / Inscription.
- *Inscription* : nom d'utilisateur, adresse e-mail (nécessaire pour réinitialiser le mot de passe), mot de passe.
- *Connexion* : nom d'utilisateur et mot de passe, lien « Mot de passe oublié ? ».
- *Réinitialisation du mot de passe* : demande par e-mail, lien reçu, nouveau mot de passe.
  En développement, l'e-mail s'affiche **dans le terminal** où tourne `runserver` (copier le lien dans le navigateur).

**Pages de l'utilisateur connecté** (menu latéral)
- *Tableau de bord* : fichiers, analyses, lignes traitées, analyses du jour, évolution sur 14 jours, fichiers récents.
- *Importer* : zone de glisser-déposer (.csv, .txt, .xlsx — 10 Mo max, séparateur détecté automatiquement).
- *Mes fichiers* : liste de ses fichiers, bouton Utiliser / Supprimer (le fichier est aussi effacé du disque).
- *Aperçu* : nombre de lignes et colonnes, 200 premières lignes, type et valeurs manquantes par colonne.
- *Statistiques* : choix d'une colonne → moyenne, médiane, mode, min, max, étendue, variance, écart-type, Q1, Q3,
  écart interquartile (colonne numérique) et tableau de fréquences.
- *Sélection* : filtre (`>`, `>=`, `<`, `<=`, `==`, `!=`, contient), lignes (`iloc`), colonnes, ignorer les valeurs manquantes.
- *Regroupement* : `groupby` avec moyenne, médiane, somme, min, max ou effectif.
- *Graphiques* : histogramme, densité (KDE), boxplot, nuage de points, courbe, barres, comptage, heatmap des corrélations.
- *Historique* : les 50 dernières analyses (date, outil, fichier).

**Administration** (personnel uniquement)
- *Jeux de données* : `list_display`, filtres, recherche, colonnes du fichier en inline (lecture seule),
  aperçu des 5 premières lignes (lecture seule), action « Exporter la sélection en CSV ».
- *Analyses (historique)* : liste filtrable et navigation par date.
- *Tableau de bord* : nombre d'utilisateurs, fichiers, analyses, moyenne de lignes ; analyses par jour (`TruncDate` + `Count`) ;
  outils les plus utilisés ; utilisateurs les plus actifs et récents.

## 3. Structure du projet

```
analysom/
├── manage.py
├── requirements.txt
├── README.md
├── exemples/                   fichiers de test (CSV et Excel)
├── config/                     réglages Django (settings.py, urls.py, wsgi.py, asgi.py)
└── analyse/                    l'application
    ├── models.py               Dataset (fichier), Colonne (ses colonnes), Analyse (historique)
    ├── services.py             Pandas / NumPy / Matplotlib / Seaborn (sans Django)
    ├── usage.py                requête d'agrégation : analyses par jour
    ├── forms.py                formulaires (import, colonnes, filtres, graphiques, inscription)
    ├── views.py                pages (login_required, requêtes filtrées par utilisateur)
    ├── urls.py
    ├── admin.py                admin personnalisé + tableau de bord
    ├── tests.py
    ├── static/analyse/         logo, favicon, style.css
    └── templates/              analyse/*.html, registration/*.html (comptes), admin/ (en-tête admin)
```

## 4. Correspondance avec les cours

| Cours | Où dans le projet |
|---|---|
| Pandas : lire csv / txt / excel | `services.lire_fichier` |
| Pandas : `loc`, `iloc`, filtres, slicing | `services.appliquer_selection` |
| Pandas : `groupby` | `services.regrouper` |
| NumPy | arrondis et conversions dans `services.calculer_statistiques` |
| Statistiques descriptives | `services.calculer_statistiques`, `services.frequences` |
| Seaborn / Matplotlib : histplot, kdeplot, boxplot, scatterplot, lineplot, barplot, countplot, heatmap | `services.creer_graphique` |

## 5. Remarques de sécurité

- Les fichiers sont enregistrés sous un nom généré (jamais le nom envoyé) dans `media/uploads/`.
- Un utilisateur ne peut ni voir, ni utiliser, ni supprimer le fichier d'un autre (requêtes filtrées par `user`).
- Les filtres n'exécutent aucun code libre : seuls des opérateurs prédéfinis sont acceptés.
- Avant une mise en ligne : changer `SECRET_KEY`, mettre `DEBUG = False`, renseigner `ALLOWED_HOSTS`
  et configurer un vrai serveur d'e-mail à la place de `EMAIL_BACKEND` (console).
