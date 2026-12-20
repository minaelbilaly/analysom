from pathlib import Path

from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

EXTENSIONS_ACCEPTEES = {".csv", ".txt", ".xlsx"}


def _choix(colonnes, vide=False):
    choix = [(c, c) for c in colonnes]
    return [("", "— aucune —")] + choix if vide else choix


class FichierForm(forms.Form):
    fichier = forms.FileField(
        label="Fichier CSV, TXT ou Excel (.xlsx)",
        widget=forms.ClearableFileInput(attrs={"accept": ".csv,.txt,.xlsx"}),
    )

    def clean_fichier(self):
        fichier = self.cleaned_data["fichier"]
        extension = Path(fichier.name).suffix.lower()
        if extension not in EXTENSIONS_ACCEPTEES:
            raise forms.ValidationError("Format non accepté. Utilise .csv, .txt ou .xlsx.")
        if fichier.size > settings.TAILLE_MAX_FICHIER:
            raise forms.ValidationError("Fichier trop volumineux (10 Mo maximum).")
        return fichier


class InscriptionForm(UserCreationForm):
    """Inscription : l'e-mail est demandé pour pouvoir réinitialiser le mot de passe."""
    email = forms.EmailField(label="Adresse e-mail")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Un compte existe déjà avec cette adresse e-mail.")
        return email


class ColonneForm(forms.Form):
    colonne = forms.ChoiceField(label="Colonne à analyser")

    def __init__(self, *args, colonnes=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["colonne"].choices = _choix(colonnes)


class SelectionForm(forms.Form):
    CONDITIONS = [
        ("", "— aucune —"),
        (">", "supérieur à"),
        (">=", "supérieur ou égal à"),
        ("<", "inférieur à"),
        ("<=", "inférieur ou égal à"),
        ("==", "égal à"),
        ("!=", "différent de"),
        ("contient", "contient (texte)"),
    ]

    colonne_filtre = forms.ChoiceField(label="Colonne de filtrage", required=False)
    condition = forms.ChoiceField(label="Condition", choices=CONDITIONS, required=False)
    valeur = forms.CharField(label="Valeur", required=False)
    ligne_debut = forms.IntegerField(label="Première ligne (à partir de 0)", min_value=0, required=False)
    ligne_fin = forms.IntegerField(label="Dernière ligne (exclue)", min_value=1, required=False)
    colonnes = forms.MultipleChoiceField(
        label="Colonnes à afficher (aucune = toutes)",
        required=False,
        widget=forms.SelectMultiple(attrs={"size": 8}),
    )
    ignorer_manquants = forms.BooleanField(
        label="Ignorer les lignes contenant des valeurs manquantes (aperçu seulement)",
        required=False,
    )

    def __init__(self, *args, colonnes_df=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["colonne_filtre"].choices = _choix(colonnes_df, vide=True)
        self.fields["colonnes"].choices = _choix(colonnes_df)


class RegroupementForm(forms.Form):
    FONCTIONS = [
        ("mean", "Moyenne"),
        ("median", "Médiane"),
        ("sum", "Somme"),
        ("min", "Minimum"),
        ("max", "Maximum"),
        ("count", "Effectif"),
    ]

    colonne_groupe = forms.ChoiceField(label="Regrouper par")
    colonne_valeur = forms.ChoiceField(label="Colonne numérique à calculer")
    fonction = forms.ChoiceField(label="Calcul", choices=FONCTIONS)

    def __init__(self, *args, colonnes=(), numeriques=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["colonne_groupe"].choices = _choix(colonnes)
        self.fields["colonne_valeur"].choices = _choix(numeriques)


class GraphiqueForm(forms.Form):
    TYPES = [
        ("histogramme", "Histogramme (X numérique)"),
        ("densite", "Densité KDE (X numérique)"),
        ("boxplot", "Boxplot (X numérique, Y catégorie facultative)"),
        ("nuage", "Nuage de points (X et Y numériques)"),
        ("courbe", "Courbe (X quelconque, Y numérique)"),
        ("barres", "Diagramme en barres (X catégorie, Y numérique = moyenne)"),
        ("comptage", "Diagramme de comptage (X catégorie)"),
        ("heatmap", "Heatmap des corrélations (aucune colonne)"),
    ]

    type_graphique = forms.ChoiceField(label="Type de graphique", choices=TYPES)
    x = forms.ChoiceField(label="Colonne X", required=False)
    y = forms.ChoiceField(label="Colonne Y", required=False)

    def __init__(self, *args, colonnes=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["x"].choices = _choix(colonnes, vide=True)
        self.fields["y"].choices = _choix(colonnes, vide=True)

