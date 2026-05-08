# EventNow

EventNow is a Django web application for managing one-day events with tracks,
sessions, attendee registration, capacity tracking and organizer workflows.

This project was built for the INFS3202/7202 Web Information Systems final web
project. The implementation intentionally follows the course style: Django
models, forms, views, templates, Bootstrap, server-side validation and simple
role-based access control.

## Current Status

Implemented:

- Landing page, signup, login and POST-only logout.
- Organizer event CRUD.
- Track and session CRUD through Event Manager.
- Schedule view with 30-minute slots.
- Public event pages and attendee registration.
- Attendee My Events and read-only schedule pages.
- Attendee cancel registration flow.
- Registration tracking and session capacity.
- Django Admin for users, events, registrations and SaaS subscriptions.
- Responsive Bootstrap UI with mobile offcanvas navigation.
- GenAI attendee assistant for event/session guidance and recommendations.

Pending:

- Final deployment to UQCloud.
- Final feature declaration form.

## Run Locally

```bash
./venv/bin/python -B manage.py runserver
```

Optional AI assistant setup:

Create a `.env` file in the same folder as `manage.py`:

```env
OPENAI_API_KEY=your-new-api-key
OPENAI_MODEL=gpt-5.4-mini
```

Then run:

```bash
./venv/bin/python -B manage.py runserver
```

If `OPENAI_API_KEY` is not set, EventNow still works and the assistant falls
back to local EventNow data.

Open:

```text
http://127.0.0.1:8000/
```

## Run Checks And Tests

```bash
./venv/bin/python -B manage.py check
./venv/bin/python -B manage.py makemigrations --check --dry-run
./venv/bin/python -B manage.py test
git diff --check
```

## Demo Accounts

Demo login details are documented in:

```text
demo_accounts.md
```

Use the admin account for Django Admin:

```text
http://127.0.0.1:8000/admin/
```

Use organizer and attendee accounts through:

```text
http://127.0.0.1:8000/accounts/login/
```

## GenAI Declaration

The assessment specification allows the use of Generative AI, but requires that
its use is declared. EventNow will declare GenAI use in this README and in the
final feature declaration form.

Current GenAI use:

- AI tools were used as a development assistant for planning, code review,
  debugging, UI analysis and explanation of Django concepts.

Implemented GenAI feature:

- EventNow AI Session Assistant.
- The assistant is shown only to logged-in attendees.
- The chatbox sends messages to a Django view using HTMX `hx-post`, CSRF
  protection and Django partial templates, following the Applied Class 7
  pattern.
- The backend uses EventNow database context such as event details, tracks,
  sessions, speakers, times and remaining capacity.
- When attendees ask for recommendations on an event page, the backend can call
  the OpenAI API using the server-side `OPENAI_API_KEY` value loaded from `.env`.
- If the API key is missing or the API call fails, the assistant falls back to
  local deterministic guidance so the app remains usable.
- The assistant does not directly register or cancel attendance. It recommends
  sessions and links attendees back to normal EventNow forms where the user
  confirms any action.

## Notes For Marking

- The source of truth for features is the project specification in `docs/spec/`.
- Course tutorial patterns are in `docs/tutorials/`.
- The final deployed URL and any additional deployment notes must be added after
  UQCloud deployment.
