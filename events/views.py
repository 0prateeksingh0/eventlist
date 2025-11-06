from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Prefetch
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from accounts.mixins import OrganizerRequiredMixin, AttendeeRequiredMixin
from .models import Event, Session, Bookmark, Comment, Notification
from .forms import EventForm, SessionForm


class EventListView(ListView):
    """Event list with pagination, search, and ORM optimization"""
    model = Event
    template_name = 'events/event_list.html'
    context_object_name = 'events'
    paginate_by = 10
    
    def get_queryset(self):
        # Optimize queries - avoid N+1 problem
        queryset = Event.objects.select_related('organizer', 'organizer__profile').prefetch_related(
            'sessions',
            'bookmarks',
            Prefetch('comments', queryset=Comment.objects.select_related('author'))
        ).order_by('-created_at')
        
        # Search by title, description, or organizer
        search_query = self.request.GET.get('q', '')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(organizer__username__icontains=search_query)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')
        
        # Track which events user has bookmarked
        if self.request.user.is_authenticated:
            bookmarked_event_ids = set(
                Bookmark.objects.filter(user=self.request.user).values_list('event_id', flat=True)
            )
            context['bookmarked_event_ids'] = bookmarked_event_ids
        
        return context


class EventDetailView(DetailView):
    """
    Detail view for a single event with sessions and comments.
    Uses ORM optimization.
    """
    model = Event
    template_name = 'events/event_detail.html'
    context_object_name = 'event'
    
    def get_queryset(self):
        return Event.objects.select_related('organizer', 'organizer__profile').prefetch_related(
            'sessions',
            'bookmarks',
            Prefetch('comments', queryset=Comment.objects.select_related('author').order_by('-created_at'))
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Check if current user has bookmarked this event
        if self.request.user.is_authenticated:
            context['is_bookmarked'] = Bookmark.objects.filter(
                user=self.request.user,
                event=self.object
            ).exists()
            
            # Check if user is an attendee
            if hasattr(self.request.user, 'profile'):
                context['is_attendee'] = self.request.user.profile.role == 'ATTENDEE'
                context['is_organizer'] = self.request.user.profile.role == 'ORGANIZER'
        
        return context


class EventCreateView(OrganizerRequiredMixin, CreateView):
    """
    Create a new event. Only accessible to organizers.
    """
    model = Event
    form_class = EventForm
    template_name = 'events/event_form.html'
    success_url = reverse_lazy('my_events')
    
    def form_valid(self, form):
        form.instance.organizer = self.request.user
        messages.success(self.request, 'Event created successfully!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Create New Event'
        context['button_text'] = 'Create Event'
        return context


class EventUpdateView(OrganizerRequiredMixin, UpdateView):
    """
    Update an existing event. Only accessible to the event organizer.
    """
    model = Event
    form_class = EventForm
    template_name = 'events/event_form.html'
    
    def get_queryset(self):
        # Only allow organizers to edit their own events
        return Event.objects.filter(organizer=self.request.user)
    
    def get_success_url(self):
        return reverse_lazy('event_detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Event updated successfully!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Edit Event'
        context['button_text'] = 'Update Event'
        return context


class EventDeleteView(OrganizerRequiredMixin, DeleteView):
    """
    Delete an event. Only accessible to the event organizer.
    """
    model = Event
    template_name = 'events/event_confirm_delete.html'
    success_url = reverse_lazy('my_events')
    
    def get_queryset(self):
        # Only allow organizers to delete their own events
        return Event.objects.filter(organizer=self.request.user)
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Event deleted successfully!')
        return super().delete(request, *args, **kwargs)


class MyEventsView(OrganizerRequiredMixin, ListView):
    """
    List of events created by the logged-in organizer.
    """
    model = Event
    template_name = 'events/my_events.html'
    context_object_name = 'events'
    paginate_by = 10
    
    def get_queryset(self):
        return Event.objects.filter(organizer=self.request.user).prefetch_related(
            'sessions', 'bookmarks', 'comments'
        ).order_by('-created_at')


class SessionCreateView(OrganizerRequiredMixin, CreateView):
    """
    Add a session to an event. Only accessible to the event organizer.
    """
    model = Session
    form_class = SessionForm
    template_name = 'events/session_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.event = get_object_or_404(Event, pk=kwargs['event_pk'], organizer=request.user)
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.event = self.event
        messages.success(self.request, 'Session added successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('event_detail', kwargs={'pk': self.event.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['event'] = self.event
        context['form_title'] = f'Add Session to {self.event.title}'
        context['button_text'] = 'Add Session'
        return context


class SessionUpdateView(OrganizerRequiredMixin, UpdateView):
    """
    Update a session. Only accessible to the event organizer.
    """
    model = Session
    form_class = SessionForm
    template_name = 'events/session_form.html'
    
    def get_queryset(self):
        # Only allow organizers to edit sessions of their own events
        return Session.objects.filter(event__organizer=self.request.user)
    
    def get_success_url(self):
        return reverse_lazy('event_detail', kwargs={'pk': self.object.event.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Session updated successfully!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['event'] = self.object.event
        context['form_title'] = f'Edit Session: {self.object.title}'
        context['button_text'] = 'Update Session'
        return context


class SessionDeleteView(OrganizerRequiredMixin, DeleteView):
    """
    Delete a session. Only accessible to the event organizer.
    """
    model = Session
    template_name = 'events/session_confirm_delete.html'
    
    def get_queryset(self):
        # Only allow organizers to delete sessions of their own events
        return Session.objects.filter(event__organizer=self.request.user)
    
    def get_success_url(self):
        return reverse_lazy('event_detail', kwargs={'pk': self.object.event.pk})
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Session deleted successfully!')
        return super().delete(request, *args, **kwargs)


# AJAX Views for Bookmarks and Comments

@login_required
@require_POST
def toggle_bookmark(request, event_pk):
    """
    AJAX endpoint to toggle bookmark status for an event.
    Returns JSON response with new bookmark status.
    """
    # Check if user is an attendee
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'ATTENDEE':
        return JsonResponse({
            'success': False,
            'error': 'Only attendees can bookmark events.'
        }, status=403)
    
    event = get_object_or_404(Event, pk=event_pk)
    bookmark, created = Bookmark.objects.get_or_create(user=request.user, event=event)
    
    if not created:
        # Bookmark already exists, so remove it
        bookmark.delete()
        is_bookmarked = False
        message = 'Bookmark removed'
    else:
        # Bookmark was created
        is_bookmarked = True
        message = 'Bookmark added'
    
    return JsonResponse({
        'success': True,
        'is_bookmarked': is_bookmarked,
        'message': message,
        'bookmarks_count': Bookmark.objects.filter(user=request.user).count()
    })


@login_required
@require_POST
def add_comment(request, event_pk):
    """
    AJAX endpoint to add a comment to an event.
    Returns JSON response with the new comment HTML.
    Creates a notification for the event organizer.
    """
    # Check if user is an attendee
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'ATTENDEE':
        return JsonResponse({
            'success': False,
            'error': 'Only attendees can comment on events.'
        }, status=403)
    
    event = get_object_or_404(Event, pk=event_pk)
    body = request.POST.get('body', '').strip()
    
    if not body:
        return JsonResponse({
            'success': False,
            'error': 'Comment cannot be empty.'
        }, status=400)
    
    # Create the comment
    comment = Comment.objects.create(
        event=event,
        author=request.user,
        body=body
    )
    
    # Create notification for the event organizer
    if event.organizer != request.user:
        Notification.objects.create(
            user=event.organizer,
            message=f'{request.user.username} commented on your event "{event.title}"'
        )
    
    return JsonResponse({
        'success': True,
        'comment': {
            'author': comment.author.username,
            'body': comment.body,
            'created_at': comment.created_at.strftime('%B %d, %Y at %I:%M %p')
        }
    })


class MyBookmarksView(LoginRequiredMixin, ListView):
    """
    List of bookmarked events for the logged-in user.
    """
    model = Bookmark
    template_name = 'events/my_bookmarks.html'
    context_object_name = 'bookmarks'
    paginate_by = 10
    
    def get_queryset(self):
        return Bookmark.objects.filter(user=self.request.user).select_related(
            'event', 'event__organizer'
        ).prefetch_related('event__sessions').order_by('-created_at')


class NotificationsView(LoginRequiredMixin, ListView):
    """
    List of notifications for the logged-in user.
    """
    model = Notification
    template_name = 'events/notifications.html'
    context_object_name = 'notifications'
    paginate_by = 20
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')
    
    def get(self, request, *args, **kwargs):
        # Mark all notifications as read when viewing the page
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return super().get(request, *args, **kwargs)

