from django.urls import path

from . import views

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("inscription/", views.inscription, name="inscription"),
    path("fichiers/", views.datasets, name="datasets"),
    path("fichiers/<int:pk>/choisir/", views.choisir_dataset, name="choisir_dataset"),
    path("fichiers/<int:pk>/supprimer/", views.supprimer_dataset, name="supprimer_dataset"),
    path("historique/", views.historique, name="historique"),
    path("importer/", views.importer, name="importer"),
    path("apercu/", views.apercu, name="apercu"),
    path("statistiques/", views.statistiques, name="statistiques"),
    path("selection/", views.selection, name="selection"),
    path("regroupement/", views.regroupement, name="regroupement"),
    path("visualisation/", views.visualisation, name="visualisation"),
]

