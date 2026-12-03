# Gather: {{TITLE}}

Level {{LEVEL}} · {{MINUTES}} minutes

## The issue

{{ISSUE}}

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
| `./drill done` | Checks your fix. When everything passes it shows your time and the debrief, and logs the result. |
| `./drill hint` | Names the area of the code the bug is in. Recorded against your result. |
| `./drill reveal` | Gives up: shows the debrief and the reference fix. Logged as given up if you have not solved it yet. |
| `./drill next` | Deals another drill at this level and switches this Codespace to it. |
| `./drill next 3` | The same, at level 3. `./drill next any view` picks any level in one area. |

`./drill next` on a drill you have not finished drops it: it goes back into the
bank, nothing is logged, and your edits are discarded. It asks first.

To poke at the running app:

```
python manage.py runserver
curl localhost:8000/api/events/
curl -X POST localhost:8000/api/events/1/rsvp/ -H "X-User-Id: 4"
```

`python manage.py seed_data` puts the database back to its starting state.
