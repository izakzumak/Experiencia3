"""RF04 e RF05: chamada e relatório de frequência."""
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from ong.models import Presenca
from ong.services import presencas as sp
from ong.services import relatorios as sr
from tests.conftest import criar_matricula

pytestmark = pytest.mark.django_db


def marcar(matriculas, **por_nome):
    padrao = {m.crianca.nome: "presente" for m in matriculas}
    padrao.update(por_nome)
    return {m.id: padrao[m.crianca.nome] for m in matriculas}


def test_chamada_grava_uma_presenca_por_crianca(professor, turma, matriculas, ontem):
    resumo = sp.registrar_chamada(turma, ontem, marcar(matriculas, **{"Bruno Martins": "falta"}), professor)
    assert Presenca.objects.count() == 3
    assert resumo["presente"] == 2 and resumo["falta"] == 1


def test_salvar_de_novo_atualiza_sem_duplicar(professor, turma, matriculas, ontem):
    sp.registrar_chamada(turma, ontem, marcar(matriculas), professor)
    sp.registrar_chamada(turma, ontem, marcar(matriculas, **{"Ana Lima": "justificada"}), professor)
    assert Presenca.objects.count() == 3
    assert Presenca.objects.get(matricula=matriculas[0]).situacao == "justificada"


def test_data_futura_e_recusada(professor, turma, matriculas):
    amanha = timezone.localdate() + timedelta(days=1)
    with pytest.raises(sp.ChamadaInvalida):
        sp.registrar_chamada(turma, amanha, marcar(matriculas), professor)


def test_falta_marcar_alguem_nao_grava_nada(professor, turma, matriculas, ontem):
    parcial = marcar(matriculas)
    parcial.pop(matriculas[2].id)
    with pytest.raises(sp.ChamadaInvalida):
        sp.registrar_chamada(turma, ontem, parcial, professor)
    assert Presenca.objects.count() == 0


def test_professor_nao_registra_em_turma_de_outro(professor, turma_alheia, ontem):
    m = criar_matricula(turma_alheia, "Davi Santos")
    with pytest.raises(sp.ChamadaInvalida):
        sp.registrar_chamada(turma_alheia, ontem, {m.id: "presente"}, professor)


def test_crianca_inativa_ou_matricula_encerrada_nao_aparece(turma, matriculas):
    matriculas[0].status = "encerrada"
    matriculas[0].save()
    assert matriculas[0] not in list(sp.matriculas_ativas(turma))


def test_fluxo_pela_tela_de_chamada(entrar, professor, turma, matriculas, ontem):
    client = entrar(professor)
    corpo = {"data": ontem.isoformat()}
    for m in matriculas:
        corpo[f"situacao_{m.id}"] = "presente"
    resposta = client.post(reverse("chamada", args=[turma.pk]), corpo, follow=True)
    assert "Chamada salva" in resposta.content.decode()
    assert Presenca.objects.count() == 3


def test_tela_avisa_quem_falta_marcar_e_mantem_o_que_foi_marcado(entrar, professor, turma, matriculas, ontem):
    client = entrar(professor)
    corpo = {"data": ontem.isoformat(), f"situacao_{matriculas[0].id}": "falta"}
    html = client.post(reverse("chamada", args=[turma.pk]), corpo).content.decode()
    assert "Marque a situação de" in html
    assert "Marcadas: 1 de 3" in html
    assert Presenca.objects.count() == 0


def test_relatorio_calcula_frequencia(professor, turma, matriculas):
    hoje = timezone.localdate()
    d1, d2 = hoje - timedelta(days=2), hoje - timedelta(days=1)
    sp.registrar_chamada(turma, d1, marcar(matriculas), professor)
    sp.registrar_chamada(turma, d2, marcar(matriculas, **{"Bruno Martins": "falta"}), professor)
    r = sr.relatorio_frequencia(turma, d1, d2)
    assert r["total_aulas"] == 2
    por_nome = {l["crianca"]: l for l in r["linhas"]}
    assert por_nome["Ana Lima"]["percentual"] == 100
    assert por_nome["Bruno Martins"]["percentual"] == 50
    assert por_nome["Bruno Martins"]["faltas"] == 1


def test_relatorio_sem_chamadas_nao_divide_por_zero(turma, matriculas):
    hoje = timezone.localdate()
    r = sr.relatorio_frequencia(turma, hoje, hoje)
    assert r["total_aulas"] == 0
    assert all(l["percentual"] is None for l in r["linhas"])


def test_relatorio_pela_tela_para_gestor(entrar, gestor, professor, turma, matriculas):
    hoje = timezone.localdate()
    sp.registrar_chamada(turma, hoje, marcar(matriculas), professor)
    resposta = entrar(gestor).get(
        reverse("relatorio"), {"turma": turma.pk, "inicio": hoje.isoformat(), "fim": hoje.isoformat()}
    )
    html = resposta.content.decode()
    assert "Ana Lima" in html and "100%" in html
