from django.urls import path

from . import views

app_name = "incidents"

urlpatterns = [
    path("", views.IncidentListView.as_view(), name="incident_list"),
    path("nouveau/", views.IncidentCreateView.as_view(), name="incident_create"),
    path("<int:pk>/", views.IncidentDetailView.as_view(), name="incident_detail"),
    path("<int:pk>/modifier/", views.IncidentUpdateView.as_view(), name="incident_update"),
    path("<int:pk>/supprimer/", views.IncidentDeleteView.as_view(), name="incident_delete"),
    path("<int:pk>/commentaire/", views.add_comment, name="incident_comment"),
    path("<int:pk>/statut/", views.change_status, name="incident_status"),
    path("<int:pk>/assigner/", views.assign_incident, name="incident_assign"),
    path("<int:pk>/piece-jointe/", views.add_attachment, name="incident_attachment"),
    path("problemes/", views.ProblemListView.as_view(), name="problem_list"),
    path("problemes/nouveau/", views.ProblemCreateView.as_view(), name="problem_create"),
    path("problemes/<int:pk>/", views.ProblemDetailView.as_view(), name="problem_detail"),
    path("problemes/<int:pk>/modifier/", views.ProblemUpdateView.as_view(), name="problem_update"),
    path("problemes/<int:pk>/supprimer/", views.ProblemDeleteView.as_view(), name="problem_delete"),
]
