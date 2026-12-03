## Where an efficient start looks

Fifty-five tests fail with the same last line:

```
AttributeError: 'WSGIRequest' object has no attribute 'actor'
```

Fifty-five views did not break at once. They all read `request.actor`, and
nothing has put it there. So the question is who is supposed to set it:

```
grep -rn "actor" events/ gather/
```

## The trail

- any failing test: a view reads `request.actor` and the request has none
- `events/middleware.py`: `ActorMiddleware` sets `request.actor` on every request, and reads correctly
- so it is not running: `gather/settings.py`, the `MIDDLEWARE` list

## The cause

`events.middleware.ActorMiddleware` is missing from `MIDDLEWARE`. A middleware
class does nothing until it is listed there, however correct its code is.

## The fix

Add `"events.middleware.ActorMiddleware"` to the end of `MIDDLEWARE` in
`gather/settings.py`.

## What to take away

When code that looks right seems to have no effect, ask whether it runs at
all before reading it again. For middleware, apps and URL files the answer is
in `settings.py` or `urls.py`, not in the file itself. The comment above
`REST_FRAMEWORK` in the settings even says the API relies on this middleware.
