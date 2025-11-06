from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from functools import wraps


def organizer_required(view_func):
    """Restrict view to organizers only"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        # Check role
        if hasattr(request.user, 'profile') and request.user.profile.role == 'ORGANIZER':
            return view_func(request, *args, **kwargs)
        else:
            raise PermissionDenied("You must be an organizer to access this page.")
    
    return wrapper

