import csv

from django.contrib import admin
from django.db.models import Avg, Count
from django.http import HttpResponse
from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.utils.safestring import mark_safe

from . import services
from .usage import analyses_par_jour
from .models import Analyse, Colonne, Dataset

admin.site.site_header = "Administration — Analyse de données"
admin.site.index_template = "analyse/admin_index.html"


class ColonneInline(admin.TabularInline):
    """Les colonnes du jeu de données, affichées dans sa page (lecture seule)."""
    model = Colonne
    extra = 0
    can_delete = False
    readonly_fields = ("nom", "type", "valeurs_manquantes")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ("nom_original", "user", "nb_lignes", "nb_colonnes", "date_import")
    list_filter = ("date_import", "user")
    search_fields = ("nom_original", "user__username")
    inlines = [ColonneInline]
    readonly_fields = ("user", "nom_original", "fichier", "nb_lignes", "nb_colonnes",
                       "date_import", "apercu_lignes")
    fields = readonly_fields
    actions = ["exporter_csv"]

    def has_add_permission(self, request):
        return False

    @admin.display(description="Aperçu (5 premières lignes)")
    def apercu_lignes(self, obj):
        try:
            df = services.lire_fichier(obj.fichier)
        except Exception as erreur:
            return f"Fichier illisible : {erreur}"
        if df is None:
            return "Fichier introuvable sur le disque."
        # Pandas échappe le contenu des cellules : on peut l'afficher comme HTML
        return mark_safe(services.en_tableau(df.head(5)))

    @admin.action(description="Exporter la sélection en CSV")
    def exporter_csv(self, request, queryset):
        reponse = HttpResponse(content_type="text/csv; charset=utf-8")
        reponse["Content-Disposition"] = 'attachment; filename="jeux_de_donnees.csv"'
        reponse.write("\ufeff")  # pour qu'Excel lise bien les accents
        ecrivain = csv.writer(reponse, delimiter=";")
        ecrivain.writerow(["Fichier", "Utilisateur", "Lignes", "Colonnes", "Date d'import"])
        for d in queryset.select_related("user"):
            ecrivain.writerow([d.nom_original, d.user.username, d.nb_lignes, d.nb_colonnes,
                               timezone.localtime(d.date_import).strftime("%Y-%m-%d %H:%M")])
        return reponse


@admin.register(Analyse)
class AnalyseAdmin(admin.ModelAdmin):
    list_display = ("date", "user", "outil", "dataset")
    list_filter = ("outil", "date")
    search_fields = ("user__username", "dataset__nom_original")
    date_hierarchy = "date"


# ------------------------------------------------------- tableau de bord
def tableau_de_bord(request):
    """Statistiques d'usage calculées avec des requêtes d'agrégation (Count, Avg)."""
    User = get_user_model()
    par_jour = analyses_par_jour(Analyse.objects.all())
    noms_outils = dict(Analyse.OUTILS)
    par_outil = [
        (noms_outils[ligne["outil"]], ligne["nombre"])
        for ligne in Analyse.objects.values("outil").annotate(nombre=Count("id")).order_by("-nombre")
    ]
    contexte = {
        **admin.site.each_context(request),
        "title": "Tableau de bord",
        "nb_utilisateurs": User.objects.count(),
        "nb_datasets": Dataset.objects.count(),
        "nb_analyses": Analyse.objects.count(),
        "moyenne_lignes": Dataset.objects.aggregate(m=Avg("nb_lignes"))["m"],
        "par_jour": [(jour, n) for jour, n in par_jour if n],
        "par_outil": par_outil,
        "meilleurs_utilisateurs": User.objects.annotate(nombre=Count("analyses"))
                                      .filter(nombre__gt=0).order_by("-nombre")[:5],
        "recents": User.objects.order_by("-date_joined")[:5],
    }
    contexte["graphique_jours"] = services.graphique_evolution(
        [jour.strftime("%d/%m") for jour, _ in par_jour],
        [n for _, n in par_jour],
        "",
    )
    if par_outil:
        contexte["graphique_outils"] = services.graphique_simple(
            [nom for nom, _ in par_outil], [n for _, n in par_outil], ""
        )
    return render(request, "analyse/tableau_bord.html", contexte)
