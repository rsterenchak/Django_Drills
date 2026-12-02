This drill has three bugs. The first one hides the second.

## Where an efficient start looks

Twenty-six failures is too many to read. Sort them by error first:

```
./drill test --tb=line
```

Two groups appear: `405` on every `POST /api/events/`, and user objects with
no `bio`. Take the larger group, fix it, and run the tests again before
looking at anything else.

## The trail

**1. The 405.** A 405 means the URL was found and the view refused the
method. `events/urls.py` sends `events/` to `views.event_collection`, and its
decorator reads `@api_view(["GET"])`. Fix: `@api_view(["GET", "POST"])`.

**2. What the 405 was hiding.** Run again. Creating now crashes with
`IntegrityError: NOT NULL constraint failed: events_event.organiser_id`. The
last project frame in the traceback is `create_event`, at `serializer.save()`.
`organiser` is read-only in `EventSerializer`, so it never comes from the
request body; the view has to supply it. Fix:
`serializer.save(organiser=request.actor)`.

**3. The bios.** Four failures remain, each a user object without `bio`:
login, the event organiser, a comment author. One thing draws all three:
`UserSerializer`. Its `Meta.fields` is `["id", "name", "email"]`. Fix: add
`"bio"`.

## The cause

Three separate edits: the collection view stopped accepting POST, the create
view stopped passing the organiser, and the user serializer lost a field.

## What to take away

Group failures by error message before fixing anything, fix the largest
group, and rerun. Do not read ahead: the second bug could not be seen until
the first was fixed, because no request reached that line. The bio group was
visible from the start and unrelated to the other two; noting it early means
the last four failures are not a surprise when the clock is short.
