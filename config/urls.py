from django.contrib import admin
from django.urls import include, path

from analyse.admin import tableau_de_bord

urlpatterns = [
    # doit être placé AVANT "admin/" pour ne pas être capturé par l'admin
    path("admin/tableau-de-bord/", admin.site.admin_view(tableau_de_bord), name="tableau_de_bord"),
    path("admin/", admin.site.urls),
    path("comptes/", include("django.contrib.auth.urls")),  # login, logout, mot de passe
    path("", include("analyse.urls")),
]
