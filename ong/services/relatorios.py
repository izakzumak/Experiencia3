"""Relatório de atendimento (RF05). Só lê dados já gravados."""
from datetime import date

from ong.models import Matricula, Presenca, Turma


def relatorio_frequencia(turma: Turma, inicio: date, fim: date) -> dict:
    """Frequência = presenças ÷ aulas registradas da turma no período.

    Aulas registradas = datas distintas em que houve chamada na turma dentro do período.
    """
    presencas = Presenca.objects.filter(matricula__turma=turma, data_aula__range=(inicio, fim))
    total_aulas = presencas.values("data_aula").distinct().count()

    linhas = []
    matriculas = (
        turma.matriculas.filter(status__in=[Matricula.Status.ATIVA, Matricula.Status.ENCERRADA])
        .select_related("crianca")
        .order_by("crianca__nome")
    )
    for matricula in matriculas:
        do_periodo = presencas.filter(matricula=matricula)
        presentes = do_periodo.filter(situacao=Presenca.Situacao.PRESENTE).count()
        faltas = do_periodo.filter(situacao=Presenca.Situacao.FALTA).count()
        justificadas = do_periodo.filter(situacao=Presenca.Situacao.JUSTIFICADA).count()
        if total_aulas and not do_periodo.exists() and matricula.status == Matricula.Status.ENCERRADA:
            continue  # matrícula encerrada sem registros no período não entra
        percentual = round(presentes * 100 / total_aulas) if total_aulas else None
        linhas.append(
            {
                "crianca": matricula.crianca.nome,
                "presentes": presentes,
                "faltas": faltas,
                "justificadas": justificadas,
                "percentual": percentual,
            }
        )
    return {"turma": turma, "inicio": inicio, "fim": fim, "total_aulas": total_aulas, "linhas": linhas}
