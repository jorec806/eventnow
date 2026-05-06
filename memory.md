# EventNow — Memory & Checkpoint

> Leer SIEMPRE al iniciar sesión antes de tocar código.
> Última actualización: 2026-05-06

---

## Source of Truth

Orden de autoridad para decisiones del proyecto:

1. `spec/ProjectDesignDocSpecification_converted.md` — fuente principal para evaluación, entrevista/code review y alcance final.
2. `spec/INFS3202_7202_DesignDocument_GettingStartedGuide.md` — guía de contexto para el design document y proyecto.
3. Tutoriales en `tutorials/` — fuente principal de estilo técnico, nivel de complejidad y patrones esperados por el teaching team.
4. `memory.md` — decisiones locales y checkpoint operativo de EventNow.
5. Código actual — refleja avance real, pero puede estar incompleto o necesitar alineación.
6. `mockups/bootstrap/` — referencia visual para convertir a templates Django reales.

`README.md` fue eliminado el 2026-05-01 porque estaba desactualizado. El README debe recrearse al final, cuando exista una versión funcional y se pueda declarar honestamente qué features están implementadas, cómo correr el proyecto y dónde se usó GenAI.

---

## Principio de Implementación

Objetivo: máxima claridad para el assessment y la entrevista, sin sobrearquitectura.

- Usar Django simple, server-side templates, Bootstrap 5, forms, views, models, auth, messages y CRUD.
- Preferir patrones de los tutoriales antes que soluciones modernas innecesarias.
- No usar React, Next.js, microservicios, APIs complejas, DRF, allauth ni deployment prematuro salvo que el spec lo exija.
- No agregar dependencias nuevas sin necesidad clara.
- Todo código, variables, funciones, clases y comentarios deben estar en inglés.
- Conversación con Jose: español.
- Cada feature debe ser fácil de explicar en una entrevista.

---

## Checkpoint Actual

**Estado general:** A1 Design Document entregado. El proyecto Django carga correctamente en local. La capa de modelos, Django Admin, auth, routing base, Event CRUD, Event Manager, Schedule View, public event pages, attendee registration, Registration Manager y polish/test coverage están avanzados. Fase 2, Fase 2A, Fase 3, Fase 4, Fase 5, Fase 6, Fase 7 y Fase 8 están completas siguiendo Django server-side templates, Bootstrap, forms, views simples, messages, POST actions y ownership/role checks. EventNow usa eventos de un solo día con `event_date`, `start_time` y `end_time`; las sesiones usan solo hora, sin fecha propia.

Verificación del 2026-05-06:

- `./venv/bin/python -B manage.py check` pasa sin errores.
- Migraciones aplicadas: `accounts`, `events`, `registrations`.
- `./venv/bin/python -B manage.py test` pasa con 27 tests reales de Event CRUD, Track/Session CRUD, Schedule View, public event pages, attendee registration, Registration Manager, model business rules, navbar auth states, capacity, duplicados, permisos y session color classes.
- Los formularios de Event y Session usan dropdowns de hora de 30 minutos desde `06:00` hasta `00:00`; no aceptan horas manuales como `07:29`.
- Rutas verificadas con Django Client usando host `127.0.0.1:8000` cuando aplica.
- Git está inicializado en rama `main`.
- Commits checkpoint:
  - `9c7ca84 Initial EventNow project version`
  - `da3bf28 Polish authenticated page layout`
  - `90ecbb4 Fix auth navbar spacing checkpoint`
  - `1c52ba6 Add demo data docs and landing events`
  - `a25105e Polish event manager and schedule views`

**Próximo paso inmediato:**

1. Terminar UI polish de páginas restantes y testing manual completo del flujo organizer y attendee.
2. Revisar `mejoras.md` y corregir solo problemas necesarios para cumplir spec y mejorar UX.
3. Luego iniciar Fase 9 — Advanced Feature con una opción simple y defendible: AI attendee assistant para recomendar sesiones según preferencias, ayudar a seleccionar/registrar sessions y mostrar recordatorios simples dentro de la app.

---

## Qué Exige El Spec Para EventNow

El spec define EventNow como una plataforma cloud-based de gestión de eventos para conferencias, meetups y reuniones profesionales.

Features principales del spec:

- **Event Creation:** organizadores se registran y crean websites/event pages para promocionar eventos.
- **Session Scheduling:** crear y programar múltiples tracks de sesiones.
- **Event Registration:** formulario de registro con selección de sesiones.
- **Registration Tracking:** seguimiento de registros y capacidad de sesiones.

Rubric final del Web Project:

