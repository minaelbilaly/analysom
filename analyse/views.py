from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import services
from .forms import (ColonneForm, FichierForm, GraphiqueForm, InscriptionForm,
                    RegroupementForm, SelectionForm)
from .usage import analyses_par_jour
from .models import Analyse, Colonne, Dataset


def fichier_requis(vue):
    """Utilisateur connecté + jeu de données actif (à lui) chargé dans un DataFrame."""
    @wraps(vue)
    @login_required
    def enveloppe(request, *args, **kwargs):
        # querysets par utilisateur : on ne cherche que parmi SES jeux de données
        dataset = Dataset.objects.filter(
            user=request.user, pk=request.session.get("dataset_id")
        ).first()
        if dataset is None:
            messages.warning(request, "Importe d'abord un fichier (ou choisis-en un dans « Mes fichiers »).")
            return redirect("importer")
        try:
            df = services.lire_fichier(dataset.fichier)
        except Exception as erreur:
            messages.error(request, f"Erreur de lecture du fichier : {erreur}")
            return redirect("importer")
        if df is None:
            messages.warning(request, "Le fichier n'existe plus sur le serveur : importe-le de nouveau.")
            return redirect("importer")
        request.dataset = dataset
        return vue(request, df, *args, **kwargs)
    return enveloppe


def noter(request, outil):
    """Ajoute une ligne à l'historique de l'utilisateur."""
    Analyse.objects.create(user=request.user, dataset=request.dataset, outil=outil)


def activer(request, dataset):
    request.session["dataset_id"] = dataset.pk
    request.session["nom_original"] = dataset.nom_original


# ------------------------------------------------------------------ comptes
def inscription(request):
    if request.user.is_authenticated:
        return redirect("accueil")
    form = InscriptionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        utilisateur = form.save()
        login(request, utilisateur)
        messages.success(request, "Compte créé : bienvenue !")
        return redirect("accueil")
    return render(request, "registration/inscription.html", {"form": form})


def accueil(request):
    """Visiteur : page de présentation. Connecté : tableau de bord personnel."""
    if not request.user.is_authenticated:
        return render(request, "analyse/accueil.html")

    mes_datasets = Dataset.objects.filter(user=request.user)
    mes_analyses = Analyse.objects.filter(user=request.user)
    par_jour = analyses_par_jour(mes_analyses)
    contexte = {
        "nb_fichiers": mes_datasets.count(),
        "nb_analyses": mes_analyses.count(),
        "lignes_traitees": mes_datasets.aggregate(total=Sum("nb_lignes"))["total"] or 0,
        "analyses_aujourdhui": mes_analyses.filter(date__date=timezone.localdate()).count(),
        "recents": mes_datasets.annotate(nb_analyses=Count("analyses"))[:5],
        "graphique": services.graphique_evolution(
            [jour.strftime("%d/%m") for jour, _ in par_jour],
            [nombre for _, nombre in par_jour],
            "",
        ),
    }
    return render(request, "analyse/mon_tableau_bord.html", contexte)


@login_required
def importer(request):
    if request.method == "POST":
        form = FichierForm(request.POST, request.FILES)
        if form.is_valid():
            fichier = form.cleaned_data["fichier"]
            nouveau = services.sauvegarder_fichier(fichier)
            try:
                df = services.lire_fichier(nouveau)  # vérifie que le fichier est lisible
            except Exception as erreur:
                services.supprimer_fichier(nouveau)
                messages.error(request, f"Fichier illisible : {erreur}")
            else:
                dataset = Dataset.objects.create(
                    user=request.user, nom_original=fichier.name, fichier=nouveau,
                    nb_lignes=df.shape[0], nb_colonnes=df.shape[1],
                )
                Colonne.objects.bulk_create(
                    Colonne(dataset=dataset, nom=ligne["Colonne"], type=ligne["Type"],
                            valeurs_manquantes=int(ligne["Valeurs manquantes"]))
                    for _, ligne in services.informations(df).iterrows()
                )
                activer(request, dataset)
                messages.success(request, f"« {fichier.name} » importé avec succès.")
                return redirect("apercu")
    else:
        form = FichierForm()
    return render(request, "analyse/importer.html", {"form": form})


