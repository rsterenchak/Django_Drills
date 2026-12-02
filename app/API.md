# Gather API contract

Gather is a small events platform. People publish events, others take a seat or
join the waitlist, and anyone can read the comments.

This file is the contract. When the code and this file disagree, the code is
wrong.

## Conventions

- Every path starts with `/api/`. Bodies are JSON in both directions.
- JSON keys are camelCase (`startsAt`, `seatsLeft`), whatever the code calls them.
- The caller is named by the `X-User-Id` request header, which holds a user id.
  A missing header, an id that is not a number, and an id that matches no user
  are all treated the same way: there is no caller.
- Errors with one cause are `{"error": "<message>"}`. Validation errors are
  `{"errors": {"<field>": ["<message>", ...]}}`.

| Status | Meaning |
|---|---|
| 400 | The body failed validation |
| 401 | The endpoint needs a caller and there is none |
| 403 | The caller is not the event's organiser |
| 404 | No such event, or the caller may not see it |
| 409 | The caller already has an RSVP for the event |

## Objects

### User

```json
{ "id": 1, "name": "Ava Lin", "email": "ava@example.com", "bio": "Runs a weekend coding club." }
```

`bio` is always present and may be an empty string.

### Event

```json
{
  "id": 4,
  "title": "Dumpling Workshop",
  "description": "Fold, pleat and steam. The kitchen is small, so places are limited.",
  "summary": "Fold, pleat and steam. The kitchen is small, so places are limited.",
  "category": "Food",
  "tags": ["cooking", "beginners"],
  "startsAt": "2031-03-21T17:00:00Z",
  "durationMinutes": 150,
  "capacity": 2,
  "goingCount": 2,
  "seatsLeft": 0,
  "published": true,
  "organiser": { "id": 2, "name": "Ben Okafor", "email": "ben@example.com", "bio": "..." },
  "createdAt": "2031-01-05T09:12:44.103Z",
  "updatedAt": "2031-01-05T09:12:44.103Z"
}
```

| Field | Rule |
|---|---|
| `title` | Required. Not blank. |
| `description` | Required. |
| `summary` | Optional. When left out or empty it is generated from the description: a description of 120 characters or fewer is used whole; a longer one is cut at the last whole word inside 120 characters and ends with `...`. A summary the organiser wrote is never replaced. |
| `category` | Required. One of `Tech`, `Music`, `Sports`, `Food`, `Art`. |
| `tags` | Optional list of strings. Defaults to `[]`. |
| `startsAt` | Required. ISO 8601 date and time. |
| `durationMinutes` | Optional whole number, at least 1. Defaults to `60`. |
| `capacity` | Required whole number, at least 1. |
| `goingCount` | Read only. People with a seat. People on the waitlist are not counted. |
| `seatsLeft` | Read only. `capacity` minus `goingCount`, never below 0. |
| `published` | Optional. Defaults to `true`. |
| `organiser` | Read only. The user who created the event. |

An unpublished event is visible only to its organiser. To everyone else it
behaves like an event that does not exist: 404 on every endpoint, and absent
from the public list and the category counts.

## Endpoints

### POST /api/auth/login/

Body `{"email", "password"}`. The email is matched without regard to case.

- 200 `{"message": "Login successful", "user": User}`
- 400 `{"error": "Email and password are required"}` when either is missing
- 401 `{"error": "Invalid email or password"}`

### GET /api/events/

The public list: published events only, soonest `startsAt` first.

Query parameters, all optional and combinable:

| Parameter | Keeps events where |
|---|---|
| `category` | the category matches, ignoring case |
| `search` | the title or the description contains the text, ignoring case |
| `tag` | one of the tags equals the text, ignoring case |

- 200 `{"events": [Event, ...], "count": <number of events returned>}`

### POST /api/events/

Creates an event organised by the caller. Needs a caller.

- 201 `{"message": "Event created successfully", "event": Event}`
- 400 validation errors
- 401 `{"error": "Authentication required"}`

### GET /api/events/mine/

The caller's own events, published or not, most recently created first. Needs a
caller.

- 200 `{"events": [Event, ...], "count": n}`
- 401

### GET /api/events/{id}/

- 200 `{"event": Event}`
- 404 `{"error": "Event not found"}`

### PUT /api/events/{id}/

Updates the fields that are sent and leaves the rest alone. Organiser only.
When the new capacity opens seats, people are moved off the waitlist to fill
them, longest wait first.

- 200 `{"message": "Event updated successfully", "event": Event}`
- 400 validation errors
- 401 no caller
- 403 `{"error": "Only the organiser can change this event"}`
- 404

### DELETE /api/events/{id}/

Organiser only.

- 204 with no body
- 401, 403, 404 as for PUT

### POST /api/events/{id}/rsvp/

Responds to an event as the caller. Needs a caller. The caller gets a seat
while `seatsLeft` is above 0, and a waitlist place otherwise.

- 201 `{"message": "You're going", "rsvp": {"status": "going", "createdAt": "..."}, "event": Event}`
- 201 `{"message": "You're on the waitlist", "rsvp": {"status": "waitlist", ...}, "event": Event}`
- 401, 404
- 409 `{"error": "You have already responded to this event"}`

The returned event already counts the new RSVP.

### DELETE /api/events/{id}/rsvp/

Cancels the caller's RSVP. If that frees a seat, it goes to the person who has
been on the waitlist longest. Cancelling a waitlist place moves nobody.

- 200 `{"message": "RSVP cancelled", "event": Event}`
- 401
- 404 `{"error": "Event not found"}` or `{"error": "You have no RSVP for this event"}`

### GET /api/events/{id}/attendees/

- 200 `{"going": [User, ...], "waitlist": [User, ...]}`, each in the order people responded
- 404

### GET /api/events/{id}/comments/

- 200 `{"comments": [Comment, ...], "count": n}`, oldest first
- 404

A comment is `{"id", "body", "author": User, "createdAt"}`.

### POST /api/events/{id}/comments/

Body `{"body"}`, not blank. Needs a caller.

- 201 `{"message": "Comment added", "comment": Comment}`
- 400, 401, 404

### GET /api/categories/

Every category in the fixed order `Tech`, `Music`, `Sports`, `Food`, `Art`,
with the number of published events in it. A category with none is listed with
`0`.

- 200 `{"categories": [{"name": "Tech", "count": 2}, ...]}`

## Seed data

`python manage.py seed_data` resets the database to four users and seven
events. Ids start again from 1 every time, so the ids below can be relied on.
Every password is `password123`.

| Id | User | Email |
|---|---|---|
| 1 | Ava Lin | ava@example.com |
| 2 | Ben Okafor | ben@example.com |
| 3 | Cara Novak | cara@example.com |
| 4 | Dev Patel | dev@example.com |

| Id | Event | Category | Organiser | Seats | Notes |
|---|---|---|---|---|---|
| 1 | Intro to Python Night | Tech | Ava | 30 | Ben is going |
| 2 | Open Mic at the Mill | Music | Ben | 40 | |
| 3 | Riverside 5K | Sports | Cara | 100 | Ava is going; two comments |
| 4 | Dumpling Workshop | Food | Ben | 2 | Full, with a waitlist |
| 5 | Debugging Clinic | Tech | Ava | 12 | |
| 6 | Sketching in the Park | Art | Cara | 15 | |
| 7 | Members-only Planning Session | Tech | Ava | 8 | Unpublished |

For the Dumpling Workshop, Ava responded first, then Cara, then Dev. So Ava
and Cara have the two seats and Dev is on the waitlist.
