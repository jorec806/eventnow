# EventNow — Working Memory

> Read this before changing code. Last updated: 2026-05-07.

## Source Of Truth

1. `docs/spec/ProjectDesignDocSpecification_converted.md` — final assessment/rubric source of truth.
2. `docs/spec/INFS3202_7202_DesignDocument_GettingStartedGuide.md` — design context.
3. `docs/tutorials/` — preferred course style and complexity level.
4. Current code and tests.

Keep the project academic, clear, and easy to explain in code review. Prefer Django server-side templates, Bootstrap, forms, views, models, auth, messages, ownership checks, and POST actions. Do not introduce React, Next.js, DRF, microservices, drag-and-drop, complex APIs, or deployment complexity unless required.

## Current Project State

EventNow is a Django SaaS-style event management app for organisers and attendees.

Implemented core stack:

- Django project in `config/`.
- Apps: `accounts`, `events`, `registrations`.
- SQLite local database: `db.sqlite3`.
- Templates in `templates/`, CSS in `static/css/eventnow.css`.
- Bootstrap 5 and Bootstrap Icons via CDN.
- Custom user model: `accounts.User` with unique email and role (`organizer` or `attendee`). Admin users are identified with Django `is_staff` / `is_superuser`.
- Demo accounts are documented in `demo_accounts.md`.

Validation status:

- `./venv/bin/python -B manage.py check` passes.
- `./venv/bin/python -B manage.py makemigrations --check --dry-run` has no pending migrations.
- `./venv/bin/python -B manage.py test` passes with 44 tests.
- `git diff --check` passes.
- Manual smoke test through flows 1-9 was completed on 2026-05-07. 4.1 and 4.2 are considered complete.

## Current Rubric Status

| Rubric | Status | Notes |
|---|---|---|
| 1.1 Deployment + login accounts | Pending | Must be done last on UQCloud. Demo accounts exist locally. |
| 2.1 Landing + login | Complete | Landing, signup, login, logout and role-aware navbar are implemented. |
| 2.2 Role authorization | Complete | Organizer/attendee decorators, ownership checks and POST-only destructive actions are implemented. |
| 2.3 Admin subscriptions | Complete | Organizer subscriptions exist, existing organizers are backfilled, new organizer signups auto-create active subscriptions, and Admin supports list/edit/archive/paging. |
| 2.4 Event CRUD | Complete | Organizers can create/list/edit/delete/publish their own events. |
| 2.5 Event session CRUD | Complete | Tracks and sessions can be created/listed/edited/deleted through Event Manager. |
| 3.1 Arrange/schedule sessions | Complete | Schedule view uses tracks, 30-minute slots and validated session times. |
| 3.2 Public event website + registration | Complete | Browse, public event pages and attendee registration are implemented. |
| 3.3 Registration tracking + capacity | Complete | Organizer registration manager and capacity indicators are implemented. |
| 4.1 UI responsive/accessibility | Complete | Bootstrap responsive layout, mobile offcanvas nav, accessible labels/modals/messages, keyboard focus styles, accessible track collapse, session selection state, and responsive cards were manually checked. |
| 4.2 Workflow/navigation/feedback | Complete | Organizer, attendee, public, admin, redirects, messages and role navigation were manually reviewed and covered by tests. |
| 5.1 GenAI/advanced feature | Pending | Recommended next: AI session recommendation assistant. |

## Implemented Features Against The Spec

### Rubric 2.1 — Landing And Login

Implemented:

- Landing page at `/`.
- Signup at `/accounts/signup/`.
- Login at `/accounts/login/`.
- Logout at `/accounts/logout/` is POST-only.
- Password authentication is used; no social login.
- Navbar dropdown shows role-appropriate action:
  - attendee: `My Events`
  - organizer: `Manage Events`
  - admin: `Admin`

### Rubric 2.2 — Role Authorization

Implemented:

- `organizer_required` and `attendee_required` decorators in `accounts/decorators.py`.
- Organizers can only access their own events.
- Attendees cannot access organizer dashboard/manager pages.
- Admin uses Django Admin and is not checked by `role`.
- Destructive actions use POST with CSRF.

### Rubric 2.3 — SaaS Subscriptions Admin

Implemented:

- `Subscription` model exists in `accounts/models.py`.
- A subscription represents the SaaS subscription/account state for an organizer.
- Every existing organizer is backfilled with an active subscription by migration `accounts.0004_create_organizer_subscriptions`.
- New organizer signups automatically create an active `Subscription`.
- Attendee signups do not create subscriptions.
- Subscriptions are manageable through Django Admin.
- Django Admin supports list/edit/paging through `SubscriptionAdmin`.
- Archive is implemented as a soft state change: `status='archived'`.
- `SubscriptionAdmin` includes an `Archive selected subscriptions` action.
- Hard delete is disabled in Admin to keep archive behavior clear and defendable.

