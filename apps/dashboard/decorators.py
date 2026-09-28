from functools import wraps
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages


def staff_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, 'You do not have access to the dashboard.')
            return redirect('main:home-view')
        return view_func(request, *args, **kwargs)
    return _wrapped
