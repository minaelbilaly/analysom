import io

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

import tempfile

from .models import Analyse, Dataset

CSV = "Nom,Classe,Note\nAli,A,10\nSara,A,14\nOmar,B,16\nLina,B,20\nYassine,B,\n"


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class AnalyseTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("mina", password="motdepasse123")
        self.client.force_login(self.user)

    def importer(self, nom="test.csv", contenu=CSV):
        fichier = SimpleUploadedFile(nom, contenu.encode("utf-8"))
        return self.client.post(reverse("importer"), {"fichier": fichier})

    def test_accueil(self):
        self.assertEqual(self.client.get(reverse("accueil")).status_code, 200)

    def test_accueil_visiteur(self):
        self.client.logout()
        self.assertContains(self.client.get(reverse("accueil")), "Inscription")

    def test_tableau_de_bord_utilisateur(self):
        self.importer()
        self.client.get(reverse("apercu"))
        page = self.client.get(reverse("accueil"))
        self.assertEqual(page.context["nb_fichiers"], 1)
        self.assertEqual(page.context["nb_analyses"], 1)
        self.assertEqual(page.context["lignes_traitees"], 5)
        self.assertEqual(page.context["analyses_aujourdhui"], 1)
        self.assertContains(page, "test.csv")

    def test_tableau_de_bord_ne_compte_que_mes_donnees(self):
        autre = User.objects.create_user("omar", password="motdepasse123")
        Dataset.objects.create(user=autre, nom_original="x.csv", fichier="x.csv", nb_lignes=99, nb_colonnes=2)
        page = self.client.get(reverse("accueil"))
        self.assertEqual(page.context["nb_fichiers"], 0)
        self.assertEqual(page.context["lignes_traitees"], 0)

    def test_page_importer_zone_de_depot(self):
        self.assertContains(self.client.get(reverse("importer")), "Glissez-déposez")

    def test_redirection_sans_fichier(self):
        self.assertRedirects(self.client.get(reverse("apercu")), reverse("importer"))

    def test_connexion_obligatoire(self):
        self.client.logout()
        reponse = self.client.get(reverse("apercu"))
        self.assertRedirects(reponse, reverse("login") + "?next=" + reverse("apercu"))

    def test_import_csv_et_apercu(self):
        self.assertRedirects(self.importer(), reverse("apercu"))
        page = self.client.get(reverse("apercu"))
        self.assertContains(page, "Ali")
        self.assertEqual(page.context["nombre_lignes"], 5)
        self.assertEqual(page.context["nombre_colonnes"], 3)

    def test_import_txt_point_virgule(self):
        self.importer("t.txt", CSV.replace(",", ";"))
        self.assertEqual(self.client.get(reverse("apercu")).context["nombre_colonnes"], 3)

    def test_format_refuse(self):
        reponse = self.importer("a.pdf")
        self.assertContains(reponse, "Format non accepté")

    def test_statistiques(self):
        self.importer()
        page = self.client.get(reverse("statistiques"), {"colonne": "Note"})
        stats = dict(page.context["resultats"])
        self.assertEqual(stats["Moyenne"], 15.0)
        self.assertEqual(stats["Médiane"], 15.0)
        self.assertEqual(stats["Étendue"], 10.0)
        self.assertEqual(stats["Variance (ddof=0)"], 13.0)

    def test_filtre(self):
        self.importer()
        page = self.client.get(reverse("selection"),
                               {"colonne_filtre": "Note", "condition": ">", "valeur": "12"})
        self.assertEqual(page.context["total"], 3)

    def test_regroupement(self):
        self.importer()
        page = self.client.get(reverse("regroupement"),
                               {"colonne_groupe": "Classe", "colonne_valeur": "Note", "fonction": "mean"})
        self.assertContains(page, "12.0")

    def test_graphiques(self):
        self.importer()
        for type_graphique, x, y in [("histogramme", "Note", ""), ("barres", "Classe", "Note"),
                                     ("comptage", "Classe", ""), ("boxplot", "Note", "Classe"),
                                     ("densite", "Note", "")]:
            page = self.client.get(reverse("visualisation"),
                                   {"type_graphique": type_graphique, "x": x, "y": y})
            self.assertIn("graphique", page.context, type_graphique)

    def test_graphique_invalide(self):
        self.importer()
        page = self.client.get(reverse("visualisation"),
                               {"type_graphique": "histogramme", "x": "Nom", "y": ""})
        self.assertNotIn("graphique", page.context)
        self.assertContains(page, "doit être numérique")


    # ----------------------------------------------------- comptes et historique
    def test_inscription(self):
        self.client.logout()
        reponse = self.client.post(reverse("inscription"), {
            "username": "sara", "email": "sara@example.com",
            "password1": "UnMotDePasse!2026", "password2": "UnMotDePasse!2026"})
        self.assertRedirects(reponse, reverse("accueil"))
        self.assertTrue(User.objects.filter(username="sara", email="sara@example.com").exists())

    def test_inscription_exige_un_email_unique(self):
        self.client.logout()
        donnees = {"username": "sara", "password1": "UnMotDePasse!2026", "password2": "UnMotDePasse!2026"}
        self.assertFalse(self.client.post(reverse("inscription"), donnees).status_code == 302)  # sans e-mail
        self.user.email = "mina@example.com"
        self.user.save()
        reponse = self.client.post(reverse("inscription"), {**donnees, "email": "MINA@example.com"})
        self.assertContains(reponse, "existe déjà")

    def test_deconnexion(self):
        self.client.post(reverse("logout"))
        self.assertRedirects(self.client.get(reverse("apercu")),
                             reverse("login") + "?next=" + reverse("apercu"))

    def test_reinitialisation_mot_de_passe(self):
        from django.core import mail
        self.client.logout()
        self.user.email = "mina@example.com"
        self.user.save()
        self.client.post(reverse("password_reset"), {"email": "mina@example.com"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/comptes/reset/", mail.outbox[0].body)

    def test_import_cree_dataset_et_colonnes(self):
        self.importer()
        dataset = Dataset.objects.get(user=self.user)
        self.assertEqual((dataset.nb_lignes, dataset.nb_colonnes), (5, 3))
        self.assertEqual(dataset.colonnes.count(), 3)
        self.assertEqual(dataset.colonnes.get(nom="Note").valeurs_manquantes, 1)

    def test_historique(self):
        self.importer()
        self.client.get(reverse("apercu"))
        self.client.get(reverse("statistiques"), {"colonne": "Note"})
        self.assertEqual(Analyse.objects.filter(user=self.user).count(), 2)
        self.assertContains(self.client.get(reverse("historique")), "Statistiques")

    def test_un_utilisateur_ne_voit_pas_les_fichiers_d_un_autre(self):
        self.importer()
        dataset = Dataset.objects.get(user=self.user)
        autre = User.objects.create_user("omar", password="motdepasse123")
        self.client.force_login(autre)
        self.assertEqual(self.client.post(reverse("choisir_dataset", args=[dataset.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("supprimer_dataset", args=[dataset.pk])).status_code, 404)
        self.assertContains(self.client.get(reverse("datasets")), "Aucun fichier pour le moment")
        # même en forçant la session, le fichier d'un autre n'est pas chargé
        session = self.client.session
        session["dataset_id"] = dataset.pk
        session.save()
        self.assertRedirects(self.client.get(reverse("apercu")), reverse("importer"))

    def test_suppression_efface_le_fichier(self):
        from . import services
        self.importer()
        dataset = Dataset.objects.get(user=self.user)
        chemin = services.dossier_uploads() / dataset.fichier
        self.assertTrue(chemin.exists())
        self.client.post(reverse("supprimer_dataset", args=[dataset.pk]))
        self.assertFalse(chemin.exists())

    # ------------------------------------------------------------- admin
    def test_admin_export_csv_et_apercu(self):
        self.importer()
        admin = User.objects.create_superuser("root", "r@example.com", "motdepasse123")
        self.client.force_login(admin)
        dataset = Dataset.objects.get(user=self.user)
        reponse = self.client.post(reverse("admin:analyse_dataset_changelist"), {
            "action": "exporter_csv", "_selected_action": [dataset.pk]})
        self.assertEqual(reponse["Content-Type"].split(";")[0], "text/csv")
        self.assertIn("test.csv", reponse.content.decode("utf-8"))
        page = self.client.get(reverse("admin:analyse_dataset_change", args=[dataset.pk]))
        self.assertContains(page, "Ali")           # aperçu en lecture seule
        self.assertContains(page, "Valeurs manquantes")  # inline des colonnes

    def test_tableau_de_bord(self):
        self.importer()
        self.client.get(reverse("apercu"))
        admin = User.objects.create_superuser("root", "r@example.com", "motdepasse123")
        self.client.force_login(admin)
        page = self.client.get(reverse("tableau_de_bord"))
        self.assertEqual(page.status_code, 200)
        self.assertEqual(page.context["nb_analyses"], 1)
        self.assertEqual(page.context["par_outil"], [("Aperçu", 1)])
        self.assertIn("graphique_jours", page.context)

    def test_tableau_de_bord_reserve_aux_admins(self):
        reponse = self.client.get(reverse("tableau_de_bord"))  # utilisateur normal
        self.assertEqual(reponse.status_code, 302)
        self.assertIn("/admin/login/", reponse["Location"])
