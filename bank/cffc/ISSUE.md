After this morning's deploy almost every request returns a server error:
viewing an event, publishing, responding, commenting. Logging in and the
plain list of events are about the only things that still work.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i localhost:8000/api/events/1/
```

The response is `500 Internal Server Error`.

### Expected

`200 OK` with event 1.
