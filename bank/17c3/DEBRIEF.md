## Where an efficient start looks

Every test errors during setup, before any request is made, with:

```
django.db.utils.OperationalError: no such column: events_user.bio
```

Read that as a sentence. The code asked the database for a `bio` column on
the users table, and the table has none. Two things describe that table: the
model, which is what the code expects, and the migration, which is what
actually built it. Compare them.

## The trail

- every test: fails inside the `seeded` fixture, in `seed_data`
- the error names a table and a column: `events_user.bio`
- `events/models.py`: `User` has `bio`
- `events/migrations/0001_initial.py`: the `User` table is created without it

## The cause

The migration and the model disagree. The model declares `bio`; the migration
that creates the table leaves it out, so the column never exists.

## The fix

Either is right:

- run `python manage.py makemigrations`, which notices the difference and
  writes a new migration that adds the column; or
- put `("bio", models.TextField(blank=True, default=""))` back into the
  `User` fields in `0001_initial.py`.

## What to take away

"no such column" and "no such table" are never bugs in a view or a
serializer. They mean the database was built from migrations that do not
match the models. `python manage.py makemigrations --check --dry-run` tells
you in one line whether the two agree, and is worth running early on any
unfamiliar Django project.
