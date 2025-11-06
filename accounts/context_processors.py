from events.models import Notification, Bookmark


def global_counts(request):
    """Provides navbar badge counts in all templates"""
    context = {
        'unread_notifications_count': 0,
        'my_bookmarks_count': 0,
    }
    
    if request.user.is_authenticated:
        # Get counts for current user
        context['unread_notifications_count'] = Notification.objects.filter(
            user=request.user, is_read=False
        ).count()
        
        context['my_bookmarks_count'] = Bookmark.objects.filter(
            user=request.user
        ).count()
    
    return context

