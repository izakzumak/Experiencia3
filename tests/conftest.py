from datetime import date, timedelta

import pytest
from django.utils import timezone

from contas.models import Usuario
from ong.models import Crianca, Matricula, Responsavel, Turma

SENHA = "senha-de-teste-123"  # usada só nos testes, com usuários descartáveis


@pytest.fixture
def gestor(db):
    return Usuario.objects.create_user("gestora@exemplo.org", SENHA, nome="Renata Alves", perfil="gestor")


@pytest.fixture
def professor(db):
    return Usuario.objects.create_user("professora@exemplo.org", SENHA, nome="Marina Souza", perfil="professor")


@pytest.fixture
def outro_professor(db):
    return Usuario.objects.create_user("outro@exemplo.org", SENHA, nome="Paulo Dias", perfil="professor")


@pytest.fixture
def turma(professor):
    return Turma.objects.create(nome="Reforço", turno="manha", ano_letivo=timezone.localdate().year, professor=professor)


@pytest.fixture
def turma_alheia(outro_professor):
    return Turma.objects.create(nome="Artes", turno="tarde", ano_letivo=timezone.localdate().year, professor=outro_professor)


def criar_matricula(turma, nome, nascimento=date(2016, 3, 12)):
    resp = Responsavel.objects.create(
        nome="Responsável Fictício", telefone="(24) 90000-0000", parentesco="mãe",
        consentimento_dados=True, data_consentimento=timezone.localdate(),
    )
    crianca = Crianca.objects.create(nome=nome, data_nascimento=nascimento, responsavel=resp)
    return Matricula.objects.create(crianca=crianca, turma=turma)


@pytest.fixture
def matriculas(turma):
    return [criar_matricula(turma, n) for n in ("Ana Lima", "Bruno Martins", "Carla Pires")]


@pytest.fixture
def entrar(client):
    def _entrar(usuario):
        client.force_login(usuario, backend="django.contrib.auth.backends.ModelBackend")
        return client

    return _entrar


@pytest.fixture
def ontem():
    return timezone.localdate() - timedelta(days=1)