| ID | Requisito | Puntos |
|---|---|---:|
| 1.1 | Deployment + cuentas de login | 10 |
| 2.1 | Landing page + login con password o social provider | 5 |
| 2.2 | Role-based authorization en páginas/features | 5 |
| 2.3 | Admin para suscripciones SaaS con create/list/edit/archive y paging | 5 |
| 2.4 | UI para create/list/edit/delete events | 10 |
| 2.5 | UI para create/list/edit/delete event sessions | 10 |
| 3.1 | Arrange and schedule event sessions | 10 |
| 3.2 | Public event website con sessions y registration form | 5 |
| 3.3 | Track registrations y show session capacity | 5 |
| 4.1 | UI profesional, responsive y accessible | 10 |
| 4.2 | Workflows claros, navegación y feedback | 10 |
| 5.1 | GenAI creativo o algoritmo de scheduling/recommendation | 15 |

Deployment existe en el spec, pero no se prioriza ahora. Se hará cuando el curso cubra deployment en nube.

---

## Tutoriales Relevantes

| Tutorial | Uso en EventNow |
|---|---|
| `applied_class_2_cleaned.md` | Setup Django, apps, project URLs, app URLs, views, templates y base templates. |
| `applied_class_3_cleaned.md` | El archivo parece contener Bootstrap/UI; usar como referencia visual si aplica. |
| `applied_class_4_cleaned.md` | Bootstrap 5, navbar, cards, forms, responsive grid, icons y mockups. |
| `applied_class_6_cleaned.md` | Tutorial clave para CRUD: forms, `ModelForm`, class/function-based views, CSRF, messages, list/create/edit/delete templates. |
| `applied_class_7_cleaned.md` | GenAI más adelante: API key server-side, prompt, partial templates/HTMX si se decide usarlo. No usar ahora. |
| `applied_class_8_cleaned.md` | Authorization concepts útiles. DRF, Fetch API y Google social login no son prioridad para EventNow. |

Patrón recomendado ahora: Django server-rendered CRUD con `ModelForm`, `get_object_or_404`, `login_required`, role decorators, `messages`, Bootstrap templates y POST para acciones destructivas.

---

## Decisiones de Diseño Confirmadas

| Decisión | Detalle |
|---|---|
| Framework backend | Django obligatorio/recomendado por el curso. |
| Frontend | Bootstrap 5 por CDN + CSS propio en `static/css/eventnow.css`. |
| Font | Inter desde Google Fonts. |
| Color primario | `#5625a8`. |
| Icons | Bootstrap Icons (`bi-*`). |
| Auth | Email + password. No Google OAuth. |
| Roles | Un solo `role`: `organizer` o `attendee`. Admin se identifica con `is_staff=True`. |
| Subscription | Sin pagos ni planes. Solo create/list/edit/archive desde Django Admin. |
| Archive | Soft archive con `status='archived'`. No hard delete para cumplir rubric. |
| Event hierarchy | `Event -> Track -> Session`. |
| Event schedule | Cada event dura un solo día: `event_date`, `start_time`, `end_time`. |
| Session schedule | Cada session guarda solo `start_time` y `end_time`; no guarda fecha propia. |
| Time slots | Dropdowns de 30 minutos desde `06:00` hasta `00:00`. |
| Session event | `Session` no guarda `event_id`; obtiene event via `session.track.event`. |
| Public event website | Página generada automáticamente en `/events/<slug>/`, no editor tipo Wix. |
| Scheduling UI | Click-to-assign / forms simples. No drag-and-drop. |
| Feedback | Django messages. No páginas separadas de confirmación. |
| Delete | POST + confirmación Bootstrap modal. |
| Profile | Sin página separada por ahora. La navbar autenticada muestra usuario y dropdown con logout. |
| File uploads | No. Cover image URL solo si sobra tiempo. |

---

## Estado Real Del Código

### Implementado