@login_required
def datasets(request):
    """Liste des fichiers de l'utilisateur connecté (et seulement les siens)."""
    liste = Dataset.objects.filter(user=request.user)
    return render(request, "analyse/datasets.html",
                  {"datasets": liste, "actif": request.session.get("dataset_id")})


@login_required
@require_POST
def choisir_dataset(request, pk):
    activer(request, get_object_or_404(Dataset, pk=pk, user=request.user))
    return redirect("apercu")


@login_required
@require_POST
def supprimer_dataset(request, pk):
    dataset = get_object_or_404(Dataset, pk=pk, user=request.user)
    if request.session.get("dataset_id") == dataset.pk:
        request.session.pop("dataset_id", None)
        request.session.pop("nom_original", None)
    dataset.delete()  # le fichier est supprimé aussi (signal post_delete)
    messages.success(request, "Fichier supprimé.")
    return redirect("datasets")


@login_required
def historique(request):
    analyses = Analyse.objects.filter(user=request.user).select_related("dataset")[:50]
    return render(request, "analyse/historique.html", {"analyses": analyses})


@fichier_requis
def apercu(request, df):
    contexte = {
        "nombre_lignes": df.shape[0],
        "nombre_colonnes": df.shape[1],
        "tableau": services.en_tableau(df),
        "infos": services.en_tableau(services.informations(df)),
    }
    noter(request, "apercu")
    return render(request, "analyse/apercu.html", contexte)


@fichier_requis
def statistiques(request, df):
    form = ColonneForm(request.GET or None, colonnes=list(df.columns))
    contexte = {"form": form}
    if form.is_valid():
        nom = form.cleaned_data["colonne"]
        colonne = df[nom]
        contexte["colonne"] = nom
        try:
            if nom in services.colonnes_numeriques(df):
                contexte["resultats"] = services.calculer_statistiques(colonne)
            else:
                messages.info(request, "Colonne non numérique : affichage des fréquences.")
            contexte["frequences"] = services.en_tableau(services.frequences(colonne))
            noter(request, "statistiques")
        except ValueError as erreur:
            messages.error(request, str(erreur))
    return render(request, "analyse/statistiques.html", contexte)


@fichier_requis
def selection(request, df):
    form = SelectionForm(request.GET or None, colonnes_df=list(df.columns))
    contexte = {"form": form}
    if form.is_valid():
        try:
            resultat = services.appliquer_selection(df, form.cleaned_data)
            contexte["tableau"] = services.en_tableau(resultat, index=True)
            contexte["total"] = len(resultat)
            contexte["limite"] = services.MAX_LIGNES_AFFICHEES
            noter(request, "selection")
        except (ValueError, KeyError) as erreur:
            messages.error(request, str(erreur))
    return render(request, "analyse/selection.html", contexte)


@fichier_requis
def regroupement(request, df):
    numeriques = services.colonnes_numeriques(df)
    if not numeriques:
        messages.warning(request, "Ce fichier ne contient aucune colonne numérique.")
    form = RegroupementForm(request.GET or None, colonnes=list(df.columns), numeriques=numeriques)
    contexte = {"form": form}
    if form.is_valid():
        d = form.cleaned_data
        try:
            resultat = services.regrouper(df, d["colonne_groupe"], d["colonne_valeur"], d["fonction"])
            contexte["tableau"] = services.en_tableau(resultat)
            noter(request, "regroupement")
        except ValueError as erreur:
            messages.error(request, str(erreur))
    return render(request, "analyse/regroupement.html", contexte)


@fichier_requis
def visualisation(request, df):
    form = GraphiqueForm(request.GET or None, colonnes=list(df.columns))
    contexte = {"form": form}
    if form.is_valid():
        d = form.cleaned_data
        try:
            contexte["graphique"] = services.creer_graphique(
                df, d["type_graphique"], d["x"] or None, d["y"] or None
            )
            noter(request, "visualisation")
        except ValueError as erreur:
            messages.error(request, str(erreur))
    return render(request, "analyse/visualisation.html", contexte)

