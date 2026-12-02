# Gather: The attendee list crashes

Level 1 · 60 minutes

## The issue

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

## Your task

Some of the tests fail because of this issue. Change the application code so
that every test passes.

- [`API.md`](API.md) is the contract. When the code and the contract disagree,
  the code is wrong.
- The tests in `events/tests/`, `conftest.py` and `pytest.ini` are locked. A fix
  that edits them does not count.

## Commands

| Command | What it does |
|---|---|
| `./drill test` | Runs the tests. The clock starts the first time you run it. |
| `./drill test -x -k rsvp` | Anything after `test` is passed to pytest. |
| `./drill status` | Time used and time left. |
| `./drill done` | Checks your fix. When everything passes it shows your time and the debrief. |
| `./drill hint` | Names the area of the code the bug is in. Recorded against your result. |
| `./drill reveal` | Gives up: shows the debrief and the reference fix. |

To poke at the running app:

```
python manage.py runserver
curl localhost:8000/api/events/
curl -X POST localhost:8000/api/events/1/rsvp/ -H "X-User-Id: 4"
```

`python manage.py seed_data` puts the database back to its starting state.
