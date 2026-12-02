## Where an efficient start looks

Two tests fail and both are about seating the waitlist: `assert 1 == 2` and
`assert 2 == 3` on `goingCount`. No exception. Promotion happens in
`services.fill_seats`, so read it. The loop is correct. The function leaves
early when `event.seats_left` is 0, which is also correct.

That is the moment to stop reading and measure. Put one `print(event.seats_left)`
at the top of `fill_seats` and run the failing test: it prints `0`, with a
capacity of 2 and one person going. The function is right; the number it is
given is wrong.

## The trail

- `test_cancel_gives_the_seat_to_whoever_waited_longest`: nobody is promoted
- `events/views.py`: `event_rsvp` (DELETE) calls `services.cancel_rsvp`
- `events/services.py`: `cancel_rsvp` calls `fill_seats`, which trusts `event.seats_left`
- `events/models.py`: `Event.seats_left`

## The cause

`seats_left` subtracts `self.rsvps.count()`, which is every RSVP including
the waitlist, instead of `going_count`.

It hides well. With no waitlist the two counts are equal. With a full event
and a waitlist the result is clamped to 0 by `max(..., 0)`, which happens to
be the right answer. It is only wrong at the moment a seat frees up while
people are waiting, and that is exactly when `fill_seats` asks.

## The fix

`return max(self.capacity - self.going_count, 0)`, which is the contract's
definition: `capacity` minus `goingCount`.

## What to take away

When the function the test points at reads correctly, do not read it a third
time. Check the values going into it. One print moved this from "the waitlist
logic is broken" to "a count is wrong" in a minute. Then compare that count
with the contract's definition word for word.
