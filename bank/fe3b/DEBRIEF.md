This drill has three bugs. The first one hides the other two.

## Where an efficient start looks

Eleven failures, all in `test_rsvp.py`, all `405`. A 405 means the URL was
found and the view refused the method. Open the view you expect,
`views.event_rsvp`: its decorator allows POST and DELETE. It looks right.

When the view that should be running looks right, question whether it is the
view that is running. That is a routing question, so open `events/urls.py`.

## The trail

**1. The route.** In `events/urls.py` the path `events/<int:pk>/rsvp/` is
wired to `views.event_attendees`, a GET-only view. Fix: `views.event_rsvp`.

**2. Run again: two failures.** `test_rsvp_twice_is_409` gets `400`. In
`event_rsvp`, the handler for `AlreadyResponded` returns
`status.HTTP_400_BAD_REQUEST`. The contract says 409. Fix:
`status.HTTP_409_CONFLICT`.

**3. The last one.** `test_cancel_gives_the_seat_to_whoever_waited_longest`
shows Ben seated instead of Dev: the seat went to the person who joined the
waitlist last. `services.fill_seats` orders the waitlist by
`"-created_at", "-id"`. Fix: `"created_at", "id"`, longest wait first.

## The cause

Three separate edits: a route pointing at the wrong view, a wrong status code
for a duplicate RSVP, and a waitlist read newest-first.

## What to take away

A 405 from a view that allows the method means you are not in that view.
Check the route before doubting the decorator. Until the route was fixed the
other two bugs could not show, because no RSVP request reached that code. So
rerun after every fix and treat what remains as a new, smaller problem.
