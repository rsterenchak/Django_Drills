An organiser published an event with a capacity of 0 by mistake, and the
site accepted it. Nobody can ever get a seat at it. The same thing happens
when editing an existing event's capacity down to 0.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i -X POST localhost:8000/api/events/ \
  -H "X-User-Id: 1" -H "Content-Type: application/json" \
  -d '{"title": "Board Game Evening", "description": "Bring a game.", "category": "Food", "startsAt": "2031-05-01T18:30:00Z", "capacity": 0}'
```

The response is `201 Created`.

### Expected

`400` with an error under `capacity`. The contract says capacity is a whole
number, at least 1.