### Rubric 2.4 — Event CRUD

Implemented:

- Organizer dashboard at `/events/`.
- Create event: `/events/create/`.
- Edit event: `/events/<int:pk>/edit/`.
- Delete event by POST: `/events/<int:pk>/delete/`.
- Publish/unpublish by POST: `/events/<int:pk>/publish/`.
- Private event cards show status, date/time/location, track/session counts, and only `Manage` / `Delete`.

### Rubric 2.5 — Track And Session CRUD

Implemented:

- Event Manager at `/events/<int:pk>/manage/`.
- Tracks: create/edit/delete.
- Sessions: create/edit/delete.
- Track order is internal; hidden from forms.
- Max 4 tracks per event.
- Sessions require valid 30-minute time slots and minimum 1 hour duration.
- Sessions must be inside the event start/end time.
- Overlap is blocked within the same track.

### Rubric 3.1 — Arrange And Schedule Sessions

Implemented:

- Schedule view at `/events/<int:pk>/schedule/`.
- Tracks are columns and 30-minute time slots are rows.
- Long sessions repeat their information across occupied 30-minute blocks.
- Schedule view is read-only/visual; editing is centralized in Event Manager.
- Pastel session color classes are generated by `Session.color_class` without a database field.

### Rubric 3.2 — Public Event Website And Registration

Implemented:

- Browse public events at `/browse/`.
- Public event page at `/events/<slug:slug>/`.
- Attendee registration at `/events/<slug:slug>/register/`.
- Registration page uses the schedule grid as the session-selection UI.
- Minimal vanilla JS supports card selection and clash modal.
- Server-side validation still enforces capacity, event membership, and clash rules.
- If attendee is already registered, public event page shows `View My Schedule` instead of registration CTA.
- Attendee registered-events dashboard at `/my-events/`.
- Attendee event cards include separate actions for `View event` and `View my schedule`.
- Attendees can cancel their own event registration from `/my-events/` using a POST-only confirmation modal.
- Cancelled registrations are kept for history but no longer count toward capacity.
- Attendees can register again after cancellation; the existing registration is reactivated instead of creating a duplicate.
- Attendee read-only schedule at `/events/<slug:slug>/my-schedule/`.
- If an organizer unpublishes an event, it is hidden from attendee `My Events` and direct attendee schedule links redirect back with a message.

### Rubric 3.3 — Registration Tracking And Capacity

Implemented:

- Registration Manager at `/events/<int:pk>/registrations/`.
- Organizer sees attendees, selected sessions, and registration status for their own event.
- Capacity is visible in Event Manager, Schedule View, Public Event Page, and Attendee Schedule.
- Registration Manager intentionally does not duplicate the session capacity panel to keep the attendee table clean.

### Rubric 4 — UI / UX

Implemented:

- Consistent Bootstrap styling and EventNow CSS tokens.
- Public and private event cards are intentionally different.
- Messages are overlayed and do not push layout.
- Role navigation is simplified through user dropdown.
- Mobile navbars use Bootstrap offcanvas menus instead of collapsed menus that push page content down.
- Public pages use a flex `public-page-shell` so short pages push the footer to the bottom without hard-coded viewport calculations.
- Attendee `My Events` uses a custom responsive grid with max-width cards so event cards do not stretch into banners on iPad/desktop.
- Forms use explicit labels and error messages.
- Modals use labelled headers and close buttons.
- Track collapse controls use real buttons with `aria-expanded` / `aria-controls`.
- Attendee session selection uses real buttons and exposes selection state with `aria-pressed`.
- Focus-visible styling is present for keyboard navigation.
- Schedule/registration tables use responsive wrappers for narrow screens.

Current status:

- Rubric 4.1 and 4.2 are considered complete after manual desktop/iPad/mobile checks and responsive card fixes.
- Do one final smoke walkthrough before submission after AI and deployment are added.

### Rubric 5.1 — Advanced Feature

Not implemented yet.

Recommended next feature: AI attendee assistant for session recommendations.

The spec says GenAI is worth 15 marks and warns that a basic chatbot only gets about 7.5. So the AI feature should do something specific to EventNow, not just generic chat.

## Important Design Decisions

- Keep events single-day: `event_date`, `start_time`, `end_time`.
- Sessions store only `start_time` and `end_time`, not dates.
- Time dropdowns use 30-minute slots from `06:00` to `00:00`.
- `Session.display_title` hides repeated prefixes like `Track: Session` in presentation only; database values are not changed.
- Attendee cannot edit/cancel registration because the spec does not require a mini CRUD for attendee registrations. They can view their registered events and selected schedule read-only.
- Registration duplicate prevention is intentional: one confirmed registration per attendee/event.
- Use `full_clean()`/forms for business validation. Direct `.save()` does not automatically run model `clean()`.
- Organizer signups create active SaaS subscriptions automatically. Existing organizers are aligned by migration.

