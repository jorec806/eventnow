# EventNow Code Review Training Plan

> Purpose: prepare for the Week 12 Project Demonstration and Code Review by
> following the applied classes as the main route, while practising directly on
> the EventNow project.

## Practice Rules

- No `Ctrl+F`.
- No AI assistant during the mock interview.
- No web search.
- Navigate by folder structure, file names and memory.
- For every explanation, use this pattern:
  1. User action or URL.
  2. `urls.py`.
  3. View function.
  4. Model, form or query.
  5. Template, static CSS or JavaScript.
  6. Final result shown to the user.

## Marking Symbols

- `[ ]` Not attempted yet.
- `[✓]` Completed confidently.
- `[X]` Needs revision.

## Overall Rubric

| Area | Target | Status |
|---|---|---|
| Basic edit | Navigate quickly, edit correctly, explain why it works. | `[ ]` |
| Intermediate understanding | Explain one feature across URLs, views, models/forms and templates. | `[ ]` |
| Advanced implementation | Explain deeper logic across multiple files and edge cases. | `[ ]` |

---

# Phase 0 — AC1 Refresh: UQCloud, SSH, Linux And Nginx

Tutorial base: Applied Class 1.

EventNow link: this explains the environment where the final project is deployed,
but it is mostly conceptual. It is not a heavy coding phase.

## What To Know

- What UQCloud is.
- What the UQCloud web address and SSH address are.
- Why SSH is needed.
- Basic commands: `pwd`, `cd`, `ls`, `cd ..`.
- What `/var/www` is used for.
- What `/var/www/djangoapps/eventnow` contains.
- What `/var/www/htdocs/eventnow_static` contains.
- What Nginx does before Django receives a request.

## Generic Example First

A simple HTML site can live inside `/var/www/htdocs`. When the browser requests
the page, Nginx serves the file directly. A Django app is different: Nginx
receives the public request, then forwards dynamic work to a Python application
server such as Gunicorn.

## EventNow Refresh Questions

- `[ ]` Explain how you SSH into the UQCloud zone.
- `[ ]` Explain why EventNow files are under `/var/www/djangoapps/eventnow`.
- `[ ]` Explain why static files are collected into `/var/www/htdocs/eventnow_static`.
- `[ ]` Explain what Nginx does in one sentence.
- `[ ]` Explain why the deployed URL starts with `/eventnow/`.
- `[ ]` Explain why you do not use `python manage.py runserver` for the deployed site.

Result: `[ ]`

---

# Phase 1 — AC2: Django Project Flow, URLs, Views And Templates

Tutorial base: Applied Class 2.

EventNow link: this is the backbone of the whole project. Every page follows the
same request path: URL -> view -> template.

## Files To Know

- `config/urls.py`
- `accounts/urls.py`
- `events/urls.py`
- `accounts/views.py`
- `events/views.py`
- `templates/landing.html`
- `templates/base.html`
- `templates/base_public.html`
- `templates/base_auth.html`

## Generic Example First

If a user opens `/books/`, Django checks project `urls.py`, finds a route that
includes the `books` app, then checks `books/urls.py`, calls a view such as
`book_list`, and the view returns `render(request, "books/list.html", context)`.
The template receives variables from `context` and displays HTML.

## EventNow Mini Exam

- `[ ]` Explain what happens when a user opens `/eventnow/`.
- `[ ]` Explain what happens when a user opens `/eventnow/browse/`.
- `[ ]` Point to where the landing route is defined.
- `[ ]` Point to where Browse Events route is defined.
- `[ ]` Explain why UQCloud URLs start with `/eventnow/`.
- `[ ]` Basic edit: change the landing page H1 text.
- `[ ]` Basic edit: change a navbar label.

Result: `[ ]`

---

# Phase 2 — Templates, Bootstrap-Style Layout And Static CSS

Tutorial base: Applied Classes 3 and 4, plus static/template ideas used later.

EventNow link: this is where visible UI changes happen. Most basic code review
edits will probably be in templates or CSS.

## Files To Know

- `templates/landing.html`
- `templates/events/browse.html`
- `templates/events/public_event.html`
- `templates/events/dashboard.html`
- `templates/events/event_manager.html`
- `templates/events/attendee_events.html`
- `templates/events/attendee_schedule.html`
- `static/css/eventnow.css`

## Generic Example First

A card might loop over `products` with `{% for product in products %}`. If the
marker asks to show `Price: $10`, you add text inside the loop and use
`{{ product.price }}`. If they ask to change button colour, you change a CSS
class or the rule that styles that class.

## EventNow Mini Exam

