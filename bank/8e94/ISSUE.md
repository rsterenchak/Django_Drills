The mobile team reports that publishing an event "fails" in their app even
though the event is there when they refresh the list. Their client treats
anything other than `201 Created` as a failure, so organisers see an error and
often publish the same event twice.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i -X POST localhost:8000/api/events/ \
  -H "X-User-Id: 1" -H "Content-Type: application/json" \
  -d '{"title": "Board Game Evening", "description": "Bring a game.", "category": "Food", "startsAt": "2031-05-01T18:30:00Z", "capacity": 20}'
```

Look at the status line of the response.

### Expected

`201 Created`, with the body the contract describes for `POST /api/events/`.
