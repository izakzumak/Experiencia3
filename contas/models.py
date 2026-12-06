"""Entidade Usuario: pessoas da ONG que acessam o sistema (gestor ou professor)."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _criar(self, email, password, **extra):
        if not email:
            raise ValueError("O e-mail é obrigatório.")
        usuario = self.model(email=self.normalize_email(email), **extra)
        usuario.set_password(password)  # grava apenas o hash (PBKDF2)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._criar(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("perfil", Usuario.Perfil.GESTOR)
        return self._criar(email, password, **extra)


class Usuario(AbstractBaseUser, PermissionsMixin):
    class Perfil(models.TextChoices):
        GESTOR = "gestor", "Gestor"
        PROFESSOR = "professor", "Professor"

    nome = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    perfil = models.CharField(max_length=10, choices=Perfil.choices, default=Perfil.PROFESSOR)
    is_active = models.BooleanField("ativo", default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UsuarioManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nome"]

    def __str__(self):
        return f"{self.nome} ({self.get_perfil_display()})"

    @property
    def eh_gestor(self):
        return self.perfil == self.Perfil.GESTOR

    @property
    def eh_professor(self):
        return self.perfil == self.Perfil.PROFESSOR

    @property
    def primeiro_nome(self):
        return self.nome.split()[0] if self.nome else ""
