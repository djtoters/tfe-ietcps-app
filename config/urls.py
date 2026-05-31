"""Routage principal de l'application TFE-IETCPS."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.dashboard.urls")),
    path("comptes/", include("apps.accounts.urls")),
    path("inventaire/", include("apps.inventory.urls")),
    path("incidents/", include("apps.incidents.urls")),
    path("documents/", include("apps.documents.urls")),
    path("audit/", include("apps.audit.urls")),
]

# Service des fichiers médias en développement uniquement.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Personnalisation de l'en-tête de l'admin Django.
admin.site.site_header = "Administration — Exploitation Infrastructure TFE-IETCPS"
admin.site.site_title = "TFE-IETCPS Admin"
admin.site.index_title = "Gestion de l'exploitation de l'infrastructure"
