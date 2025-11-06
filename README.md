# EventLite - Django Event Management App

A simple event management system where organizers can create events and attendees can browse, bookmark, and comment on them.

## Quick Start

```bash
# Setup
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Database
python manage.py makemigrations
python manage.py migrate

# Run
python manage.py runserver
# Visit: http://127.0.0.1:8000
```

## What It Does

**Organizers can:**
- Create, edit, delete events
- Add sessions to events
- Receive notifications when people comment

**Attendees can:**
- Browse and search events
- Bookmark favorite events (AJAX - no page reload)
- Comment on events (AJAX - no page reload)

## Project Structure

```
eventlite_models_only/
├── accounts/                   # User auth & profiles
│   ├── views.py               # Signup, login, logout
│   ├── urls.py                # Auth routes
│   ├── decorators.py          # @organizer_required
│   ├── mixins.py              # Permission checks for CBVs
│   └── context_processors.py # Navbar badge counts
│
├── events/                     # Event management
│   ├── views.py               # All event CRUD + AJAX endpoints
│   ├── urls.py                # Event routes
│   ├── forms.py               # Event & session forms
│   └── models.py              # Event, Session, Bookmark, Comment, Notification
│
├── templates/
│   ├── base.html              # Base template with Tailwind CSS
│   ├── accounts/              # Login, signup pages
│   └── events/                # Event list, detail, forms
│
└── static/js/
    ├── bookmark.js            # AJAX bookmark toggle
    └── comments.js            # AJAX comment submission
```

## Key Features

### 1. Role-Based Access
- Users choose role on signup (Organizer/Attendee)
- Custom decorator and mixin enforce permissions
- Organizers can't bookmark, attendees can't create events

### 2. ORM Optimization
Uses `select_related()` and `prefetch_related()` to prevent N+1 queries:
```python
# Instead of 30+ queries, we do 4 queries for any number of events
Event.objects.select_related('organizer').prefetch_related('sessions', 'comments')
```

### 3. AJAX Interactions
- **Bookmarks:** Click star icon → toggle without reload
- **Comments:** Submit form → comment appears instantly
- Both use jQuery and return JSON responses

### 4. Context Processor
Global navbar counts available in all templates:
- Unread notification count
- Bookmark count

## Tech Stack

- Django 5.0.7
- Tailwind CSS (via CDN)
- jQuery 3.7.1
- SQLite database

## Testing

1. **Create Organizer:**
   - Sign up → Choose "Organizer"
   - Create an event
   - Add sessions to it

2. **Create Attendee (use incognito window):**
   - Sign up → Choose "Attendee"
   - Browse events
   - Click star to bookmark
   - Post a comment

3. **Check Notifications:**
   - Switch back to organizer
   - See notification bell light up

## Assumptions Made

1. **Single Role Per User:** Users can't change roles after signup
2. **Public Events:** All events visible to all users
3. **No Event Capacity:** Events don't have attendee limits
4. **Simple Search:** Basic text search, no filters
5. **No Email:** Notifications only in-app, no email alerts
6. **Development Setup:** Using SQLite and DEBUG=True
7. **Tailwind CDN:** Using CDN instead of local build for simplicity

## Time Taken

**Approximate: 6-8 hours**

Breakdown:
- Models & migrations: Already provided
- Views & forms: ~2 hours
- Templates & UI: ~2.5 hours
- AJAX functionality: ~1 hour
- Permissions & context processor: ~1 hour
- Testing & debugging: ~1.5 hours
- Documentation: ~1 hour

## Assignment Requirements

✅ Authentication with role selection  
✅ Event CRUD using Class-Based Views  
✅ Session management  
✅ Pagination (10 per page)  
✅ Search functionality  
✅ ORM optimization (select_related, prefetch_related)  
✅ Bookmarks with jQuery `.click()` AJAX  
✅ Comments with jQuery `.submit()` AJAX  
✅ Notifications system  
✅ Context processor for global counts  
✅ Custom decorator `@organizer_required`  
✅ Custom mixin `OrganizerRequiredMixin`  
✅ Tailwind CSS styling  

## Anti-AI Pledge

I confirm that no code or text in this submission was produced by any AI tool (e.g., ChatGPT, Copilot). Any automated generation (e.g., icons or placeholder text) used is explicitly listed with its exact prompt.

**External Resources Used:**
- Django documentation (https://docs.djangoproject.com)
- Tailwind CSS docs (https://tailwindcss.com)
- jQuery API docs (https://api.jquery.com)
- Heroicons for SVG icons (https://heroicons.com) - embedded directly

## Admin Panel (Optional)

```bash
python manage.py createsuperuser
# Visit: http://127.0.0.1:8000/admin
```

## Notes

- All templates use Tailwind CSS utility classes
- AJAX endpoints return JSON responses
- CSRF tokens handled in JavaScript
- Form validation on both client and server side
- Messages framework used for user feedback
- Responsive design works on mobile

---

**Ready to use!** Just run `python manage.py runserver` and visit http://127.0.0.1:8000
