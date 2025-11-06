from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied


class OrganizerRequiredMixin(LoginRequiredMixin):
    """CBV mixin - organizers only"""
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        # Check role
        if hasattr(request.user, 'profile') and request.user.profile.role == 'ORGANIZER':
            return super().dispatch(request, *args, **kwargs)
        else:
            raise PermissionDenied("You must be an organizer to access this page.")


class AttendeeRequiredMixin(LoginRequiredMixin):
    """CBV mixin - attendees only"""
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        # Check role
        if hasattr(request.user, 'profile') and request.user.profile.role == 'ATTENDEE':
            return super().dispatch(request, *args, **kwargs)
        else:
            raise PermissionDenied("You must be an attendee to access this page.")

