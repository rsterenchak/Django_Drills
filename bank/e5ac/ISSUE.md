Opening the attendee list of any event shows a server error, so organisers
cannot see who is coming. Everything else about the event still loads.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i localhost:8000/api/events/4/attendees/
```

The response is `500 Internal Server Error`.

### Expected

`200 OK` with the `going` and `waitlist` lists described in the contract.
