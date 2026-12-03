## Where an efficient start looks

Five tests fail with `403` where the organiser should have been let through.
The 403 message is specific, so search for it and you land on the check that
produces it:

```
grep -n "Only the organiser" events/views.py
```

The line above it is the whole bug. If it does not jump out, print both sides
of the comparison and their types.

## The trail

- failing tests: the organiser gets 403 on PUT and DELETE
- `events/views.py`, `event_item`: `if event.organiser_id != request.actor:`

## The cause

`event.organiser_id` is a number. `request.actor` is a `User` object. A number
never equals a user, so the check fails for everybody, the organiser included.

## The fix

Compare like with like: `if event.organiser != request.actor:`.
`event.organiser_id != request.actor.id` also works.

## What to take away

When a permission check turns away the one person it should let in, the
comparison itself is suspect before any of the data is. Look at what type
each side is. Python will compare an `int` with an object without complaint
and simply answer "not equal" every time.