- `[ ]` Explain `{% extends %}` and `{% block %}` using one EventNow template.
- `[ ]` Explain `{% url %}` using a Browse/Event link.
- `[ ]` Explain `{% if %}` using logged-in vs anonymous navbar behaviour.
- `[ ]` Explain `{% for %}` using event cards or sessions.
- `[ ]` Basic edit: change `View event` button text.
- `[ ]` Basic edit: add `Event:` before event card titles.
- `[ ]` Basic edit: change the Browse Events heading.
- `[ ]` Explain where the visual theme is defined.

Result: `[ ]`

---

# Phase 3 — Forms And CRUD: Create, Read, Update, Delete

Tutorial base: Applied Class 6 CRUD/form pattern.

EventNow link: organizer event management is the largest CRUD area in the
project.

## Files To Know

- `events/models.py`
- `events/forms.py`
- `events/views.py`
- `templates/events/event_form.html`
- `templates/events/track_form.html`
- `templates/events/session_form.html`
- `templates/events/dashboard.html`
- `templates/events/event_manager.html`

## Generic Example First

For a `Book` CRUD app, a create view uses `BookForm(request.POST)`, checks
`form.is_valid()`, saves the object, adds a message, and redirects. Edit loads
an existing object, delete confirms with POST, and list shows objects from a
queryset.

## EventNow Mini Exam

- `[ ]` Explain Event create from URL to form save.
- `[ ]` Explain Event edit from URL to form save.
- `[ ]` Explain Event delete and why it uses POST.
- `[ ]` Explain publish/unpublish and why it uses POST.
- `[ ]` Explain Track create/edit/delete.
- `[ ]` Explain Session create/edit/delete.
- `[ ]` Explain `form.save(commit=False)` with organizer ownership.
- `[ ]` Basic edit: add one extra field display to private event cards.

Result: `[ ]`

---

# Phase 4 — Authentication, Users, Roles And Permissions

Tutorial base: Django authentication and authorization concepts from the later
applied classes.

EventNow link: this controls who sees attendee pages, organizer pages and admin
pages.

## Files To Know

- `accounts/models.py`
- `accounts/forms.py`
- `accounts/views.py`
- `accounts/decorators.py`
- `accounts/admin.py`
- `templates/accounts/login.html`
- `templates/accounts/signup.html`
- `templates/base_public.html`
- `templates/base_auth.html`

## Generic Example First

A site may have `student_required(view_func)`. The decorator checks
`request.user`, redirects or shows an error if the role is wrong, and otherwise
calls the original view. This avoids repeating the same permission check in
every view.

## EventNow Mini Exam

- `[ ]` Explain the custom `User` model.
- `[ ]` Explain the `role` field.
- `[ ]` Explain organizer vs attendee login flow.
- `[ ]` Explain `organizer_required`.
- `[ ]` Explain `attendee_required`.
- `[ ]` Explain why admin uses `is_staff`/`is_superuser`, not `role`.
- `[ ]` Explain CSRF in logout/delete/publish forms.
- `[ ]` Basic edit: change login page button text.

Result: `[ ]`

---

# Phase 5 — EventNow Registration, Capacity And Clash Validation

Tutorial base: form validation and model relationships from the CRUD/form
applied classes.

EventNow link: this is the most project-specific workflow. It extends the
tutorial pattern with event/session booking rules.

## Files To Know

- `registrations/models.py`
- `registrations/forms.py`
- `events/views.py`
- `templates/registrations/attendee_form.html`
- `templates/events/attendee_events.html`
- `templates/events/attendee_schedule.html`
- `templates/events/public_event.html`

## Generic Example First

If a user books classes, one table can represent the booking itself and another
table can represent the selected class sessions. The form validates that the
selected classes belong to the event, are not full, and do not overlap.

## EventNow Mini Exam

- `[ ]` Explain `Registration`.
- `[ ]` Explain `RegistrationSession`.
- `[ ]` Explain why there are two registration tables.
- `[ ]` Explain session capacity validation.
- `[ ]` Explain schedule clash validation.
- `[ ]` Explain cancel registration.
- `[ ]` Explain why cancelled registrations do not count toward capacity.
- `[ ]` Explain what happens if an event is unpublished after registration.
- `[ ]` Basic edit: change text on the cancel registration button/modal.

Result: `[ ]`

---

# Phase 6 — Event Manager And Schedule UI

Tutorial base: Django templates, loops, conditionals and static CSS. This phase
is also strongly tied to EventNow's own requirements.

EventNow link: tracks, sessions and 30-minute slots become the organizer and
attendee schedule views.

## Files To Know

- `events/models.py`
- `events/forms.py`
- `events/views.py`
- `templates/events/event_manager.html`
- `templates/events/schedule_view.html`
- `templates/events/session_form.html`
- `static/css/eventnow.css`

