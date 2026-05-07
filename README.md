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

Pending:

- GenAI advanced feature.
- Final deployment to UQCloud.
- Final feature declaration form.

## Run Locally

```bash
./venv/bin/python -B manage.py runserver
```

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

Planned GenAI feature:

- EventNow AI Session Assistant.
- The assistant will help attendees understand an event and receive session
  recommendations based on their preferences.
- The LLM API key will be kept server-side and must not be committed.
- The feature will follow the course Applied Class 7 pattern: Django view,
  HTMX request, server-side LLM call and partial template response.

This section must be updated after the AI feature is implemented.

## Notes For Marking

- The source of truth for features is the project specification in `docs/spec/`.
- Course tutorial patterns are in `docs/tutorials/`.
- The final deployed URL and any additional deployment notes must be added after
  UQCloud deployment.
