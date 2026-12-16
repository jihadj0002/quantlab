"""Login-required middleware for application areas."""

from __future__ import annotations

from django.conf import settings
from django.contrib.auth.views import redirect_to_login


class LoginRequiredMiddleware:
    """Require authentication for every path except the public allowlist.

    Public: the landing page, the auth pages under ``/accounts/``, the admin (which
    has its own login), the health endpoint, and static/media assets.
    """

    PUBLIC_PREFIXES = ("/accounts/", "/admin/", "/health")
    PUBLIC_EXACT = {"/", "/favicon.ico"}

    def __init__(self, get_response):
        self.get_response = get_response
        prefixes = list(self.PUBLIC_PREFIXES)
        for setting in ("STATIC_URL", "MEDIA_URL"):
            url = getattr(settings, setting, "") or ""
            if url:
                prefixes.append(url if url.startswith("/") else f"/{url}")
        self.public_prefixes = tuple(prefixes)

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user is not None and not user.is_authenticated and not self._is_public(request.path):
            return redirect_to_login(request.get_full_path())
        return self.get_response(request)

    def _is_public(self, path: str) -> bool:
        if path in self.PUBLIC_EXACT:
            return True
        return any(path.startswith(prefix) for prefix in self.public_prefixes)