- Proyecto Django base en `config/`.
- Apps `accounts`, `events`, `registrations`.
- `AUTH_USER_MODEL = "accounts.User"`.
- SQLite local.
- Templates base: `base.html`, `base_public.html`, `base_auth.html`.
- CSS global y tokens en `static/css/eventnow.css`.
- Mockups Bootstrap en `mockups/bootstrap/`.
- `User(AbstractUser)` con `email` único y `role`.
- `Subscription` con `active/archived`.
- `Event`, `Track`, `Session`.
- `Event` usa `event_date`, `start_time`, `end_time`.
- `Session` usa `TimeField` para `start_time` y `end_time`, sin fecha propia.
- `Track.clean()` limita máximo 4 tracks por event.
- `Session.clean()` valida slots de 30 minutos, duración mínima, horario dentro del evento y overlap dentro del mismo track.
- `Registration`, `RegistrationSession`.
- Unique registration por `(event, attendee)`.
- Unique selected session por `(registration, session)`.
- Validación de attendee role para registrations.
- Validación de session perteneciente al mismo event.
- Validación de capacity en `RegistrationSession.clean()`.
- Django Admin para User, Subscription, Event, Track, Session, Registration y RegistrationSession.
- Landing real en `/`.
- Signup real en `/accounts/signup/`.
- Login real en `/accounts/login/`.
- Logout real en `/accounts/logout/`.
- Remember me con `request.session.set_expiry()`.
- Browse público con links a eventos publicados.
- Public event page en `/events/<slug:slug>/`.
- Attendee registration en `/events/<slug:slug>/register/`.
- `RegistrationForm` con selección de sessions.
- Validación de duplicados y capacity antes de guardar registration.
- Registration Manager en `/events/<int:pk>/registrations/`.
- Tracking de attendees, selected sessions y capacity por session para organizers.

### Faltante

- README final.
- Deployment.
- Advanced feature.

### Incompleto / Riesgos

- Las validaciones en `clean()` no corren automáticamente con `.save()` directo. En las vistas usar `ModelForm` o llamar `full_clean()` antes de guardar.
- Schedule View usa los `start_time`/`end_time` de `Session` para armar slots de 30 minutos. El rango permitido de la sesión se valida contra `Event.start_time` y `Event.end_time`.
- Hay tests reales de Event CRUD, Track/Session CRUD, Schedule View, public pages, attendee registration y Registration Manager.
- `README.md` ya no existe. Debe crearse al final con instrucciones reales.
- Los custom decorators de roles se mantienen intencionalmente simples, sin `functools.wraps`, para que Jose pueda explicarlos con facilidad en entrevista. Si más adelante se necesita metadata exacta de las views para debugging avanzado, se puede reintroducir `wraps`.

---

## Reglas de Negocio

### Roles

- Admin: `is_staff=True`; usa Django Admin.
- Organizer: `role='organizer'`; gestiona solo sus propios events.
- Attendee: `role='attendee'`; navega eventos publicados y se registra.

No hay multi-role. Un organizer no necesita registrarse como attendee para el assessment.

### Tracks

- Pertenecen a un Event.
- Mínimo recomendado: 1 track para publicar/gestionar schedule.
- Máximo: 4 tracks por event.
- Sirven como streams/salas paralelas.

### Sessions

- Siempre pertenecen a un Track.
- No existen sessions sin track.
- `start_time` y `end_time` pueden ser null en el modelo mientras se define la sesión, pero los formularios normales piden elegir horas mediante dropdown.
- Duración mínima recomendada: 1 hora.
- Incrementos obligatorios: 30 minutos.
- Las horas permitidas van desde `06:00` hasta `00:00`.
- La sesión debe quedar dentro del horario del evento.
- No puede haber overlap de sessions dentro del mismo track.

### Registrations

- Solo attendees pueden registrarse.
- Un attendee solo puede tener una registration por event.
- Una selected session debe pertenecer al mismo event de la registration.
- Capacity se calcula contando `RegistrationSession` confirmadas por session.

---

## URLs Objetivo

| URL | Purpose | Estado |
|---|---|---|
| `/` | Landing page | Hecho |
| `/accounts/login/` | Login | Hecho |
| `/accounts/signup/` | Signup | Hecho |
| `/accounts/logout/` | Logout | Hecho |
| `/accounts/profile/update/` | Profile modal POST | Hecho |
| `/events/` | Organizer dashboard | Hecho |
| `/events/create/` | Create event | Hecho |
| `/events/<int:pk>/edit/` | Edit event | Hecho |
| `/events/<int:pk>/delete/` | Delete event POST | Hecho |
| `/events/<int:pk>/publish/` | Toggle publish/unpublish POST | Hecho |
| `/events/<int:pk>/manage/` | Tracks + sessions manager | Hecho |
| `/events/<int:pk>/schedule/` | Schedule view | Hecho |
| `/events/<int:pk>/registrations/` | Registration manager | Hecho |
| `/browse/` | Public/attendee event browser | Hecho |
| `/events/<slug:slug>/` | Public event page | Hecho |
| `/events/<slug:slug>/register/` | Attendee registration | Hecho |
| `/admin/` | Django Admin | Hecho |

