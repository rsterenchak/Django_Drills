A new developer set the project up from scratch and cannot get any data
in. Creating the tables works, then seeding fails with a database error. The
test suite fails the same way on every test.

### Steps to reproduce

```
rm -f db.sqlite3
python manage.py migrate
python manage.py seed_data
```

The last command stops with a database error.

### Expected

`Seeded 4 users and 7 events.`
