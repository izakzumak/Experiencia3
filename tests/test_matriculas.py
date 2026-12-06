"""RF02 e RF03: cadastro, consentimento e alerta de duplicidade."""
from datetime import date, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from ong.models import Crianca
from ong.normalizacao import normalizar_nome

pytestmark = pytest.mark.django_db


def dados(turma, **extra):
    base = {
        "nome_crianca": "Ana Lima", "data_nascimento": "12/03/2016", "nome_responsavel": "Rosana Lima",
        "telefone": "(24) 90000-0000", "parentesco": "mãe", "turma": turma.pk, "consentimento": "on",
    }
    base.update(extra)
    return base


def test_normalizacao_ignora_acento_caixa_e_espacos():
    assert normalizar_nome("  ÂNA   Lima ") == "ana lima"


def test_cadastro_valido_cria_crianca_e_matricula(entrar, gestor, turma):
    resposta = entrar(gestor).post(reverse("matricula_nova"), dados(turma))
    assert resposta.status_code == 302
    crianca = Crianca.objects.get()
    assert crianca.matriculas.filter(turma=turma, status="ativa").exists()
    assert crianca.responsavel.consentimento_dados


def test_sem_consentimento_nada_e_gravado(entrar, gestor, turma):
    corpo = dados(turma)
    corpo.pop("consentimento")
    resposta = entrar(gestor).post(reverse("matricula_nova"), corpo)
    assert resposta.status_code == 200
    assert "Marque a autorização do responsável." in resposta.content.decode()
    assert Crianca.objects.count() == 0


def test_campo_obrigatorio_vazio_nao_grava(entrar, gestor, turma):
    resposta = entrar(gestor).post(reverse("matricula_nova"), dados(turma, nome_crianca=""))
    assert resposta.status_code == 200
    assert Crianca.objects.count() == 0


def test_data_de_nascimento_futura_e_recusada(entrar, gestor, turma):
    futura = (timezone.localdate() + timedelta(days=5)).strftime("%d/%m/%Y")
    resposta = entrar(gestor).post(reverse("matricula_nova"), dados(turma, data_nascimento=futura))
    assert "não pode ser futura" in resposta.content.decode()
    assert Crianca.objects.count() == 0


def test_duplicidade_exibe_alerta_e_nao_grava(entrar, gestor, turma):
    client = entrar(gestor)
    client.post(reverse("matricula_nova"), dados(turma))
    resposta = client.post(reverse("matricula_nova"), dados(turma, nome_crianca="ana  LIMA"))
    html = resposta.content.decode()
    assert "Criança já cadastrada" in html
    assert Crianca.objects.count() == 1


def test_duplicidade_com_confirmacao_do_gestor_grava_homonimo(entrar, gestor, turma):
    client = entrar(gestor)
    client.post(reverse("matricula_nova"), dados(turma))
    corpo = dados(turma, confirmar_duplicidade="1")
    resposta = client.post(reverse("matricula_nova"), corpo)
    assert resposta.status_code == 302
    assert Crianca.objects.count() == 2
