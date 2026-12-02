## Where an efficient start looks

Run the tests, pick one failure and go straight to the bottom of its
traceback. Most of the traceback is Django and REST framework calling each
other. The last frame that is inside this project is the one that matters:

```
events/views.py, in event_attendees
    rsvps = event.rsvp_set.select_related("user")
AttributeError: 'Event' object has no attribute 'rsvp_set'
```

## The trail

- any failing test: the request to `/attendees/` raises instead of answering
- bottom of the traceback: `events/views.py`, `event_attendees`
- `events/models.py`: `Rsvp.event` is declared with `related_name="rsvps"`

## The cause

`rsvp_set` is the name Django gives a reverse relation by default. This
project names the relation itself with `related_name="rsvps"`, and once a
related name is set the default one does not exist.

## The fix

Use `event.rsvps` in `event_attendees`.

## What to take away

In a long traceback, skip every frame under `site-packages` and read the last
frame under `events/`. When the error is an `AttributeError` on a model, open
the model and check how the relation is named before guessing.
