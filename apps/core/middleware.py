from django.shortcuts import redirect


# ------------------------------------------------------------------------------
ADMIN_ALLOWED = ('/admin/', '/static/', '/cuenta/salir/')


# ------------------------------------------------------------------------------
class AdminPanelOnlyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, 'user', None)
        if user is not None and user.is_authenticated and user.is_staff \
                and not request.path.startswith(ADMIN_ALLOWED):
            return redirect('admin:index')
        return self.get_response(request)
