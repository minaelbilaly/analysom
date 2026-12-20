"""Toute la logique Pandas / NumPy / Matplotlib / Seaborn (sans Django)."""
import base64
import io
import operator
import uuid
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from django.conf import settings

MAX_CATEGORIES = 30
MAX_LIGNES_AFFICHEES = 200


# ---------------------------------------------------------------- fichiers
def dossier_uploads():
    dossier = Path(settings.MEDIA_ROOT) / "uploads"
    dossier.mkdir(parents=True, exist_ok=True)
    return dossier


def sauvegarder_fichier(fichier):
    """Enregistre le fichier avec un nom généré et renvoie ce nom."""
    extension = Path(fichier.name).suffix.lower()
    nom = f"{uuid.uuid4().hex}{extension}"
    with open(dossier_uploads() / nom, "wb") as sortie:
        for morceau in fichier.chunks():
            sortie.write(morceau)
    return nom


def supprimer_fichier(nom):
    if nom:
        (dossier_uploads() / Path(nom).name).unlink(missing_ok=True)


def lire_fichier(nom):
    """Lit un fichier CSV / TXT / XLSX déjà enregistré et renvoie un DataFrame."""
    chemin = dossier_uploads() / Path(nom).name
    if not chemin.exists():
        return None
    extension = chemin.suffix.lower()

    if extension in (".csv", ".txt"):
        df = None
        for encodage in ("utf-8-sig", "latin-1"):
            try:
                # sep=None : Pandas devine le séparateur (virgule, point-virgule, tabulation)
                df = pd.read_csv(chemin, sep=None, engine="python", encoding=encodage)
                break
            except UnicodeDecodeError:
                continue
        if df is None:
            raise ValueError("Impossible de lire le fichier (encodage inconnu).")
    elif extension == ".xlsx":
        df = pd.read_excel(chemin)
    else:
        raise ValueError("Format de fichier non accepté.")

    if df.empty:
        raise ValueError("Le fichier ne contient aucune donnée.")
    df.columns = [str(c) for c in df.columns]
    return df


# ------------------------------------------------------------------ outils
def colonnes_numeriques(df):
    return list(df.select_dtypes(include="number").columns)


def en_tableau(df, index=False):
    """DataFrame -> HTML (Pandas échappe le contenu, donc |safe est acceptable)."""
    return df.head(MAX_LIGNES_AFFICHEES).to_html(
        index=index, classes="tableau", border=0, na_rep=""
    )


def informations(df):
    return pd.DataFrame(
        {
            "Colonne": df.columns,
            "Type": df.dtypes.astype(str).values,
            "Valeurs non nulles": df.notna().sum().values,
            "Valeurs manquantes": df.isna().sum().values,
        }
    )


# ------------------------------------------------------------- statistiques
def calculer_statistiques(colonne):
    colonne = colonne.dropna()
    if colonne.empty:
        raise ValueError("Aucune donnée disponible.")
    if not pd.api.types.is_numeric_dtype(colonne):
        raise ValueError("Choisis une colonne numérique.")

    modes = colonne.mode().tolist()
    resultats = {
        "Nombre de valeurs": int(colonne.count()),
        "Moyenne": colonne.mean(),
        "Médiane": colonne.median(),
        "Mode": ", ".join(str(round(float(m), 4)) for m in modes),
        "Minimum": colonne.min(),
        "Maximum": colonne.max(),
        "Étendue": colonne.max() - colonne.min(),
        "Variance (ddof=0)": colonne.var(ddof=0),
        "Écart-type (ddof=0)": colonne.std(ddof=0),
        "Q1 (25 %)": colonne.quantile(0.25),
        "Q3 (75 %)": colonne.quantile(0.75),
        "Écart interquartile": colonne.quantile(0.75) - colonne.quantile(0.25),
    }
    # NumPy -> nombres Python arrondis pour l'affichage
    propres = []
    for nom, valeur in resultats.items():
        if isinstance(valeur, (int, str)):
            propres.append((nom, valeur))
        else:
            propres.append((nom, round(float(np.round(valeur, 4)), 4)))
    return propres


