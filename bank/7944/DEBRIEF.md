## Where an efficient start looks

Nine tests fail, and the wrong value is the same in most of them: `4`. A new
event has 4 going. An event with one person going has 4. When every event
reports the same number, that number is not about the event. Something is
counting across all of them.

The seed data confirms it: add up everyone with a seat across every seeded
event and you get 4.

## The trail

- failing tests: `goingCount` is 4 whatever the event
- `events/serializers.py`: `goingCount` reads `going_count` from the model
- `events/models.py`: `Event.going_count`

## The cause

`going_count` returns `Rsvp.objects.filter(status=Rsvp.GOING).count()`. That
counts every "going" RSVP in the database. Nothing ties it to this event.

## The fix

Count through the relation, which is limited to this event:
`self.rsvps.filter(status=Rsvp.GOING).count()`.

## What to take away

Look at the wrong values as a set before looking at any one of them. The same
wrong number everywhere means a query that lost its filter. A number that is
wrong differently each time means arithmetic. Here the pattern pointed at the
missing `event` filter before a single line of code was open.
