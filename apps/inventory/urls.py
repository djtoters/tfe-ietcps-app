from django.urls import path

from . import views

app_name = "inventory"

urlpatterns = [
    path("equipements/", views.EquipmentListView.as_view(), name="equipment_list"),
    path("equipements/nouveau/", views.EquipmentCreateView.as_view(), name="equipment_create"),
    path("equipements/<int:pk>/", views.EquipmentDetailView.as_view(), name="equipment_detail"),
    path("equipements/<int:pk>/modifier/", views.EquipmentUpdateView.as_view(), name="equipment_update"),
    path("equipements/<int:pk>/supprimer/", views.EquipmentDeleteView.as_view(), name="equipment_delete"),
    path("services/", views.ServiceListView.as_view(), name="service_list"),
    path("services/nouveau/", views.ServiceCreateView.as_view(), name="service_create"),
    path("services/<int:pk>/", views.ServiceDetailView.as_view(), name="service_detail"),
    path("services/<int:pk>/modifier/", views.ServiceUpdateView.as_view(), name="service_update"),
    path("services/<int:pk>/supprimer/", views.ServiceDeleteView.as_view(), name="service_delete"),
]