def frequences(colonne):
    tableau = colonne.value_counts(dropna=False).head(30).reset_index()
    tableau.columns = ["Valeur", "Effectif"]
    tableau["Fréquence (%)"] = (tableau["Effectif"] / len(colonne) * 100).round(2)
    return tableau


# ------------------------------------------------------- sélection / filtre
OPERATEURS = {
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
    "==": operator.eq,
    "!=": operator.ne,
}


def appliquer_selection(df, d):
    """Filtre, puis sélection de lignes (iloc), puis de colonnes. Rien n'est exécuté comme du code."""
    resultat = df

    if d.get("ignorer_manquants"):
        resultat = resultat.dropna()

    colonne, condition, valeur = d.get("colonne_filtre"), d.get("condition"), d.get("valeur")
    if colonne and condition and valeur not in (None, ""):
        serie = resultat[colonne]
        if condition == "contient":
            masque = serie.astype(str).str.contains(valeur, case=False, regex=False, na=False)
        elif pd.api.types.is_numeric_dtype(serie):
            try:
                nombre = float(valeur.replace(",", "."))
            except ValueError:
                raise ValueError(f"« {valeur} » n'est pas un nombre valide.")
            masque = OPERATEURS[condition](serie, nombre)
        else:
            if condition not in ("==", "!="):
                raise ValueError("Sur une colonne texte, utilise « égal à », « différent de » ou « contient ».")
            masque = OPERATEURS[condition](serie.astype(str), valeur)
        resultat = resultat.loc[masque]

    debut, fin = d.get("ligne_debut"), d.get("ligne_fin")
    if debut is not None and fin is not None and fin <= debut:
        raise ValueError("La dernière ligne doit être supérieure à la première.")
    if debut is not None or fin is not None:
        resultat = resultat.iloc[(debut or 0):fin]

    if d.get("colonnes"):
        resultat = resultat[list(d["colonnes"])]
    return resultat


# ------------------------------------------------------------- regroupement
def regrouper(df, colonne_groupe, colonne_valeur, fonction):
    if not pd.api.types.is_numeric_dtype(df[colonne_valeur]):
        raise ValueError("La colonne à calculer doit être numérique.")
    if df[colonne_groupe].nunique() > 200:
        raise ValueError("Trop de groupes différents (200 maximum).")
    return (
        df.groupby(colonne_groupe)[colonne_valeur]
        .agg(fonction)
        .round(4)
        .reset_index()
    )


# ---------------------------------------------------------------- graphiques
def _exiger_numerique(df, colonne, role):
    if not colonne:
        raise ValueError(f"Choisis la colonne {role}.")
    if not pd.api.types.is_numeric_dtype(df[colonne]):
        raise ValueError(f"La colonne {role} (« {colonne} ») doit être numérique.")


def _exiger_colonne(colonne, role):
    if not colonne:
        raise ValueError(f"Choisis la colonne {role}.")


def _limiter_categories(df, colonne):
    if df[colonne].nunique() > MAX_CATEGORIES:
        raise ValueError(
            f"« {colonne} » a plus de {MAX_CATEGORIES} valeurs différentes : graphique illisible."
        )


