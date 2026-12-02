Nobody can respond to events. Tapping "I'm going" or "Cancel my place"
shows "Method not allowed". Viewing events and attendee lists still works.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i -X POST localhost:8000/api/events/1/rsvp/ -H "X-User-Id: 4"
```

The response is `405 Method Not Allowed`.

### Expected

`201 Created` with `"message": "You're going"`.
