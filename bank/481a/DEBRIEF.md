## Where an efficient start looks

Pick one failing test and read the last lines of its traceback. Skip the
frames under `site-packages`. The last frame inside the project and the error
under it say everything:

```
events/views.py, in list_events
    events = Event.objects.filter(publish=True).select_related("organiser")
FieldError: Cannot resolve keyword 'publish' into field. Choices are: ...
```

Django lists the real field names after "Choices are". `published` is in
that list; `publish` is not.

## The trail

- any failing test: `GET /api/events/` raises instead of answering
- bottom of the traceback: `events/views.py`, `list_events`
- the error message itself names the bad keyword and the valid ones

## The cause

The filter uses `publish=True`. The model's field is `published`.

## The fix

`Event.objects.filter(published=True)`.

## What to take away

A `FieldError` is one of the most helpful errors Django raises: it quotes the
wrong name and prints every right one. Read the message to the end before
opening any file. Eleven tests failed here, and one traceback was enough.
