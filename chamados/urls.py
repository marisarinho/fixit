from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("entrar/", LoginView.as_view(), name="login"),
    path("sair/", LogoutView.as_view(), name="logout"),
    path("solicitante/", views.lista_chamados_solicitante, name="area_solicitante"),
    path("solicitante/novo/", views.abrir_chamado, name="abrir_chamado"),
    path(
        "solicitante/chamados/<int:chamado_id>/",
        views.detalhe_chamado_solicitante,
        name="detalhe_chamado_solicitante",
    ),
    path(
        "solicitante/chamados/<int:chamado_id>/cancelar/",
        views.cancelar_chamado,
        name="cancelar_chamado",
    ),
    path(
        "solicitante/chamados/<int:chamado_id>/comentar/",
        views.comentar_chamado,
        name="comentar_chamado",
    ),
    path(
        "solicitante/chamados/<int:chamado_id>/avaliar/",
        views.avaliar_chamado,
        name="avaliar_chamado",
    ),
    path("tecnico/", views.fila_tecnico, name="area_tecnico"),
    path("tecnico/atendimentos/", views.atendimentos_tecnico, name="atendimentos_tecnico"),
    path("tecnico/dashboard/", views.dashboard_tecnico, name="dashboard_tecnico"),
    path(
        "tecnico/chamados/<int:chamado_id>/assumir/", views.assumir_chamado, name="assumir_chamado"
    ),
    path(
        "tecnico/chamados/<int:chamado_id>/",
        views.detalhe_chamado_tecnico,
        name="detalhe_chamado_tecnico",
    ),
    path(
        "tecnico/chamados/<int:chamado_id>/atualizar/",
        views.atualizar_chamado_tecnico,
        name="atualizar_chamado_tecnico",
    ),
    path(
        "tecnico/chamados/<int:chamado_id>/concluir/",
        views.concluir_chamado_tecnico,
        name="concluir_chamado_tecnico",
    ),
    path("health/", views.health, name="health"),
]