Importante: en `events/urls.py`, las rutas con `<int:pk>` deben ir antes de `/events/<slug:slug>/` para evitar conflictos.

---

## Pantallas y Templates

| Template real | Mockup ref | Rubric | Estado |
|---|---|---|---|
| `templates/landing.html` | landing | 2.1 | Hecho |
| `templates/accounts/login.html` | login | 2.1 | Hecho |
| `templates/accounts/signup.html` | signup | 2.1, 2.2 | Hecho |
| `templates/events/dashboard.html` | `mockups/bootstrap/dashboard.html` | 2.4 | Hecho |
| `templates/events/event_form.html` | `mockups/bootstrap/event_form.html` | 2.4 | Hecho |
| `templates/events/event_manager.html` | `mockups/bootstrap/event_manager.html` | 2.5, 3.1 | Hecho |
| `templates/events/track_form.html` | formulario Bootstrap simple | 2.5 | Hecho |
| `templates/events/session_form.html` | formulario Bootstrap simple | 2.5, 3.1 | Hecho |
| `templates/events/schedule_view.html` | `mockups/bootstrap/schedule_view.html` | 3.1 | Hecho |
| `templates/events/browse.html` | `mockups/bootstrap/browse.html` | 3.2 | Hecho |
| `templates/events/public_event.html` | `mockups/bootstrap/public_event_page.html` | 3.2 | Hecho |
| `templates/registrations/attendee_form.html` | `mockups/bootstrap/attendee_form.html` | 3.2, 3.3 | Hecho |
| `templates/registrations/registration_manager.html` | `mockups/bootstrap/registration_manager.html` | 3.3 | Hecho |

---

## Roadmap Actualizado

### Fase 0 — Setup base del proyecto ✅

- [x] `django-admin startproject config .`
- [x] Crear apps `accounts`, `events`, `registrations`.
- [x] Configurar `INSTALLED_APPS`.
- [x] Configurar `AUTH_USER_MODEL`.
- [x] Configurar templates root.
- [x] Configurar static root local con `STATICFILES_DIRS`.
- [x] Crear `base.html`, `base_public.html`, `base_auth.html`.
- [x] Crear CSS global `static/css/eventnow.css`.
- [x] Crear mockups Bootstrap para A1.

### Fase 1 — Modelos + Admin ✅

- [x] `User(AbstractUser)` con `role`.
- [x] `User.email` único.
- [x] `Subscription`.
- [x] `Event`, `Track`, `Session`.
- [x] `Registration`, `RegistrationSession`.
- [x] Migrations creadas y aplicadas.
- [x] Admin básico para todas las tablas.
- [x] Archive action para `Subscription`.
- [x] Ajustar `SubscriptionAdmin` para evitar hard delete y reforzar "archive instead of delete".

### Fase 2 — Auth y Autorización Básica ✅ / cookie pendiente no crítica

- [x] Landing page.
- [x] Signup con role selector.
- [x] Login con email/password.
- [x] Remember me.
- [x] Logout.
- [x] `LOGIN_URL = "/accounts/login/"`.
- [x] Manejar `next` en login.
- [x] Decorator `organizer_required`.
- [x] Decorator `attendee_required`.
- [x] Profile update POST para el modal existente.
- [ ] Cookie consent banner simple con localStorage.

Nota: cookie consent no es requisito explícito del spec. Se deja pendiente para UI polish si hay tiempo.

### Fase 2A — Routing Base y Seguridad Mínima ✅

Objetivo: dejar el proyecto listo para que las rutas principales no fallen y todas las fases posteriores tengan una base de autorización clara.

- [x] Crear `events/urls.py`.
- [x] Incluir `events.urls` en `config/urls.py`.
- [x] Crear decorators simples `organizer_required` y `attendee_required`.
- [x] Configurar `LOGIN_URL = "/accounts/login/"`.
- [x] Confirmar que `redirect_after_auth()` apunta a rutas existentes: `/events/` y `/browse/`.
- [x] Decidir que registration routes pueden vivir inicialmente en `events/urls.py` por simplicidad; crear `registrations/urls.py` solo si el archivo crece demasiado.
- [x] Revisar `SubscriptionAdmin` para evitar hard delete y cumplir "archive instead of delete".

### Fase 3 — Event CRUD (Rubric 2.4) ✅

Patrón tutorial: Django `ModelForm`, views simples, templates Bootstrap, CSRF, messages.

