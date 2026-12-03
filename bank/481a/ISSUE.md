The events page is down. Visitors see a server error where the list of
events should be. Pages for single events still open if you have the link.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i localhost:8000/api/events/
```

The response is `500 Internal Server Error`.

### Expected

`200 OK` with the six published events, as the contract describes for
`GET /api/events/`.
