"""Camada de dados: entidades do MVP (Responsavel, Crianca, Turma, Matricula, Presenca)."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone

from .normalizacao import normalizar_nome


def validar_data_nao_futura(valor):
    if valor and valor > timezone.localdate():
        raise ValidationError("A data não pode ser futura.")


class Responsavel(models.Model):
    nome = models.CharField(max_length=150)
    telefone = models.CharField(max_length=20)
    parentesco = models.CharField(max_length=50)
    consentimento_dados = models.BooleanField(default=False)
    data_consentimento = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "responsável"
        verbose_name_plural = "responsáveis"

    def __str__(self):
        return self.nome

    def clean(self):
        if self.consentimento_dados and not self.data_consentimento:
            self.data_consentimento = timezone.localdate()


class Crianca(models.Model):
    nome = models.CharField(max_length=150)
    nome_normalizado = models.CharField(max_length=150, editable=False, db_index=True)
    data_nascimento = models.DateField(validators=[validar_data_nao_futura])
    responsavel = models.ForeignKey(Responsavel, on_delete=models.PROTECT, related_name="criancas")
    observacao_atendimento = models.CharField(max_length=200, blank=True)
    ativa = models.BooleanField(default=True)
    data_cadastro = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = "criança"
        verbose_name_plural = "crianças"
        ordering = ["nome"]
        # A duplicidade é tratada pelo serviço (alerta + confirmação do gestor), pois homônimos são possíveis.
        indexes = [models.Index(fields=["nome_normalizado", "data_nascimento"], name="crianca_nome_nasc_idx")]

    def __str__(self):
        return self.nome

    def save(self, *args, **kwargs):
        self.nome_normalizado = normalizar_nome(self.nome)
        super().save(*args, **kwargs)


class Turma(models.Model):
    class Turno(models.TextChoices):
        MANHA = "manha", "Manhã"
        TARDE = "tarde", "Tarde"

    nome = models.CharField(max_length=100)
    turno = models.CharField(max_length=5, choices=Turno.choices)
    ano_letivo = models.PositiveSmallIntegerField()
    professor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="turmas",
        limit_choices_to={"perfil": "professor"},
    )
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ["ano_letivo", "nome"]
        constraints = [
            models.UniqueConstraint(fields=["nome", "turno", "ano_letivo"], name="turma_unica_por_ano_e_turno")
        ]

    def __str__(self):
        return f"{self.nome} ({self.get_turno_display()}, {self.ano_letivo})"

    def clean(self):
        if self.professor_id and self.professor.perfil != "professor":
            raise ValidationError({"professor": "O usuário escolhido precisa ter o perfil de professor."})


class Matricula(models.Model):
    class Status(models.TextChoices):
        ATIVA = "ativa", "Ativa"
        ENCERRADA = "encerrada", "Encerrada"

    crianca = models.ForeignKey(Crianca, on_delete=models.PROTECT, related_name="matriculas")
    turma = models.ForeignKey(Turma, on_delete=models.PROTECT, related_name="matriculas")
    data_inicio = models.DateField(default=timezone.localdate)
    data_fim = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ATIVA)

    class Meta:
        verbose_name = "matrícula"
        constraints = [
            models.UniqueConstraint(
                fields=["crianca", "turma"],
                condition=Q(status="ativa"),
                name="uma_matricula_ativa_por_crianca_e_turma",
            ),
            models.CheckConstraint(
                condition=Q(data_fim__isnull=True) | Q(data_fim__gte=models.F("data_inicio")),
                name="matricula_fim_nao_anterior_ao_inicio",
            ),
        ]

    def __str__(self):
        return f"{self.crianca} em {self.turma}"


class Presenca(models.Model):
    class Situacao(models.TextChoices):
        PRESENTE = "presente", "Presente"
        FALTA = "falta", "Falta"
        JUSTIFICADA = "justificada", "Falta justificada"

    matricula = models.ForeignKey(Matricula, on_delete=models.PROTECT, related_name="presencas")
    data_aula = models.DateField(validators=[validar_data_nao_futura])
    situacao = models.CharField(max_length=12, choices=Situacao.choices)
    registrado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="presencas_registradas"
    )
    data_registro = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "presença"
        constraints = [
            models.UniqueConstraint(fields=["matricula", "data_aula"], name="uma_presenca_por_matricula_e_data")
        ]

    def __str__(self):
        return f"{self.matricula.crianca} – {self.data_aula} – {self.get_situacao_display()}"
