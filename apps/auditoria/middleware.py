from contextvars import ContextVar
from django.utils.cache import add_never_cache_headers


actor_actual = ContextVar("actor_crm", default=None)


class AuditoriaMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        actor = (
            request.user.pk
            if request.user.is_authenticated
            else None
        )

        token = actor_actual.set(actor)

        try:

            response = self.get_response(request)

            if (
                actor
                or request.user.is_authenticated
                or request.path.startswith("/api/")
            ):
                add_never_cache_headers(response)

            return response

        finally:

            actor_actual.reset(token)