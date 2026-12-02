Since this morning every signed-in user is told "Authentication required"
when they try to publish an event, respond to one, or comment. Browsing
events still works. Signing out and in again does not help.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i -X POST localhost:8000/api/events/1/rsvp/ -H "X-User-Id: 4"
```

The response is `401` with `{"error": "Authentication required"}`.

### Expected

`201 Created` with `"message": "You're going"`. User 4 exists and the header
is the one the contract names.
