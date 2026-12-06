"""Regras de negócio da chamada (RF01, RF04). Não conhece telas nem HTTP."""
from datetime import date

from django.db import transaction
from django.utils import timezone

from ong.models import Matricula, Presenca, Turma


class ChamadaInvalida(Exception):
    pass


def turmas_do_usuario(usuario):
    """Gestor vê todas as turmas ativas; professor, só as suas."""
    turmas = Turma.objects.filter(ativa=True)
    if usuario.eh_gestor:
        return turmas
    return turmas.filter(professor=usuario)


def matriculas_ativas(turma: Turma):
    return turma.matriculas.filter(status=Matricula.Status.ATIVA, crianca__ativa=True).select_related("crianca")


def situacoes_do_dia(turma: Turma, data_aula: date) -> dict:
    """Retorna {id_da_matricula: situacao} já gravadas para a data."""
    return dict(
        Presenca.objects.filter(matricula__turma=turma, data_aula=data_aula).values_list("matricula_id", "situacao")
    )


@transaction.atomic
def registrar_chamada(turma: Turma, data_aula: date, situacoes: dict, usuario) -> dict:
    """Grava a chamada inteira. `situacoes` = {id_da_matricula: 'presente'|'falta'|'justificada'}.

    Uma presença por matrícula e data: gravar de novo atualiza o registro anterior.
    """
    if data_aula > timezone.localdate():
        raise ChamadaInvalida("Escolha uma data de hoje ou anterior.")
    if turma not in turmas_do_usuario(usuario):
        raise ChamadaInvalida("Você não tem acesso a esta turma.")

    validas = {valor for valor, _ in Presenca.Situacao.choices}
    matriculas = list(matriculas_ativas(turma))
    ids_validos = {m.id for m in matriculas}

    sem_marcacao = [m.crianca.nome for m in matriculas if situacoes.get(m.id) not in validas]
    if sem_marcacao:
        raise ChamadaInvalida("Marque a situação de: " + ", ".join(sem_marcacao) + ".")

    resumo = {valor: 0 for valor in validas}
    for matricula_id, situacao in situacoes.items():
        if matricula_id not in ids_validos:
            continue  # ignora matrícula que não pertence à turma ou não está ativa
        Presenca.objects.update_or_create(
            matricula_id=matricula_id,
            data_aula=data_aula,
            defaults={"situacao": situacao, "registrado_por": usuario},
        )
        resumo[situacao] += 1
    return resumo