- [x] Crear `EventForm`.
- [x] `/events/`: dashboard organizer real, solo eventos propios.
- [x] Empty state cuando no hay eventos.
- [x] `/events/create/`: create event.
- [x] `/events/<int:pk>/edit/`: edit event.
- [x] `/events/<int:pk>/delete/`: delete via POST + modal confirm.
- [x] `/events/<int:pk>/publish/`: publish/unpublish via POST.
- [x] Convertir `dashboard.html` desde mockup/patrón Bootstrap.
- [x] Convertir `event_form.html` desde mockup/patrón Bootstrap.
- [x] Mensajes de éxito/error.
- [x] Tests mínimos de Event CRUD y ownership en `events/tests.py`.

Nota: `Event` usa una sola fecha (`event_date`) y dos horas (`start_time`, `end_time`). Esto mantiene la UI simple y evita mezclar fecha y hora en sesiones.

### Fase 4 — Event Manager: Track + Session CRUD (Rubric 2.5) ✅

Patrón tutorial: forms normales/ModelForms, POST, messages, no JS complejo.

- [x] `/events/<int:pk>/manage/`: mostrar Event -> Track -> Session.
- [x] `TrackForm`.
- [x] Add track inline.
- [x] Edit/delete track.
- [x] Bloquear más de 4 tracks.
- [x] `SessionForm`.
- [x] Add session dentro de track.
- [x] Validar start/end/duration.
- [x] Usar dropdowns de hora en slots de 30 minutos.
- [x] Validar que sessions estén dentro del horario del event.
- [x] Clash detection server-side.
- [x] Edit/delete session.
- [x] Convertir `event_manager.html` desde mockup/patrón Bootstrap.

Nota: los modals de confirmación usan Bootstrap. No hay JavaScript custom complejo.

### Fase 5 — Schedule View (Rubric 3.1) ✅

Mantener simple. No drag-and-drop.

- [x] `/events/<int:pk>/schedule/`.
- [x] Mostrar grilla tracks x time slots.
- [x] Time slots de 30 minutos.
- [x] Permitir crear session desde una celda vacía usando links a `SessionForm`.
- [x] Permitir reprogramar session editando start/end desde `SessionForm`.
- [x] Validar no overlap en servidor.
- [x] Convertir `schedule_view.html` desde mockup/patrón Bootstrap.
- [x] Mostrar panel de unscheduled sessions.
- [x] Tests mínimos de schedule view y ownership en `events/tests.py`.

### Fase 6 — Browse + Public Event + Registration (Rubric 3.2, 3.3) ✅

- [x] `/browse/`: lista eventos publicados.
- [x] `/events/<slug:slug>/`: public event page, accesible sin login.
- [x] Mostrar schedule y capacity visible.
- [x] `/events/<slug:slug>/register/`: requiere attendee login.
- [x] Registration form con selección de sessions.
- [x] Guardar `Registration` y `RegistrationSession`.
- [x] Validar capacidad antes de guardar.
- [x] Evitar registro duplicado por attendee/event.
- [x] Convertir `browse.html`, `public_event.html`, `attendee_form.html`.
- [x] Tests mínimos de public pages, registration, duplicados y capacity.

### Fase 7 — Registration Manager (Rubric 3.3) ✅

- [x] `/events/<int:pk>/registrations/`.
- [x] Solo organizer dueño del event.
- [x] Mostrar attendees registrados.
- [x] Mostrar sessions seleccionadas.
- [x] Mostrar capacity por session.
- [x] Convertir `registration_manager.html`.
- [x] Tests mínimos de permissions, attendees y capacity.

### Fase 8 — Tests + UI/UX Polish (Rubric 4.1, 4.2) ✅

- [x] Tests mínimos de models: track max 4, session overlap, registration unique, capacity.
- [x] Tests mínimos de permissions: organizer no ve eventos ajenos; attendee no entra a dashboard organizer.
- [x] Revisar todos los messages.
- [x] Revisar empty states.
- [x] Revisar mobile Bootstrap breakpoints.
- [x] Revisar ARIA labels en formularios e icon buttons.
- [x] Revisar navegación clara entre dashboard/manage/schedule/registrations/public page.
- [x] Simplificar eventos a un solo día con fecha separada y dropdowns de hora.
- [x] Simplificar sessions a hora de inicio y fin, sin fecha.
- [x] Validar que no se puedan usar horas fuera de slots como `07:29`.

### Fase 9 — Advanced Feature (Rubric 5.1) ⬜

Opción recomendada actual: AI attendee assistant simple y defendible.

- [ ] Attendee describe preferencias en texto natural.
- [ ] Server-side view llama al LLM usando API key del curso.
- [ ] El asistente recomienda sessions existentes que matchean preferencias.
- [ ] El asistente puede preseleccionar sessions en el registration flow o guiar al attendee hacia el registro.
- [ ] Mostrar recordatorios simples dentro de la app para sessions seleccionadas, sin integración externa de calendario.

