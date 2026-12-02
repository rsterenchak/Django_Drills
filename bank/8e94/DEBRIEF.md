## Where an efficient start looks

Run the tests and read one failure, not all nine. Every one is
`assert 200 == 201` on a line that posts to `/api/events/`. The body is fine;
only the status is wrong. That is a one-value bug in whichever view answers
that request.

## The trail

- `events/tests/test_event_create.py`: `POST /api/events/` returns 200, wanted 201
- `events/urls.py`: `events/` goes to `views.event_collection`
- `events/views.py`: `event_collection` hands a POST to `create_event`
- `create_event`: the last `Response(...)` sets the status

## The cause

`create_event` returns `status.HTTP_200_OK`.

## The fix

Return `status.HTTP_201_CREATED`, as the contract says for a created event.

## What to take away

Nine failures with the same assertion are one bug, not nine. Read the first,
name what is wrong in a few words ("status, not body"), then follow the URL to
the view. This one should take under five minutes; if it took longer, the time
went into reading failures you did not need.
