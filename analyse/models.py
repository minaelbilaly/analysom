from django.conf import settings
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver

from . import services


class Dataset(models.Model):
    """Un fichier importé par un utilisateur (jeu de données)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="datasets", verbose_name="utilisateur")
    nom_original = models.CharField("nom du fichier", max_length=255)
    fichier = models.CharField("nom stocké", max_length=100)
    date_import = models.DateTimeField("date d'import", auto_now_add=True)
    nb_lignes = models.PositiveIntegerField("lignes")
    nb_colonnes = models.PositiveIntegerField("colonnes")

    class Meta:
        ordering = ["-date_import"]
        verbose_name = "jeu de données"
        verbose_name_plural = "jeux de données"

    def __str__(self):
        return self.nom_original


class Colonne(models.Model):
    """Une colonne d'un jeu de données (type et valeurs manquantes)."""
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name="colonnes")
    nom = models.CharField(max_length=255)
    type = models.CharField("type Pandas", max_length=50)
    valeurs_manquantes = models.PositiveIntegerField("valeurs manquantes", default=0)

    class Meta:
        verbose_name = "colonne"
        verbose_name_plural = "colonnes"

    def __str__(self):
        return self.nom


class Analyse(models.Model):
    """Historique : une ligne à chaque utilisation d'un outil."""
    OUTILS = [
        ("apercu", "Aperçu"),
        ("statistiques", "Statistiques"),
        ("selection", "Sélection / filtrage"),
        ("regroupement", "Regroupement"),
        ("visualisation", "Graphiques"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="analyses", verbose_name="utilisateur")
    dataset = models.ForeignKey(Dataset, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name="analyses", verbose_name="jeu de données")
    outil = models.CharField(max_length=20, choices=OUTILS)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        verbose_name = "analyse"
        verbose_name_plural = "analyses (historique)"

    def __str__(self):
        return f"{self.user} - {self.get_outil_display()}"


@receiver(post_delete, sender=Dataset)
def supprimer_fichier_du_disque(sender, instance, **kwargs):
    """Quand un jeu de données est supprimé (site ou admin), le fichier disparaît aussi."""
    services.supprimer_fichier(instance.fichier)
