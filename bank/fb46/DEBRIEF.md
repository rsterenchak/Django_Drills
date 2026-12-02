## Where an efficient start looks

About forty tests fail, and almost all of them say `assert 401 == ...`. Forty
views did not break at once. Something they all depend on did, so do not open
the views one by one. Ask what a view needs in order to not return 401: a
`request.actor`. Then ask who sets it.

```
grep -rn "actor" events/
```

## The trail

- failing tests: 401 from every endpoint that needs a caller
- `events/views.py`: each returns `auth_required()` when `request.actor is None`
- `events/middleware.py`: `ActorMiddleware` is the only place `request.actor` is set
- there: `request.META.get(ACTOR_HEADER)`, with `ACTOR_HEADER = "X-User-Id"`

## The cause

`request.META` does not store headers under their own names. A header
`X-User-Id` is stored as `HTTP_X_USER_ID`: upper case, dashes turned into
underscores, `HTTP_` in front. Looking up `"X-User-Id"` in `META` always
returns `None`, so every caller looks anonymous.

## The fix

`request.headers.get(ACTOR_HEADER)`. `request.headers` does the name
translation for you and ignores case. `request.META.get("HTTP_X_USER_ID")`
also works.

## What to take away

When many endpoints fail in the same way, look for the one thing they share
before reading any of them: middleware, settings, a base class, a fixture.
And remember the `META` naming rule; the tests send this header as
`HTTP_X_USER_ID` in `conftest.py`, which was a clue in plain sight.
