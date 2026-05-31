"""Middleware exposant l'utilisateur et l'IP courants à la couche audit.

Les signaux de journalisation s'exécutent en dehors du contexte d'une requête
HTTP ; ce middleware mémorise l'utilisateur et l'adresse IP dans un stockage
local au thread pour qu'ils soient disponibles lors de l'écriture du journal.
"""

import threading

_local = threading.local()


def get_current_user():
    return getattr(_local, "user", None)


def get_current_ip():
    return getattr(_local, "ip", None)


def _client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class CurrentUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _local.user = getattr(request, "user", None)
        _local.ip = _client_ip(request)
        try:
            response = self.get_response(request)
        finally:
            _local.user = None
            _local.ip = None
        return response
