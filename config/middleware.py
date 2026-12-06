"""Cabeçalho Content-Security-Policy: bloqueia scripts e estilos que não sejam do próprio site (RNF02)."""

POLITICA = (
    "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
    "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
)


class ContentSecurityPolicyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        resposta = self.get_response(request)
        # O painel /admin/ do Django usa recursos próprios e fica fora desta política.
        if not request.path.startswith("/admin/"):
            resposta.setdefault("Content-Security-Policy", POLITICA)
        return resposta
