Nothing can be submitted. Logging in, publishing an event, editing one
and commenting all fail with an error about the request's format. Reading
pages still works.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -i -X POST localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "ava@example.com", "password": "password123"}'
```

The response is `415 Unsupported Media Type`.

### Expected

`200 OK` with `"message": "Login successful"`.