## Key Files

- `accounts/models.py` — User and Subscription.
- `accounts/forms.py` — Login and signup forms.
- `accounts/decorators.py` — role decorators.
- `accounts/views.py` — landing, auth, logout.
- `events/models.py` — Event, Track, Session, time slot rules.
- `events/forms.py` — EventForm, TrackForm, SessionForm.
- `events/views.py` — organizer, public, attendee flows.
- `events/urls.py` — all app routes.
- `events/tests.py` — main test suite.
- `registrations/models.py` — Registration and RegistrationSession.
- `registrations/forms.py` — RegistrationForm with capacity/clash validation.
- `templates/` — real templates only. `mockups/` was removed.
- `static/css/eventnow.css` — all custom UI styles.

## Current Local Commands

Run server:

```bash
./venv/bin/python -B manage.py runserver
```

Run tests:

```bash
./venv/bin/python -B manage.py test
```

Run project checks:

```bash
./venv/bin/python -B manage.py check
./venv/bin/python -B manage.py makemigrations --check --dry-run
git diff --check
```

## Remaining Roadmap, Ordered By Difficulty

### 1. AI Integration / Advanced Feature — medium/hard

This is the next implementation task.

Recommended concept: EventNow AI Session Assistant.

Best simple implementation:

- Attendee enters preferences on a public event or registration page, e.g. “I like Django, cloud, beginner-friendly talks”.
- Server-side Django view sends event sessions + preferences to LLM.
- LLM returns ranked session recommendations with short reasons.
- UI displays recommendations and guides attendee to select/register for those sessions.
- Do not make the AI directly book sessions unless it remains easy to validate and explain.
- Keep API key server-side, probably from environment variable.
- Follow Applied Class 7 pattern: server-side request, prompt, response rendered into page/partial.

Why this is better than a basic chatbot:

- It is domain-specific.
- It uses existing EventNow data.
- It supports attendee decision-making.
- It is explainable in code review.

Tests to add:

- AI page/view requires attendee or public access depending design.
- Prompt builder includes only event/session data needed.
- If API fails, page shows fallback message.
- If no sessions exist, assistant gives a clean empty state.

### 2. README Final — medium

Create only after AI is done.

Must include:

- Project overview.
- How to run locally.
- How to run tests.
- Demo accounts.
- Implemented feature list mapped to rubric.
- Known limitations.
- Deployment URL once deployed.
- GenAI usage declaration.

### 3. Feature Declaration Form — medium

Fill after README and deployment URL exist.

Declare honestly:

- Implemented URLs.
- Demo accounts.
- Which rubric items are complete.
- AI feature details.
- Any limitations.

### 4. Deployment To UQCloud — hardest / last

Spec requires deployment for 10 marks.

Preferred course-aligned path:

- UQCloud Zone.
- Gunicorn service.
- Nginx reverse proxy.
- `ALLOWED_HOSTS` for UQCloud domain.
- `CSRF_TRUSTED_ORIGINS` for HTTPS domain.
- `DEBUG=False`.
- Secret key from environment variable.
- Static files via `STATIC_ROOT` and `collectstatic`.
- Decide whether to keep SQLite for simple deployment or migrate to a cloud-friendly DB if required by UQCloud setup.
- Provide final URL and login details.

Do deployment after AI and final local QA.

## Completed Smoke Test

Completed manually and with automated tests on 2026-05-07.

Manual flows completed:

- Anonymous: landing, browse, public event, login redirects.
- Organizer: create/edit/delete event, manage tracks/sessions, publish, schedule, registrations.
- Attendee: browse, register with schedule selection, clash modal, My Events, My Schedule.
- Admin: `/admin/` login and model visibility.
- Responsive: desktop/iPad/mobile-ish viewport for navbar/cards/forms.
- Edge cases: registered event later unpublished, direct attendee schedule URL, role/ownership checks, POST-only logout/delete/publish actions.

Automated verification:

- `./venv/bin/python -B manage.py check`
- `./venv/bin/python -B manage.py makemigrations --check --dry-run`
- `./venv/bin/python -B manage.py test`
- `git diff --check`

Do not reopen completed UI work unless a real blocker appears.

## Do Not Reintroduce

- `mockups/` as active source; it was intentionally removed.
- `mejoras.md`; it was temporary backlog and removed.
- React/Next.js/DRF unless explicitly required later.
- Complex attendee registration CRUD unless spec changes.
- Drag-and-drop scheduling.
- External calendar integration.
