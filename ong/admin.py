from django.contrib import admin

from .models import Crianca, Matricula, Presenca, Responsavel, Turma

admin.site.register(Responsavel)
admin.site.register(Turma)
admin.site.register(Matricula)


@admin.register(Crianca)
class CriancaAdmin(admin.ModelAdmin):
    list_display = ("nome", "data_nascimento", "responsavel", "ativa")
    search_fields = ("nome",)


@admin.register(Presenca)
class PresencaAdmin(admin.ModelAdmin):
    list_display = ("matricula", "data_aula", "situacao", "registrado_por")
    list_filter = ("data_aula", "situacao")
