## Where an efficient start looks

Three tests fail and all three show Cara and Dev swapped. Look at which test
is the simplest: `test_attendees_are_listed_in_the_order_they_responded` makes
one GET request straight after seeding and changes nothing. If a read-only
test fails, the data was wrong before the API was asked anything. That takes
the views and the services off the top of the suspect list and puts the code
that creates the data there.

`conftest.py` shows where the data comes from: the `seeded` fixture runs the
`seed_data` command.

## The trail

- `test_attendees_are_listed_in_the_order_they_responded`: wrong straight after seeding
- `conftest.py`: `seeded` calls `call_command("seed_data")`
- `events/management/commands/seed_data.py`: the loop that responds to the workshop

## The cause

The loop responds as Ava, then Dev, then Cara. The workshop has two seats, so
Dev takes the second one and Cara lands on the waitlist. The contract says
the order is Ava, Cara, Dev.

## The fix

Put the emails in the contract's order: Ava, Cara, Dev.

## What to take away

Before reading any logic, ask whether the test fails before it does anything.
A failing read-only test means fixtures or seed data, not request handling.
Every minute spent in `views.py` and `services.py` on this drill was spent on
correct code; the cheapest way to avoid that is to find the simplest failing
test first and see what it actually exercises.
