"""View decorator that records a successful request as an audit entry."""

from __future__ import annotations

from functools import wraps

from apps.audit.services import record


def audit_action(
    action: str,
    *,
    description: str = "",
    object_type: str = "",
    methods: tuple[str, ...] = ("POST",),
):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            response = view(request, *args, **kwargs)
            if request.method in methods and response.status_code < 400:
                user = getattr(request, "user", None)
                if user is not None and user.is_authenticated:
                    record(
                        action,
                        user=user,
                        description=description,
                        object_type=object_type,
                        object_id=kwargs.get("pk", ""),
                        request=request,
                    )
            return response

        return wrapper

    return decorator
