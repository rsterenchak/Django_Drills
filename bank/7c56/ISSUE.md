When someone gives up their place at a full event, the seat stays empty:
the next person on the waitlist is not moved up. The same happens when an
organiser raises the capacity of a full event. Events without a waitlist
behave normally.

### Steps to reproduce

```
python manage.py seed_data
python manage.py runserver
curl -X DELETE localhost:8000/api/events/4/rsvp/ -H "X-User-Id: 1"
curl localhost:8000/api/events/4/attendees/
```

Ava (user 1) cancels her place at the Dumpling Workshop. Afterwards only Cara
is going and Dev is still on the waitlist.

### Expected

Dev, who has waited longest, is moved to `going`, and the workshop is full
again.
