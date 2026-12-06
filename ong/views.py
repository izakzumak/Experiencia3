"""Camada de apresentação: recebe a requisição, chama as regras (services) e escolhe o template."""
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_http_methods

from contas.permissoes import gestor_required

from .forms import MatriculaForm, RelatorioForm
from .models import Crianca, Presenca, Turma
from .services import matriculas as servico_matriculas
from .services import presencas as servico_presencas
from .services import relatorios as servico_relatorios


@login_required
def inicio(request):
    return render(request, "ong/inicio.html")


@login_required
def chamada_turmas(request):
    turmas = list(servico_presencas.turmas_do_usuario(request.user))
    if len(turmas) == 1:
        return redirect("chamada", turma_id=turmas[0].pk)
    return render(request, "ong/chamada_turmas.html", {"turmas": turmas})


def _turma_permitida(request, turma_id) -> Turma:
    turma = get_object_or_404(Turma, pk=turma_id)
    if turma not in servico_presencas.turmas_do_usuario(request.user):
        raise PermissionDenied
    return turma


@login_required
@require_http_methods(["GET", "POST"])
def chamada(request, turma_id):
    turma = _turma_permitida(request, turma_id)
    fonte = request.POST if request.method == "POST" else request.GET
    data_aula = parse_date(fonte.get("data", "")) or timezone.localdate()

    matriculas = list(servico_presencas.matriculas_ativas(turma))
    gravadas = servico_presencas.situacoes_do_dia(turma, data_aula)

    if request.method == "POST":
        escolhas = {}
        for m in matriculas:
            valor = request.POST.get(f"situacao_{m.id}")
            if valor:
                escolhas[m.id] = valor
        try:
            resumo = servico_presencas.registrar_chamada(turma, data_aula, escolhas, request.user)
        except servico_presencas.ChamadaInvalida as erro:
            messages.error(request, str(erro))
            gravadas = escolhas  # mantém o que já foi marcado
        else:
            messages.success(
                request,
                f"Chamada salva: {resumo['presente']} presentes, {resumo['falta']} faltas, "
                f"{resumo['justificada']} justificadas.",
            )
            return redirect(f"{request.path}?data={data_aula.isoformat()}")

    linhas = [{"matricula": m, "situacao": gravadas.get(m.id, "")} for m in matriculas]
    marcadas = sum(1 for linha in linhas if linha["situacao"])
    return render(
        request,
        "ong/chamada.html",
        {
            "turma": turma,
            "data_aula": data_aula,
            "hoje": timezone.localdate(),
            "linhas": linhas,
            "marcadas": marcadas,
            "total": len(linhas),
            "situacoes": Presenca.Situacao,
        },
    )


@gestor_required
@require_http_methods(["GET", "POST"])
def matricula_nova(request):
    duplicada = None
    if request.method == "POST":
        form = MatriculaForm(request.POST)
        if form.is_valid():
            dados = servico_matriculas.DadosMatricula(
                nome_crianca=form.cleaned_data["nome_crianca"],
                data_nascimento=form.cleaned_data["data_nascimento"],
                nome_responsavel=form.cleaned_data["nome_responsavel"],
                telefone=form.cleaned_data["telefone"],
                parentesco=form.cleaned_data["parentesco"],
                turma=form.cleaned_data["turma"],
                consentimento=form.cleaned_data["consentimento"],
            )
            try:
                servico_matriculas.cadastrar_matricula(dados, confirmar_duplicidade="confirmar_duplicidade" in request.POST)
            except servico_matriculas.CriancaDuplicada as aviso:
                duplicada = aviso.existente
            else:
                messages.success(request, "Matrícula salva.")
                return redirect("inicio")
    else:
        form = MatriculaForm()
    return render(request, "ong/matricula_form.html", {"form": form, "duplicada": duplicada})


@gestor_required
def crianca_ficha(request, pk):
    crianca = get_object_or_404(Crianca.objects.select_related("responsavel"), pk=pk)
    matriculas = crianca.matriculas.select_related("turma")
    return render(request, "ong/crianca_ficha.html", {"crianca": crianca, "matriculas": matriculas})


@gestor_required
def relatorio(request):
    hoje = timezone.localdate()
    inicial = {"inicio": date(hoje.year, hoje.month, 1), "fim": hoje}
    resultado = None
    if request.GET:
        form = RelatorioForm(request.GET)
        if form.is_valid():
            resultado = servico_relatorios.relatorio_frequencia(
                form.cleaned_data["turma"], form.cleaned_data["inicio"], form.cleaned_data["fim"]
            )
    else:
        form = RelatorioForm(initial=inicial)
    return render(request, "ong/relatorio.html", {"form": form, "resultado": resultado})
