# EventNow

EventNow is a Django web application for managing one-day conferences, meetups
and professional events.

The application allows organisers to create and publish events, arrange tracks
and sessions, and review registrations. Attendees can browse public events,
register for sessions, view their selected schedule, and cancel registrations.

The implementation focuses on a clear, maintainable Django structure: models,
forms, views, templates, Bootstrap, authentication, server-side validation,
Django messages, role checks, and simple CRUD workflows.

## Project Scope

EventNow supports three main user types:

- **Admin**: uses Django Admin to manage users, events, registrations and SaaS
  subscriptions.
- **Organizer**: creates events, tracks and sessions, publishes events, and
  reviews attendee registrations.
- **Attendee**: browses published events, registers for sessions, views a
  personal schedule, and cancels registrations.

The project uses SQLite by default so it can run locally or on a small private
server without external database setup.

## Deployment Configuration

EventNow was built to run under a configurable URL prefix, which is useful when
the app is mounted on a private server path such as `/eventnow/` instead of at
the domain root. The server-specific values are controlled through `.env`.

For local development or a different server/cloud, update the following values:

```text
DEBUG=False
SECRET_KEY=<generate-a-new-secret>
ALLOWED_HOSTS=example.com
CSRF_TRUSTED_ORIGINS=https://example.com
APP_BASE_PATH=eventnow
STATIC_URL=/eventnow_static/
STATIC_ROOT=/var/www/htdocs/eventnow_static/
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5.4-mini
```

If the app should run at the domain root, leave `APP_BASE_PATH` empty and use a
normal static URL:

```text
APP_BASE_PATH=
STATIC_URL=/static/
```

Typical server setup:

```bash
cd eventnow
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic
```

Point the WSGI entrypoint at `config.wsgi.application`, set the working
directory to the folder containing `manage.py`, and configure the web server to
serve `STATIC_URL` from `STATIC_ROOT`.

The AI assistant is optional. If `OPENAI_API_KEY` is not set, EventNow falls
back to deterministic in-app guidance.

## Implemented Features

### Authentication And Roles

- Landing page.
- Email/password signup and login.
- POST-only logout.
- Custom user role field for `organizer` and `attendee`.
- Django staff/superuser accounts for admin access.
- Role-based redirects and page protection.
- Organizer-only and attendee-only decorators.
- Ownership checks so organisers can manage only their own events.

### Organizer Features

- Organizer dashboard listing created events.
- Event create, edit and delete.
- Event publish and unpublish.
- Track create, edit and delete.
- Session create, edit and delete.
- Event Manager page for managing event content.
- Schedule view showing sessions in 30-minute time slots.
- Registration Manager page showing attendees and selected sessions.

### Attendee And Public Features

- Public Browse Events page.
- Search on Browse Events by event, topic, location, track, session or speaker.
- Public event detail page.
- Interactive session registration form.
- Capacity checks.
- Schedule clash validation.
- Attendee My Events page.
- Read-only attendee schedule page.
- Cancel registration flow.
- Registered badge on public event cards where relevant.

### Admin Features

- Django Admin enabled.
- Admin can manage users, events, tracks, sessions and registrations.
- SaaS subscription model for organizer accounts.
- Organizer signups automatically receive an active subscription.
- Admin can list, edit and archive subscriptions.

### User Interface

- Bootstrap-based responsive layout.
- Mobile offcanvas navigation.
- Consistent EventNow visual theme.
- Accessible form labels and button text.
- Django messages for user feedback.
- Responsive event cards for desktop, tablet and mobile.

### GenAI Feature

EventNow includes an attendee-only AI Assistant. The assistant is not a generic
chatbot; it uses EventNow data from the database.

The assistant can:

- Ask for preferences when an attendee asks for a recommendation without giving
  enough detail.
- Recommend published events based on attendee interests.
- Recommend sessions inside the current event when the attendee explicitly asks
  about that event.
- Avoid recommending draft events or events where the attendee is already
  registered.
- Explain partial matches and no-match situations.
- Show the attendee's registered events.
- Show the attendee's selected schedule.
- Guide attendees to registration and cancellation workflows.
- Reject requests outside the EventNow scope.

The AI integration uses a server-side request flow: the browser sends a request
to Django, Django keeps the API key server-side, and Django sends controlled
EventNow context to the model. The assistant uses partial HTML updates and
Django sessions for temporary chat history.

If the OpenAI API key is missing or the API call fails, the application remains
usable and falls back to deterministic EventNow guidance.

## Technology Stack

- Python
- Django
- SQLite
- Bootstrap 5
- Bootstrap Icons
- HTMX for partial AI assistant updates
- OpenAI API for the optional GenAI feature

## Local Development

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Run the development server:

```bash
python -B manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

The `.env` file is used only for local or server-side secrets such as the
OpenAI API key. It is intentionally excluded from the repository.

Example local `.env`:

```text
DEBUG=True
SECRET_KEY=django-insecure-local-dev-key-change-me
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=
APP_BASE_PATH=eventnow
STATIC_URL=/eventnow_static/
STATIC_ROOT=
SECURE_SSL_REDIRECT=False
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
SECURE_HSTS_SECONDS=0
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5.4-mini
```

Before making the repository public, rotate any local API keys, keep `.env` and
`db.sqlite3` out of git, and avoid publishing real admin credentials.

## Demo Accounts

For a public portfolio deployment, create fresh demo users in the deployed
database instead of publishing reusable credentials in this repository.

Useful roles to create:

| Role | Purpose |
|---|---|
| Admin / staff | Review models and records through Django Admin |
| Organizer | Create, publish and manage sample events |
| Attendee | Browse public events, register for sessions and test the AI assistant |

## Local Checks

The following checks were used during development:

```bash
python -B manage.py check
python -B manage.py makemigrations --check --dry-run
python -B manage.py test
git diff --check
```

At the latest local checkpoint, the test suite passes.

## Database Notes

The repository does not require a committed SQLite database. For a fresh local
or server install, run migrations and create your own admin/demo users:

```bash
python manage.py migrate
python manage.py createsuperuser
```

For portfolio demos, it is useful to create one organizer account, a few
attendee accounts, and several published events with tracks and sessions.

All demo event titles start with `DEMO:` or `Demo:` so they are easy to
identify in the database and UI.

## Project Highlights

The project covers the main workflows expected from a small event-management
platform:

- Landing page and authentication.
- Role-based authorization.
- Admin subscription management with archive support.
- Event CRUD.
- Track and session CRUD.
- Event scheduling.
- Public event website.
- Event registration with session selection.
- Registration tracking and capacity.
- Responsive and accessible UI.
- Clear workflows, navigation and feedback.
- GenAI advanced feature.

## AI Acknowledgment

OpenAI Codex was used during the development of this project as a learning and
coding assistant. In particular, Codex assistance was used to help plan the
EventNow feature roadmap, review Django implementation decisions, debug errors,
improve UI consistency, write and review tests, and draft project
documentation.

Codex assistance was also used to help implement the EventNow AI Assistant
feature. This includes the attendee chat interface, the Django endpoint that
receives assistant messages, the prompt structure used for event and session
recommendations, and the fallback behaviour used when the external AI service
is unavailable.

The implemented AI feature uses the OpenAI API through server-side Django code.
The API key is loaded from a local `.env` file and is not exposed to the
browser. The assistant only receives controlled EventNow context from the
database, such as published events, tracks, sessions, speakers, times,
registration status and remaining capacity. The assistant does not directly
perform registration or cancellation actions; users confirm those actions
through normal EventNow forms.
