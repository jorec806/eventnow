# EventNow Demo Accounts

Use these local accounts for manual testing and visual review.

## Admin

Use this account for Django Admin.

| Field | Value |
|---|---|
| Admin URL | `http://127.0.0.1:8000/admin/` |
| Username | `admin` |
| Email | `admin@test.com` |
| Password | `password123` |
| Role | Superuser / staff |

## Organizer

Use this account to create, manage, publish and review events.

| Field | Value |
|---|---|
| Login URL | `http://127.0.0.1:8000/accounts/login/` |
| Username | `demo.organizer@eventnow.test` |
| Email | `demo.organizer@eventnow.test` |
| Password | `password123` |
| Role | Organizer |

## Attendees

Use these accounts to browse public events and test registrations.

| Username / Email | Password | Role |
|---|---|---|
| `demo.attendee1@eventnow.test` | `password123` | Attendee |
| `demo.attendee2@eventnow.test` | `password123` | Attendee |
| `demo.attendee3@eventnow.test` | `password123` | Attendee |
| `demo.attendee4@eventnow.test` | `password123` | Attendee |
| `demo.attendee5@eventnow.test` | `password123` | Attendee |

## Demo Data Summary

- 10 published demo events.
- 3 tracks per event.
- 4 sessions per track.
- 9 existing demo registrations across the first 3 demo events.

All demo event titles start with `Demo:` so they are easy to identify in the database and UI.
