The events page has stopped showing "N seats left". The web team says the
field they read is simply gone from the API's responses. Nothing errors and
the rest of each event looks right.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl localhost:8000/api/events/1/
```

Look for `seatsLeft` in the response.

### Expected

Every event carries `seatsLeft`, as in the Event object in the contract. For
event 1 it is `29`.
