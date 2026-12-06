from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("chamada/", views.chamada_turmas, name="chamada_turmas"),
    path("chamada/<int:turma_id>/", views.chamada, name="chamada"),
    path("matricula/nova/", views.matricula_nova, name="matricula_nova"),
    path("criancas/<int:pk>/", views.crianca_ficha, name="crianca_ficha"),
    path("relatorio/", views.relatorio, name="relatorio"),
]
