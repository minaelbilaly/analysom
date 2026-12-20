"""Statistiques d'usage (requêtes d'agrégation), utilisées par le tableau de bord."""
from datetime import timedelta

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone


def analyses_par_jour(queryset, jours=14):
    """Nombre d'analyses par jour sur les N derniers jours (0 si aucune activité)."""
    debut = timezone.localdate() - timedelta(days=jours - 1)
    lignes = (
        queryset.filter(date__date__gte=debut)
        .annotate(jour=TruncDate("date"))
        .values("jour")
        .annotate(nombre=Count("id"))
        .order_by("jour")
    )
    compte = {ligne["jour"]: ligne["nombre"] for ligne in lignes}
    jours_liste = [debut + timedelta(days=i) for i in range(jours)]
    return [(jour, compte.get(jour, 0)) for jour in jours_liste]