## Generic Example First

A timetable can be built by creating a list of time slots, grouping items by
category, and rendering a table where each category is a column and each time
slot is a row.

## EventNow Mini Exam

- `[ ]` Explain why events are single-day.
- `[ ]` Explain 30-minute slot generation.
- `[ ]` Explain session minimum duration.
- `[ ]` Explain why sessions cannot be outside event time.
- `[ ]` Explain overlap validation within a track.
- `[ ]` Explain why schedule view is read-only.
- `[ ]` Explain `Session.color_class`.
- `[ ]` Basic edit: change a schedule label or capacity display.

Result: `[ ]`

---

# Phase 7 — AI Assistant

Tutorial base: GenAI integration concepts, `.env`, server-side API calls and
small dynamic UI updates from the AI-related applied class.

EventNow link: the assistant is an attendee-facing feature that uses EventNow
data to answer scoped questions and recommend events.

## Files To Know

- `events/ai.py`
- `events/views.py`
- `events/urls.py`
- `templates/events/partials/_ai_assistant_widget.html`
- `templates/events/partials/_ai_chat_message.html`
- `templates/events/partials/_ai_chat_exchange.html`
- `static/js/ai_assistant.js`
- `config/settings.py`
- `.env.example`

## Generic Example First

A chatbot form can send a POST request to Django. Django reads the message,
loads safe context from the database, calls an AI model server-side, and returns
a small HTML response that updates the chat area.

## EventNow Mini Exam

- `[ ]` Explain why the API key is not in JavaScript.
- `[ ]` Explain how `.env` is loaded.
- `[ ]` Explain the AI endpoint route.
- `[ ]` Explain what the JavaScript does in the assistant.
- `[ ]` Explain what context Django sends to AI.
- `[ ]` Explain fallback behaviour if AI fails.
- `[ ]` Explain why AI does not directly perform destructive CRUD.
- `[ ]` Explain attendee-only visibility.
- `[ ]` Basic edit: change assistant welcome text.

Result: `[ ]`

---

# Phase 8 — UQCloud Deployment

Tutorial base: Applied Class 1 UQCloud/Nginx concepts, Applied Class 2 Django
deployment flow, and static file handling from later applied classes.

EventNow link: this explains how the final project runs on UQCloud.

## Files And Remote Concepts To Know

- `config/settings.py`
- `config/urls.py`
- `requirements.txt`
- `manage.py`
- UQCloud app path: `/var/www/djangoapps/eventnow`
- Static path: `/var/www/htdocs/eventnow_static`
- Gunicorn service: `eventnow.service`
- Nginx path: `/eventnow/`

## Generic Example First

In production, the browser does not talk to `runserver`. Nginx receives the
public request, proxies dynamic Django pages to Gunicorn, and serves collected
static files from a public static directory.

## EventNow Mini Exam

- `[ ]` Explain why we do not use `runserver` on UQCloud.
- `[ ]` Explain Gunicorn.
- `[ ]` Explain Nginx reverse proxy.
- `[ ]` Explain `collectstatic`.
- `[ ]` Explain `STATIC_ROOT` and `STATIC_URL`.
- `[ ]` Explain `ALLOWED_HOSTS`.
- `[ ]` Explain `CSRF_TRUSTED_ORIGINS`.
- `[ ]` Explain why `/eventnow/` is used.
- `[ ]` Explain how to restart the service.

Result: `[ ]`

---

# Final Mock Code Review

## Basic Edit Question

- `[ ]` Navigate to the correct file without search.
- `[ ]` Make the change correctly.
- `[ ]` Explain why the change works.
- `[ ]` Verify in browser or explain where it appears.

Result: `[ ]`

## Intermediate Question

- `[ ]` Explain one feature end-to-end.
- `[ ]` Show route.
- `[ ]` Show view.
- `[ ]` Show model/form.
- `[ ]` Show template.
- `[ ]` Explain user-facing result.

Result: `[ ]`

## Advanced Question

- `[ ]` Explain cross-file implementation.
- `[ ]` Explain validation/security/edge case.
- `[ ]` Explain why design choices are simple and course-aligned.
- `[ ]` Mention limitations honestly.

Result: `[ ]`

---

# Weak Spots To Drill

- `[ ]` Manual navigation without search.
- `[ ]` Remembering exact file locations.
- `[ ]` Explaining registration vs registration session.
- `[ ]` Explaining decorators clearly.
- `[ ]` Explaining AI without overclaiming.
- `[ ]` Explaining deployment without saying `runserver`.
- `[ ]` Making a live template edit calmly.
