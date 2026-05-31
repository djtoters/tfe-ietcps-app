from django.urls import path

from . import views

app_name = "documents"

urlpatterns = [
    path("", views.DocumentListView.as_view(), name="list"),
    path("nouveau/", views.DocumentCreateView.as_view(), name="create"),
    path("<int:pk>/", views.DocumentDetailView.as_view(), name="detail"),
    path("<int:pk>/modifier/", views.DocumentUpdateView.as_view(), name="update"),
    path("<int:pk>/supprimer/", views.DocumentDeleteView.as_view(), name="delete"),
    path("<int:pk>/version/", views.add_version, name="add_version"),
]
