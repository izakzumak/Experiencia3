"""Cria dados FICTÍCIOS para demonstração e testes manuais. Nunca use dados reais de crianças."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from contas.models import Usuario
from ong.models import Crianca, Matricula, Presenca, Responsavel, Turma


class Command(BaseCommand):
    help = "Cria usuários, turma, crianças e presenças fictícios."

    def add_arguments(self, parser):
        parser.add_argument("--senha", required=True, help="Senha dos dois usuários de demonstração (mín. 10 caracteres).")

    def handle(self, *args, **opcoes):
        hoje = timezone.localdate()
        gestora, _ = Usuario.objects.get_or_create(
            email="gestora@exemplo.org", defaults={"nome": "Renata Alves", "perfil": "gestor"}
        )
        professora, _ = Usuario.objects.get_or_create(
            email="professora@exemplo.org", defaults={"nome": "Marina Souza", "perfil": "professor"}
        )
        for usuario in (gestora, professora):
            usuario.set_password(opcoes["senha"])
            usuario.save()

        turma, _ = Turma.objects.get_or_create(
            nome="Reforço", turno="manha", ano_letivo=hoje.year, defaults={"professor": professora}
        )
        fictos = [
            ("Ana Lima", "2016-03-12"), ("Bruno Martins", "2015-08-02"), ("Carla Pires", "2016-01-25"),
            ("Davi Santos", "2014-11-30"), ("Eduarda Rocha", "2015-05-18"),
        ]
        matriculas = []
        for nome, nascimento in fictos:
            crianca = Crianca.objects.filter(nome=nome).first()
            if not crianca:
                resp = Responsavel.objects.create(
                    nome=f"Responsável de {nome.split()[0]}", telefone="(24) 90000-0000",
                    parentesco="mãe", consentimento_dados=True, data_consentimento=hoje,
                )
                crianca = Crianca.objects.create(nome=nome, data_nascimento=nascimento, responsavel=resp)
            matricula, _ = Matricula.objects.get_or_create(crianca=crianca, turma=turma, status="ativa")
            matriculas.append(matricula)

        for dias in (1, 2, 3):
            dia = hoje - timedelta(days=dias)
            for i, matricula in enumerate(matriculas):
                situacao = "falta" if (i + dias) % 4 == 0 else "presente"
                Presenca.objects.update_or_create(
                    matricula=matricula, data_aula=dia, defaults={"situacao": situacao, "registrado_por": professora}
                )
        self.stdout.write(self.style.SUCCESS("Dados fictícios criados. Entre com gestora@exemplo.org ou professora@exemplo.org."))