Evitar sobrecomplicar: no calendar API externa, no booking engine separado, no arquitectura de chat persistente pesada. Mantenerlo alineado con Applied Class 7: server-side Django, prompt claro, respuesta simple y UI entendible.

### Fase 10 — Deployment (Rubric 1.1) ⬜

Hacer después de que la app funcione localmente.

- [ ] Crear README final.
- [ ] Feature declaration form.
- [ ] Cuentas de prueba admin/organizer/attendee.
- [ ] Configurar `DEBUG=False`, `SECRET_KEY`, `ALLOWED_HOSTS`.
- [ ] Static files para deploy.
- [ ] Deploy UQCloud Zone o free-tier simple.
- [ ] Probar URL pública completa.

---

## Riesgos Para Entrevista / Code Review

- No declarar features que no estén realmente implementadas.
- Poder explicar por qué se eligió Django templates + Bootstrap: alineado con tutoriales y suficiente para rubric.
- Poder explicar `AUTH_USER_MODEL` y por qué se definió temprano.
- Poder explicar roles: admin con `is_staff`, organizer/attendee con `role`.
- Poder explicar ownership: organizer solo ve/modifica sus eventos.
- Poder explicar archive vs delete para subscriptions.
- Poder explicar que validations en `clean()` deben ejecutarse mediante forms/full_clean.
- Poder explicar Event -> Track -> Session y por qué `Session` no duplica `event_id`.
- Evitar features complejas que no puedas defender: DRF, allauth, React, drag-and-drop, payment, uploads.

---

## Notas Técnicas Importantes

- `AbstractUser` se extendió antes de usar el User default: correcto.
- `AUTH_USER_MODEL = "accounts.User"` está configurado: correcto.
- `Event.slug` se autogenera con `slugify()`: correcto.
- Usar `get_object_or_404()` para recursos por URL.
- En views de organizer, siempre filtrar por `organizer=request.user`.
- En views públicas, usar `is_published=True`.
- En actions destructivas, usar POST y CSRF.
- En templates, preferir `{% url %}` cuando exista route name; reemplazar hardcoded links a medida que se creen URLs.
- Mantener código en inglés.

---

## Memoria De Sesión

2026-05-01:

- Diagnóstico completo realizado.
- `README.md` eliminado por estar desactualizado.
- `memory.md` actualizado para reflejar estado real, spec como source of truth y roadmap nuevo.
- Fase 2 completada en modo mínimo: `LOGIN_URL`, safe `next` en login, `organizer_required`, `attendee_required`, profile update POST.
- Fase 2A completada: `events/urls.py`, include en `config/urls.py`, `/events/` protegido, `/browse/` público, hard delete bloqueado en `SubscriptionAdmin`.
- Se removió `functools.wraps` de los custom role decorators para reducir abstracción y facilitar la explicación en code review.
- Validación: `manage.py check` OK; `manage.py test` OK sin tests reales; rutas base verificadas con Django Client.
- Siguiente paso en ese momento era Fase 3; ya fue completada el 2026-05-03.

2026-05-03:

