from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("entrar/", LoginView.as_view(), name="login"),
    path("sair/", LogoutView.as_view(), name="logout"),
    path("solicitante/", views.area, {"grupo": views.SOLICITANTE}, name="area_solicitante"),
    path("tecnico/", views.area, {"grupo": views.TECNICO}, name="area_tecnico"),
    path("health/", views.health, name="health"),
]
