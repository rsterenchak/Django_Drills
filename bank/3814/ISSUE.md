Organisers cannot publish Sports events. The form says the category is not
valid, although Sports is one of the choices on offer. The category sidebar
looks wrong as well: Sports is gone and there is an entry the web app does not
recognise. Sports events that already existed still appear in the list.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i -X POST localhost:8000/api/events/ \
  -H "X-User-Id: 1" -H "Content-Type: application/json" \
  -d '{"title": "Board Game Evening", "description": "Bring a game.", "category": "Sports", "startsAt": "2031-05-01T18:30:00Z", "capacity": 20}'
curl localhost:8000/api/categories/
```

The first request is refused with `400`.

### Expected

`201 Created` for the Sports event, and `/api/categories/` lists exactly
`Tech`, `Music`, `Sports`, `Food`, `Art`.
