Attendee lists show the most recent response first. Organisers use the
list to see who signed up earliest, and it now reads backwards. Who has a
seat and who is waiting is still correct.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl localhost:8000/api/events/4/attendees/
```

`going` lists Cara before Ava.

### Expected

`going` is Ava, then Cara: the order people responded, as the contract says
for `GET /api/events/{id}/attendees/`.
