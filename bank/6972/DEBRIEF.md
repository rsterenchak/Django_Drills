## Where an efficient start looks

Four tests fail and each shows the right people in reverse order. Open the
view that builds the list, `event_attendees`: it reads `event.rsvps` and
splits them into two lists. It never sorts. So the view is not putting them
in the wrong order; it is not putting them in any order.

When code does not sort and the result is still ordered, the order comes from
the model's `Meta.ordering`.

## The trail

- failing tests: `going` is newest first
- `events/views.py`, `event_attendees`: no `order_by` anywhere
- `events/models.py`: `Rsvp.Meta.ordering`

## The cause

`Rsvp.Meta.ordering` is `["-created_at", "-id"]`: newest first. Every query
for RSVPs that does not ask for its own order gets that one.

Seats and the waitlist stayed correct because `services.fill_seats` sorts
explicitly with `order_by("created_at", "id")` and ignores the default.

## The fix

`ordering = ["created_at", "id"]`.

## What to take away

If results come back in the wrong order and the code on the path never
sorts, do not look for a wrong sort. Look for the default one, in the model's
`Meta`. It is easy to miss because it acts on queries far away from where it
is written.