- Fase 3 completada siguiendo el patrón CRUD de AC 6.
- Se creó `events/forms.py` con `EventForm`.
- Se implementó create/edit/delete/publish/unpublish para Event.
- `/events/` ahora lista eventos propios del organizer, con empty state y acciones reales.
- Delete y publish/unpublish son POST-only con CSRF y ownership check.
- Se agregaron 4 tests reales en `events/tests.py` para create/list ownership, attendee blocking, edit ownership, publish y delete.
- Validación final: `manage.py check` OK; `manage.py test` OK, 4 tests passing.
- Fase 4 completada siguiendo el patrón CRUD de AC 6 y autorización de AC 8.
- Se agregaron `TrackForm` y `SessionForm` en `events/forms.py`.
- Se implementó `/events/<int:pk>/manage/` para administrar tracks y sessions del evento.
- Se implementó create/edit/delete para tracks y sessions, con POST para deletes, CSRF, messages y ownership checks.
- Se validó máximo de 4 tracks, start/end de sessions, capacity mínima y overlap dentro del mismo track.
- Se agregaron 4 tests reales adicionales para Track/Session CRUD, ownership, límite de tracks y clash detection.
- Validación final: `manage.py check` OK; `manage.py test` OK, 8 tests passing.
- Fase 5 completada siguiendo el patrón server-side simple de AC 6.
- Se implementó `/events/<int:pk>/schedule/` como vista protegida para el organizer dueño del evento.
- La agenda se arma en Python usando slots de 30 minutos y se muestra como grilla de tracks x horarios.
- Las sessions con horario aparecen en la grilla; las sessions sin horario aparecen en un panel "Unscheduled".
- La reprogramación se mantiene simple: editar la session existente y usar las validaciones server-side de `SessionForm`.
- Se agregaron 2 tests reales adicionales para Schedule View, ownership y contenido de la grilla.
- Validación final: `manage.py check` OK; `manage.py test` OK, 10 tests passing.
- Fase 6 completada siguiendo el patrón server-side simple de AC 6 y autorización de AC 8.
- `/browse/` ahora lista eventos publicados con links reales a la página pública.
- Se implementó `/events/<slug:slug>/` como public event website con sessions y capacity visible.
- Se implementó `/events/<slug:slug>/register/` para attendees, con selección de sessions.
- Se agregó `RegistrationForm` en `registrations/forms.py`.
- El flujo guarda `Registration` y `RegistrationSession`, bloquea duplicados y valida capacity antes de guardar.
- Se agregaron 3 tests reales adicionales para public pages, registration, duplicados, capacity y permisos.
- Validación final: `manage.py check` OK; `manage.py test` OK, 13 tests passing.
- Fase 7 completada siguiendo el patrón server-side simple de AC 6 y autorización de AC 8.
- Se implementó `/events/<int:pk>/registrations/` como vista protegida para el organizer dueño del evento.
- El manager muestra attendees registrados, estado de registration y sessions seleccionadas.
- El manager muestra summary de capacity por session, contando solo registrations confirmed.
- Se agregaron links a Registrations desde dashboard, event manager y schedule.
- Se agregaron 2 tests reales adicionales para permissions, attendees, selected sessions y capacity.
- Validación final: `manage.py check` OK; `manage.py test` OK, 15 tests passing.
- Fase 8 completada como estabilización antes de testing manual completo.
- Se agregaron 4 tests reales adicionales de reglas de negocio de modelos: máximo 4 tracks, overlap de sessions, registration única, attendee-only registration, event mismatch y capacity.
- Se revisó navegación entre dashboard, manager, schedule, registrations y public page.
- Se agregó link directo "Public Page" para eventos publicados desde el dashboard.
- Se ajustó la página pública para mostrar solo sessions programadas y empty states claros por track.
- Se ajustó el cálculo visual de capacity para no exceder 100%.
- Se ajustó la navbar pública/landing: sin "Browse Events", con usuario visible, dropdown de account y logout cuando hay sesión activa.
- `Create Event` ahora respeta el estado del usuario: organizer va a create event; anonymous va a login con `next=/events/create/`; attendee ve Find Events.
- Se agregaron 3 tests reales para estados de navbar en landing.
- Se removió la sidebar del layout autenticado; las páginas internas ahora usan navbar superior consistente con usuario/dropdown/logout.
- Se removió el profile modal del layout autenticado porque no era requerido por el spec y podía dejar un backdrop bloqueante de Bootstrap.
- Se simplificó `My Events`: cards más limpias, conteo de tracks/sessions y solo acciones principales `Manage` y `Delete`.
- Se rediseñó `Event Manager` para concentrar las acciones del evento: Edit, Publish/Unpublish, Public Page, Schedule, Registrations y Add Track.
- `Event Manager` ahora muestra tracks como cards expandibles con sessions internas, capacidad y acciones pequeñas de edit/delete.
- Se removió la columna fija de `Add Track`; ahora Add Track es una acción superior con modal puntual.
- Se ajustó el modelo de Event a eventos de un solo día: `event_date`, `start_time`, `end_time`.
- Se ajustó el modelo de Session a horas puras con `TimeField`; las sesiones ya no mezclan fecha y hora.
- Se agregó migración `events.0002_single_day_events_time_slots` para convertir datos existentes.
- EventForm y SessionForm ahora usan dropdowns de hora en slots de 30 minutos desde `06:00` hasta `00:00`.
- Las sessions deben durar al menos 1 hora, estar dentro del horario del event y no usar horas inválidas como `07:29`.
- Se actualizaron templates de dashboard, browse, public event, attendee registration, event manager y schedule view para mostrar fecha y hora separadas.
- Se agregaron 2 tests reales adicionales para slots de 30 minutos, duración mínima y límites del horario del event.
- Validación final: `manage.py check` OK; migración aplicada OK; `manage.py test` OK, 24 tests passing.
- Próxima sesión/trabajo: testing manual completo, datos dummy y revisión de `mejoras.md`; luego Fase 9 — Advanced Feature.

