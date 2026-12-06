"""Regras de negócio do cadastro (RF02, RF03). Não conhece telas nem HTTP."""
from dataclasses import dataclass
from datetime import date

from django.db import transaction
from django.utils import timezone

from ong.models import Crianca, Matricula, Responsavel, Turma
from ong.normalizacao import normalizar_nome


class CriancaDuplicada(Exception):
    """Já existe criança com o mesmo nome (normalizado) e a mesma data de nascimento."""

    def __init__(self, existente: Crianca):
        super().__init__("Criança já cadastrada.")
        self.existente = existente


@dataclass
class DadosMatricula:
    nome_crianca: str
    data_nascimento: date
    nome_responsavel: str
    telefone: str
    parentesco: str
    turma: Turma
    consentimento: bool


def buscar_duplicada(nome: str, data_nascimento: date):
    return Crianca.objects.filter(
        nome_normalizado=normalizar_nome(nome), data_nascimento=data_nascimento
    ).first()


@transaction.atomic
def cadastrar_matricula(dados: DadosMatricula, confirmar_duplicidade: bool = False) -> Matricula:
    """Grava responsável, criança e matrícula na mesma transação: ou grava tudo, ou nada."""
    if not dados.consentimento:
        raise ValueError("O consentimento do responsável é obrigatório.")

    existente = buscar_duplicada(dados.nome_crianca, dados.data_nascimento)
    if existente and not confirmar_duplicidade:
        raise CriancaDuplicada(existente)

    responsavel = Responsavel.objects.create(
        nome=dados.nome_responsavel,
        telefone=dados.telefone,
        parentesco=dados.parentesco,
        consentimento_dados=True,
        data_consentimento=timezone.localdate(),
    )
    crianca = Crianca.objects.create(
        nome=dados.nome_crianca.strip(),
        data_nascimento=dados.data_nascimento,
        responsavel=responsavel,
    )
    return Matricula.objects.create(crianca=crianca, turma=dados.turma)
