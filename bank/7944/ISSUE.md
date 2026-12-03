Attendance numbers are wrong all over the site. Events that nobody has
responded to show people going, and a brand new event shows attendees the
moment it is published. Seats left are wrong to match.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl localhost:8000/api/events/2/
```

Nobody has responded to event 2, yet `goingCount` is `4`.

### Expected

`"goingCount": 0` and `"seatsLeft": 40` for event 2.
