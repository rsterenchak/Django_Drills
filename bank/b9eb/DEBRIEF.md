This drill has three bugs. The first hides the second.

## Where an efficient start looks

Four failures, all 404s, but look at how they fail. Three are requests to
`/api/events/mine/`, and two of those die with
`'HttpResponseNotFound' object has no attribute 'data'`. The API's own 404s
are JSON and do have `.data`. A 404 without it came from Django itself, which
means no URL pattern matched and no view ran. That is a routing problem, and
it is a different problem from the fourth failure.

## The trail

**1. The route.** `events/urls.py`: the pattern is `"events/mine"`, with no
trailing slash, so `/api/events/mine/` matches nothing. Fix: `"events/mine/"`.

**2. Run again.** The page loads, and the unpublished event is missing from
it. `my_events` in `events/views.py` filters `published=True`. The contract
says this list is the caller's events, published or not. Fix: remove the
filter.

**3. The saved link.** `test_unpublished_event_is_visible_to_its_organiser`
still gets a 404, this time a JSON one from a view. `visible_event` returns
`None` for every unpublished event: `if not event.published:`. The contract
makes one exception, the organiser. Fix:
`if not event.published and event.organiser != actor:`.

## The cause

Three separate edits: a route without its trailing slash, a filter that
should not be on the organiser's own list, and a visibility rule that lost
its exception for the organiser.

## What to take away

Not all 404s are the same. One with no JSON body never reached your code, so
look in `urls.py`. One with the API's error body was a decision made by a
view, so look at the rule that made it. Telling the two apart from the test
output split four failures into two problems before any file was open.
