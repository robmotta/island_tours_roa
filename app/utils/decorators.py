from functools import wraps
from flask import request, render_template


def htmx_or_full(partial_template, full_template):
    """Return partial for HTMX requests, full page otherwise."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            context = f(*args, **kwargs)
            if isinstance(context, dict):
                template = partial_template if request.headers.get('HX-Request') else full_template
                return render_template(template, **context)
            return context
        return wrapper
    return decorator
