from django.core.cache import cache


# ------------------------------------------------------------------------------
def client_ip(request):
    return request.META.get('REMOTE_ADDR', '') if request else ''


def over_limit(kind, who, limit):
    return cache.get(f'limit:{kind}:{who}', 0) >= limit


def count(kind, who, minutes):
    key = f'limit:{kind}:{who}'
    if not cache.add(key, 1, minutes * 60):
        try:
            cache.incr(key)
        except ValueError:
            cache.add(key, 1, minutes * 60)