def creer_graphique(df, type_graphique, x=None, y=None):
    """Renvoie l'image PNG du graphique encodée en Base64."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    try:
        if type_graphique == "histogramme":
            _exiger_numerique(df, x, "X")
            sns.histplot(data=df, x=x, kde=True, ax=ax)
            ax.set_title(f"Distribution de {x}")
            ax.set_ylabel("Effectif")

        elif type_graphique == "densite":
            _exiger_numerique(df, x, "X")
            sns.kdeplot(data=df, x=x, fill=True, ax=ax)
            ax.set_title(f"Densité de {x}")

        elif type_graphique == "boxplot":
            _exiger_numerique(df, x, "X")
            if y:
                _limiter_categories(df, y)
                sns.boxplot(data=df, x=y, y=x, ax=ax)
                ax.set_title(f"{x} selon {y}")
            else:
                sns.boxplot(data=df, y=x, ax=ax)
                ax.set_title(f"Boxplot de {x}")

        elif type_graphique == "nuage":
            _exiger_numerique(df, x, "X")
            _exiger_numerique(df, y, "Y")
            sns.scatterplot(data=df, x=x, y=y, ax=ax)
            ax.set_title(f"{y} en fonction de {x}")

        elif type_graphique == "courbe":
            _exiger_colonne(x, "X")
            _exiger_numerique(df, y, "Y")
            sns.lineplot(data=df.sort_values(x), x=x, y=y, ax=ax)
            ax.set_title(f"{y} en fonction de {x}")

        elif type_graphique == "barres":
            _exiger_colonne(x, "X")
            _exiger_numerique(df, y, "Y")
            _limiter_categories(df, x)
            sns.barplot(data=df, x=x, y=y, errorbar=None, ax=ax)
            ax.set_title(f"Moyenne de {y} par {x}")

        elif type_graphique == "comptage":
            _exiger_colonne(x, "X")
            _limiter_categories(df, x)
            sns.countplot(data=df, x=x, ax=ax)
            ax.set_title(f"Effectifs de {x}")
            ax.set_ylabel("Effectif")

        elif type_graphique == "heatmap":
            correlations = df.corr(numeric_only=True)
            if correlations.shape[0] < 2:
                raise ValueError("Il faut au moins deux colonnes numériques.")
            sns.heatmap(correlations, annot=correlations.shape[0] <= 12, fmt=".2f",
                        cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
            ax.set_title("Matrice de corrélation")
        else:
            raise ValueError("Type de graphique inconnu.")

        ax.tick_params(axis="x", rotation=45)
        tampon = io.BytesIO()
        fig.savefig(tampon, format="png", bbox_inches="tight")
        return base64.b64encode(tampon.getvalue()).decode("utf-8")
    finally:
        plt.close(fig)



# ------------------------------------------------- graphique du tableau de bord
def graphique_simple(etiquettes, valeurs, titre, ylabel="Nombre d'analyses"):
    """Diagramme en barres (Seaborn) à partir de deux listes, renvoyé en Base64."""
    donnees = pd.DataFrame({"x": [str(e) for e in etiquettes], "y": valeurs})
    fig, ax = plt.subplots(figsize=(8, 4))
    try:
        sns.barplot(data=donnees, x="x", y="y", color="#6a2fd0", ax=ax)
        ax.set_title(titre)
        ax.set_xlabel("")
        ax.set_ylabel(ylabel)
        ax.tick_params(axis="x", rotation=45)
        tampon = io.BytesIO()
        fig.savefig(tampon, format="png", bbox_inches="tight")
        return base64.b64encode(tampon.getvalue()).decode("utf-8")
    finally:
        plt.close(fig)


def graphique_evolution(etiquettes, valeurs, titre):
    """Barres claires + courbe magenta (style de la maquette), renvoyé en Base64."""
    from matplotlib.ticker import MaxNLocator

    donnees = pd.DataFrame({"x": [str(e) for e in etiquettes], "y": valeurs})
    fig, ax = plt.subplots(figsize=(8, 3.6))
    try:
        sns.barplot(data=donnees, x="x", y="y", color="#c7d2fe", ax=ax)
        ax.plot(range(len(donnees)), donnees["y"], color="#d6007f", marker="o", linewidth=2)
        if titre:
            ax.set_title(titre, loc="left", fontsize=11, color="#0b1f5c")
        ax.set_xlabel("")
        ax.set_ylabel("")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.tick_params(axis="x", rotation=45)
        sns.despine(ax=ax)
        tampon = io.BytesIO()
        fig.savefig(tampon, format="png", bbox_inches="tight")
        return base64.b64encode(tampon.getvalue()).decode("utf-8")
    finally:
        plt.close(fig)
