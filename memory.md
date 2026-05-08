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
- Rich demo event data can be generated with `./venv/bin/python -B manage.py seed_demo_events`.
- Local demo database is cleaned to 7 official users: 1 admin, 1 organizer and 5 attendees.
- All 34 demo events are owned by `demo.organizer@eventnow.test`.

Validation status:

- `./venv/bin/python -B manage.py check` passes.
- `./venv/bin/python -B manage.py makemigrations --check --dry-run` has no pending migrations.
- `./venv/bin/python -B manage.py test` passes with 54 tests.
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
| 5.1 GenAI/advanced feature | Complete locally | EventNow AI Session Assistant has attendee-only chat UI, Django endpoint, DB-backed guidance and optional OpenAI session recommendations through `OPENAI_API_KEY`. |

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

Implemented locally:

- EventNow AI Assistant appears for logged-in attendees on landing and public attendee pages.
- The assistant uses EventNow database context instead of being a generic chatbot.
- It can summarise registered events, guide registration/cancellation, recommend sessions inside a current event, and recommend published events globally when the attendee is not viewing a specific event.
- Free-text attendee preferences such as “I want to learn Linux deployment” trigger AI recommendations, not only fixed command buttons.
- Exact personal data requests such as “show my schedule” are answered from the database, not invented by the model.
- OpenAI calls are optional and server-side through `.env`. If the key is missing or the API fails, the assistant falls back to deterministic EventNow guidance.
- Tests mock the LLM path, so local tests do not require network access or a real API key.

The spec says GenAI is worth 15 marks and warns that a basic chatbot only gets about 7.5. This implementation is more defendable because it is domain-specific and uses EventNow data.

## Important Design Decisions

- Keep events single-day: `event_date`, `start_time`, `end_time`.
- Sessions store only `start_time` and `end_time`, not dates.
- Time dropdowns use 30-minute slots from `06:00` to `00:00`.
- `Session.display_title` hides repeated prefixes like `Track: Session` in presentation only; database values are not changed.
- Attendees can cancel their own confirmed event registration from `My Events` using a POST-only confirmation modal. They can view their selected schedule read-only.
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
- `events/management/commands/seed_demo_events.py` — reproducible rich DEMO event data for AI/manual testing.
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

Regenerate rich DEMO event data:

```bash
./venv/bin/python -B manage.py seed_demo_events
```

## Remaining Roadmap, Ordered By Difficulty

### 1. AI Integration / Advanced Feature — medium/hard

This is implemented locally.

Recommended concept: EventNow AI Session Assistant.

Phase 1 completed:

- Added a floating attendee-only assistant button on public attendee pages.
- Added a Messenger-style chatbox UI with deterministic preview responses.
- No LLM calls yet. This is intentionally only the UI shell so the next phase can connect HTMX/server logic cleanly.
- Current tests confirm the widget is hidden for anonymous users and organizers, and visible for logged-in attendees.

Phase 2 completed:

- Added a Django POST endpoint for attendee assistant messages.
- The chatbox now sends messages to the server with HTMX `hx-post`, Django CSRF protection and partial template responses, following Applied Class 7.
- The server replies with real EventNow data: registered events, published event sessions, registration guidance and cancellation guidance.
- The assistant still does not perform destructive CRUD directly. It guides the attendee and links to normal Django pages/forms where the user confirms actions.
- Temporary chat history is stored in `request.session["ai_chat_history"]`, following the Applied Class 7 server-side session pattern. It survives page navigation and is cleared on logout.
- Tests confirm the endpoint is attendee-only, POST-only and uses real event/session/registration data.
- The assistant appears on the landing page for logged-in attendees, not for anonymous users, organizers or admins.

Phase 3 completed:

- Added `events/ai.py` to isolate OpenAI API logic from regular Django views.
- Attendee preferences plus event/session context are sent server-side to OpenAI when `OPENAI_API_KEY` is set.
- Default model is `gpt-5.4-mini`, overrideable with `OPENAI_MODEL` in `.env`.
- API key is loaded from `.env` with `python-dotenv`, following Applied Class 7, and `.env` is not committed.
- If the API key is missing or the call fails, the assistant falls back to local deterministic EventNow guidance.
- Tests mock the LLM call so automated tests never require a real API key.
- When the attendee asks for recommendations outside a specific event, the assistant searches published EventNow events and recommends up to 3 matching events. Draft/unpublished events are excluded.
- Global event recommendations exclude events the attendee is already registered for, so the assistant suggests new options instead of repeating current registrations.
- Free-text preference messages now trigger recommendations, which makes the assistant feel less button-driven while still keeping Django in control of the data.

Why this is better than a basic chatbot:

- It is domain-specific.
- It uses existing EventNow data.
- It supports attendee decision-making.
- It is explainable in code review.

Tests added:

- Widget visibility is attendee-only.
- AI endpoint is attendee-only and POST-only.
- Endpoint uses real event/session/registration data.
- Landing AI widget visibility is attendee-only.
- Published-event recommendation works without a current event.
- AI event recommendations do not include events where the attendee already has a confirmed registration.
- Free-text preferences trigger the AI recommendation path.
- My schedule responses are built from the database.
- LLM path is mocked in tests, so tests do not require network access or an API key.

### 2. README Final — medium

Draft README exists and includes the local GenAI declaration. Finalize after deployment.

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
