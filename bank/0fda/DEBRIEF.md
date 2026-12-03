## Where an efficient start looks

Two tests fail on the same field. Read the difference carefully:

```
- 2031-05-01T18:30:00Z
+ 2031-05-01T13:30:00-05:00
```

Those are the same moment written two ways. Nothing is stored wrongly and no
arithmetic is off: the time is being displayed in a different time zone. That
rules out the model and the database. The serializer's `startsAt` is a plain
`DateTimeField` with no format of its own, so it uses the project's time
zone, and that is set in one place.

## The trail

- failing tests: `startsAt` has an offset of `-05:00` instead of `Z`
- `events/serializers.py`: `startsAt` is an ordinary `DateTimeField`, nothing unusual
- REST framework writes datetimes in the project's current time zone
- `gather/settings.py`: `TIME_ZONE`

## The cause

`TIME_ZONE` is `"America/Chicago"`. Datetimes are still stored in UTC, but
they are written out in Chicago time.

## The fix

`TIME_ZONE = "UTC"`.

## What to take away

Before chasing a wrong time, work out whether it is a different moment or
the same moment in a different zone. Same moment means a display setting,
and the place to look is `settings.py`, not the code that handles the field.
Converting one of the two values by hand takes ten seconds and decides which
half of the project you search.
