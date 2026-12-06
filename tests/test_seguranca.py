"""RNF01 e RNF02: autenticação, hash de senha, autorização, XSS e bloqueio por tentativas."""
import pytest
from django.urls import reverse

from contas.models import Usuario
from tests.conftest import SENHA, criar_matricula

pytestmark = pytest.mark.django_db


def test_senha_guardada_apenas_como_hash_pbkdf2(gestor):
    assert gestor.password.startswith("pbkdf2_sha256$")
    assert SENHA not in gestor.password


def test_login_valido_entra_e_invalido_e_recusado(client, gestor):
    resposta = client.post(reverse("login"), {"username": gestor.email, "password": SENHA})
    assert resposta.status_code == 302
    client.logout()
    resposta = client.post(reverse("login"), {"username": gestor.email, "password": "errada"})
    assert resposta.status_code == 200
    assert "incorretos" in resposta.content.decode()


def test_sexta_tentativa_errada_e_bloqueada(client, gestor):
    for _ in range(5):
        client.post(reverse("login"), {"username": gestor.email, "password": "errada"})
    resposta = client.post(reverse("login"), {"username": gestor.email, "password": SENHA})
    assert resposta.status_code == 429


@pytest.mark.parametrize("nome_url", ["inicio", "chamada_turmas", "matricula_nova", "relatorio"])
def test_acesso_sem_login_redireciona(client, nome_url):
    resposta = client.get(reverse(nome_url))
    assert resposta.status_code == 302
    assert reverse("login") in resposta.url


def test_apos_sair_a_pagina_protegida_e_negada(entrar, gestor):
    client = entrar(gestor)
    assert client.get(reverse("inicio")).status_code == 200
    client.post(reverse("logout"))
    assert client.get(reverse("inicio")).status_code == 302


def test_professor_nao_acessa_relatorio_nem_matricula(entrar, professor):
    client = entrar(professor)
    assert client.get(reverse("relatorio")).status_code == 403
    assert client.get(reverse("matricula_nova")).status_code == 403


def test_professor_nao_abre_turma_de_outro(entrar, professor, turma_alheia):
    client = entrar(professor)
    assert client.get(reverse("chamada", args=[turma_alheia.pk])).status_code == 403


def test_professor_ve_apenas_chamada_no_menu(entrar, professor):
    html = entrar(professor).get(reverse("inicio")).content.decode()
    assert "Chamada" in html
    assert "Relatório" not in html and "Nova matrícula" not in html


def test_nome_com_script_aparece_como_texto(entrar, gestor, turma):
    criar_matricula(turma, "<script>alert(1)</script>")
    html = entrar(gestor).get(reverse("chamada", args=[turma.pk])).content.decode()
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_busca_com_texto_de_injecao_sql_nao_quebra(entrar, gestor, turma):
    resposta = entrar(gestor).get(reverse("relatorio"), {"turma": "1' OR '1'='1", "inicio": "2026-01-01", "fim": "2026-12-31"})
    assert resposta.status_code == 200


def test_cabecalho_csp_presente(client):
    resposta = client.get(reverse("login"))
    assert "script-src 'self'" in resposta["Content-Security-Policy"]
