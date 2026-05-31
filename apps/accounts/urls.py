from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("connexion/", views.AppLoginView.as_view(), name="login"),
    path("deconnexion/", views.AppLogoutView.as_view(), name="logout"),
    path("profil/", views.ProfileView.as_view(), name="profile"),
    path("mot-de-passe/", views.change_password, name="password_change"),
    path("mot-de-passe/<int:pk>/", views.change_password, name="password_change_user"),
    path("utilisateurs/", views.UserListView.as_view(), name="user_list"),
    path("utilisateurs/nouveau/", views.UserCreateView.as_view(), name="user_create"),
    path("utilisateurs/<int:pk>/modifier/", views.UserUpdateView.as_view(), name="user_update"),
]
