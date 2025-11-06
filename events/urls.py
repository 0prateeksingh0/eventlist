from django.urls import path
from .views import (
    EventListView, EventDetailView, EventCreateView, EventUpdateView, EventDeleteView,
    MyEventsView, SessionCreateView, SessionUpdateView, SessionDeleteView,
    toggle_bookmark, add_comment, MyBookmarksView, NotificationsView
)

urlpatterns = [
    # Event URLs
    path('', EventListView.as_view(), name='event_list'),
    path('event/<int:pk>/', EventDetailView.as_view(), name='event_detail'),
    path('event/create/', EventCreateView.as_view(), name='event_create'),
    path('event/<int:pk>/edit/', EventUpdateView.as_view(), name='event_update'),
    path('event/<int:pk>/delete/', EventDeleteView.as_view(), name='event_delete'),
    path('my-events/', MyEventsView.as_view(), name='my_events'),
    
    # Session URLs
    path('event/<int:event_pk>/session/add/', SessionCreateView.as_view(), name='session_create'),
    path('session/<int:pk>/edit/', SessionUpdateView.as_view(), name='session_update'),
    path('session/<int:pk>/delete/', SessionDeleteView.as_view(), name='session_delete'),
    
    # AJAX URLs
    path('event/<int:event_pk>/bookmark/', toggle_bookmark, name='toggle_bookmark'),
    path('event/<int:event_pk>/comment/', add_comment, name='add_comment'),
    
    # User-specific URLs
    path('my-bookmarks/', MyBookmarksView.as_view(), name='my_bookmarks'),
    path('notifications/', NotificationsView.as_view(), name='notifications'),
]