2026-05-04:

- Se inició una ronda de mejoras UX desde `mejoras.md`.
- Prioridad 1 completada: `base_auth.html` ahora centra las páginas internas con `auth-page-container` y agrega más espacio bajo la fixed navbar para evitar solapamiento.
- Prioridad 2 completada: `Create Event` en la navbar autenticada dejó de ser botón primario y ahora es un link normal de navegación.
- Prioridad 3 completada parcialmente: `My Events` reorganizó el CTA principal y equilibró los botones `Manage` y `Delete` en las cards.
- Validación: `manage.py check` OK; `manage.py test` OK, 24 tests passing.
- Próximo trabajo UX: Event Manager toolbar debajo del título, Schedule View sin panel lateral de unscheduled vacío, y verificación visual de Create Session.
- Se revirtieron los intentos posteriores de rediseñar el layout auth (`auth-shell`, `auth-main`, `auth-container`, `auth-nav-container`) porque no resolvieron el problema visual.
- Estado restaurado: `base_auth.html` usa nuevamente `main-content` + `auth-page-container`; las páginas auth vuelven a declarar su propio `<main class="p-4">`.
- Checkpoint Git creado: `da3bf28 Polish authenticated page layout`.
- Se ajustaron las páginas autenticadas para seguir el patrón visual del landing: `<main>` simple, secciones `.container` centradas y `max-width` explícito por pantalla.
- Páginas auth actualizadas con secciones centradas: `dashboard.html`, `event_manager.html`, `event_form.html`, `track_form.html`, `session_form.html`, `schedule_view.html` y `registration_manager.html`.
- Se removió CSS muerto de sidebar (`--sidebar-width`, `.sidebar`, `.sidebar-link`, etc.) porque ya no existe sidebar en el layout autenticado.
- Se detectó caché agresiva del navegador al servir `static/css/eventnow.css`; si aparecen reglas viejas como `margin-left: var(--sidebar-width)`, abrir `/static/css/eventnow.css?v=2` y usar DevTools → Network → Disable cache → Empty Cache and Hard Reload.
- Se corrigió el solapamiento real de `My Events`: `base_auth.html` ya no usa `fixed-top` en la navbar autenticada. La solución final es navbar autenticada en flujo normal + `.main-content` con padding normal.
- `static/css/eventnow.css` ahora usa `.main-content { min-height: calc(100vh - var(--navbar-height)); padding: 1.5rem 1rem 3rem; }`.
- En `My Events`, el botón `Create New Event` queda alineado a la izquierda junto con el título y la descripción.
- Validación final de la ronda: `manage.py check` OK; `manage.py test` OK, 24 tests passing.
- Pendiente antes de avanzar fuerte: crear dummy data, revisar visualmente todas las páginas con datos reales y resolver pendientes de `mejoras.md`.
- Pendientes actuales de `mejoras.md`: mover toolbar de `Event Manager` debajo del título/descripción; decidir si `Unscheduled` en Schedule View se elimina o se mueve arriba; revisar cards de eventos con datos dummy; revisar Create Session visualmente.

2026-05-06:

- Se consolidó `Event Manager` con diseño final dinámico: tracks expandibles, sessions internas, edit/delete por track/session y botón inferior dashed `Add session`.
- Se eliminó `Order` de los formularios visibles de Track; el modelo mantiene `order` internamente y `track_create_view` lo asigna automáticamente como último order + 1.
- `Publish` ahora valida contenido mínimo antes de publicar: al menos 1 track, al menos 1 session y sessions válidas según `full_clean()`. No se bloquean gaps horarios porque no se modelan breaks.
- `Schedule View` quedó como página especializada de visualización/edición puntual de horario: sin panel lateral `Unscheduled` y sin botones superiores de `Manage Sessions`/`Registrations`.
- En Schedule, las sesiones largas se repiten en cada bloque de 30 minutos que ocupan; ya no aparece el texto `Continues`.
- Se agregó color coding simple para sessions: `Session.color_class` calcula una clase `light-*` usando `session.pk` sobre 20 variantes pastel. No hay migración ni campo nuevo.
- Los colores de sessions se aplican de forma consistente en `Event Manager` y `Schedule View`.
- Validación final de la ronda: `manage.py check` OK; `manage.py test` OK, 27 tests passing.
- Próximo trabajo al volver: terminar UI design restante, probar funcionalidad completa con datos dummy y luego avanzar a Fase 9 con AI attendee assistant simple.
