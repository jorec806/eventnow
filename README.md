# EventNow

EventNow is a Django web application built for the INFS3202/7202 Web
Information Systems final web project at the University of Queensland.

The chosen project option is **EventNow**, a SaaS-style event management
platform for one-day conferences, meetups and professional events. The
application allows organisers to create and publish events, arrange tracks and
sessions, and review registrations. Attendees can browse public events,
register for sessions, view their selected schedule, and cancel registrations.

The implementation uses a straightforward Django structure: models, forms,
views, templates, Bootstrap, Django authentication, server-side validation,
Django messages, role checks, and simple CRUD workflows. The goal is not to
over-engineer the system, but to provide a clear and defendable academic
implementation of the specification.

## Project Scope

EventNow supports three main user types:

- **Admin**: uses Django Admin to manage users, events, registrations and SaaS
  subscriptions.
- **Organizer**: creates events, tracks and sessions, publishes events, and
  reviews attendee registrations.
- **Attendee**: browses published events, registers for sessions, views a
  personal schedule, and cancels registrations.

The project uses SQLite for development, demonstration and the submitted
UQCloud deployment.

## Deployment

The deployed EventNow application is available at:

```text
https://infs3202-3986ad7c.uqcloud.net/eventnow/
```

Useful deployed URLs:

```text
Landing page: https://infs3202-3986ad7c.uqcloud.net/eventnow/
Browse events: https://infs3202-3986ad7c.uqcloud.net/eventnow/browse/
Login: https://infs3202-3986ad7c.uqcloud.net/eventnow/accounts/login/
Django Admin: https://infs3202-3986ad7c.uqcloud.net/eventnow/admin/
```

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

## Local Setup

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

## Optional AI Setup

Create a `.env` file in the same directory as `manage.py`:

```env
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-5.4-mini
```

The `.env` file must not be committed or submitted publicly.

## Demo Accounts

These accounts are included in the submitted SQLite database and can be used
for marking and manual testing.

### Admin

Use this account for Django Admin:

| Field | Value |
|---|---|
| URL | `https://infs3202-3986ad7c.uqcloud.net/eventnow/admin/` |
| Username | `admin` |
| Email | `admin@test.com` |
| Password | `password123` |
| Role | Superuser / staff |

### Organizer

Use this account to create, manage, publish and review events:

| Field | Value |
|---|---|
| URL | `https://infs3202-3986ad7c.uqcloud.net/eventnow/accounts/login/` |
| Username | `demo.organizer@eventnow.test` |
| Email | `demo.organizer@eventnow.test` |
| Password | `password123` |
| Role | Organizer |

### Attendees

Use these accounts to browse events, register for sessions, view schedules and
test the attendee AI assistant:

| Username / Email | Password | Role |
|---|---|---|
| `demo.attendee1@eventnow.test` | `password123` | Attendee |
| `demo.attendee2@eventnow.test` | `password123` | Attendee |
| `demo.attendee3@eventnow.test` | `password123` | Attendee |
| `demo.attendee4@eventnow.test` | `password123` | Attendee |
| `demo.attendee5@eventnow.test` | `password123` | Attendee |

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

For the academic demonstration, the SQLite database includes demo users,
published demo events, tracks, sessions and registrations. The database is used
to make manual marking and AI feature testing easier.

The submitted database contains:

- 7 official demo users.
- 1 admin user.
- 1 organizer user.
- 5 attendee users.
- 1 active organizer subscription.
- 34 published demo events.
- 102 demo tracks.
- 408 demo sessions.
- 9 demo registrations.
- 27 selected demo registration sessions.

All demo event titles start with `DEMO:` or `Demo:` so they are easy to
identify in the database and UI.

## Assessment Mapping

The project addresses the main EventNow specification requirements:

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

Before final submission, the completed feature declaration form should be
included in the submitted zip file.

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
