from .models import User

ACTOR_HEADER = "X-User-Id"


class ActorMiddleware:
    """Work out who is calling from the X-User-Id request header.

    Every request gets a `request.actor`: the matching user, or None when the
    header is missing or does not name a real user. Views decide for
    themselves whether a missing actor is an error.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.actor = self.resolve(request.headers.get(ACTOR_HEADER))
        return self.get_response(request)

    @staticmethod
    def resolve(raw_id):
        if not raw_id:
            return None
        try:
            return User.objects.get(pk=int(raw_id))
        except (ValueError, User.DoesNotExist):
            return None
