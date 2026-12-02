On a freshly seeded database the Dumpling Workshop shows Dev with a seat
and Cara on the waitlist. Cara says she signed up before Dev did. Support
checked two other events and they look right.

### Steps to reproduce

```
python manage.py migrate
python manage.py seed_data
python manage.py runserver
curl localhost:8000/api/events/4/attendees/
```

### Expected

`going` is Ava and Cara, `waitlist` is Dev, as the seed data section of the
contract describes.
