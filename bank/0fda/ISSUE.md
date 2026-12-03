The mobile team says event start times have changed format. They used to
end in `Z`; now they come back with an offset and a different hour, and the
app's countdown is wrong for some users. Nothing else about events changed.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl localhost:8000/api/events/3/
```

`startsAt` is `2031-03-15T03:00:00-05:00`.

### Expected

`"startsAt": "2031-03-15T08:00:00Z"`, as in the seed data and the contract's
Event object.
