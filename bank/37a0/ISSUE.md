Organisers cannot publish events at all. The Publish button reports that
the request was refused. Separately, the web team mentions that people's bios
have disappeared from profile cards across the site.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i -X POST localhost:8000/api/events/ \
  -H "X-User-Id: 1" -H "Content-Type: application/json" \
  -d '{"title": "Board Game Evening", "description": "Bring a game.", "category": "Food", "startsAt": "2031-05-01T18:30:00Z", "capacity": 20}'
curl localhost:8000/api/events/3/
```

The first request is refused. In the second, look at the organiser.

### Expected

`201 Created` for the new event, and every user object carries `bio`, as the
contract describes.
