Organisers cannot get to events they have not published yet. The "My
events" page fails to load at all, and opening an unpublished event from a
saved link says it does not exist.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i localhost:8000/api/events/mine/ -H "X-User-Id: 1"
curl -i localhost:8000/api/events/7/ -H "X-User-Id: 1"
```

Ava (user 1) organises event 7, which is unpublished. Both requests return
`404`.

### Expected

The first returns Ava's three events, newest first, with the unpublished one
included. The second returns event 7.
