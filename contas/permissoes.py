"""Autorização por perfil, verificada no servidor em cada operação protegida (RF01, RNF01)."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def gestor_required(view):
    @wraps(view)
    @login_required
    def envolvida(request, *args, **kwargs):
        if not request.user.eh_gestor:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return envolvida
