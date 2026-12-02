from datetime import datetime, timezone

from django.core.management.base import BaseCommand
from django.core.management.color import no_style
from django.db import connection

from events import services
from events.models import Comment, Event, Rsvp, User

PASSWORD = "password123"

USERS = [
    ("ava@example.com", "Ava Lin", "Runs a weekend coding club."),
    ("ben@example.com", "Ben Okafor", "Plays bass and cooks for crowds."),
    ("cara@example.com", "Cara Novak", "Trail runner and gallery volunteer."),
    ("dev@example.com", "Dev Patel", ""),
]

# title, category, organiser, tags, month, day, hour, minutes, capacity, published
EVENTS = [
    ("Intro to Python Night", "Tech", "ava@example.com", ["python", "beginners"], 3, 4, 18, 90, 30, True),
    ("Open Mic at the Mill", "Music", "ben@example.com", ["live", "acoustic"], 3, 9, 19, 120, 40, True),
    ("Riverside 5K", "Sports", "cara@example.com", ["running", "outdoors"], 3, 15, 8, 60, 100, True),
    ("Dumpling Workshop", "Food", "ben@example.com", ["cooking", "beginners"], 3, 21, 17, 150, 2, True),
    ("Debugging Clinic", "Tech", "ava@example.com", ["python", "debugging"], 4, 2, 18, 60, 12, True),
    ("Sketching in the Park", "Art", "cara@example.com", ["drawing", "outdoors"], 4, 11, 10, 120, 15, True),
    ("Members-only Planning Session", "Tech", "ava@example.com", ["planning"], 4, 20, 18, 45, 8, False),
]

DESCRIPTIONS = {
    "Intro to Python Night": "A relaxed evening for people who have never written a line of Python. Bring a laptop; we will get it set up and write a small program together before the night is over.",
    "Open Mic at the Mill": "Three songs or ten minutes, whichever comes first. Sign up at the door.",
    "Riverside 5K": "A flat, friendly loop along the river path. All paces welcome, and there is coffee at the finish.",
    "Dumpling Workshop": "Fold, pleat and steam. The kitchen is small, so places are limited.",
    "Debugging Clinic": "Bring a bug you are stuck on. We read the error together, find where it starts and work back to the cause.",
    "Sketching in the Park": "Pencils and paper provided. We meet by the bandstand and draw whatever is in front of us.",
    "Members-only Planning Session": "Agenda and room booking for next season. Not yet announced.",
}


def restart_ids(models):
    """Start id numbering again from 1.

    Without this a second seed would give Ava a new id, and every example
    request in the docs that names user 1 or event 4 would stop working.
    """
    sequences = [{"table": model._meta.db_table, "column": "id"} for model in models]
    with connection.cursor() as cursor:
        for sql in connection.ops.sequence_reset_by_name_sql(no_style(), sequences):
            cursor.execute(sql)


class Command(BaseCommand):
    help = "Reset the database to a small, known set of users, events and RSVPs."

    def handle(self, *args, **options):
        Comment.objects.all().delete()
        Rsvp.objects.all().delete()
        Event.objects.all().delete()
        User.objects.all().delete()
        restart_ids([User, Event, Rsvp, Comment])

        users = {}
        for email, name, bio in USERS:
            user = User(username=email, email=email, name=name, bio=bio)
            user.set_password(PASSWORD)
            user.save()
            users[email] = user

        events = {}
        for title, category, organiser, tags, month, day, hour, minutes, capacity, published in EVENTS:
            events[title] = Event.objects.create(
                title=title,
                description=DESCRIPTIONS[title],
                category=category,
                tags=tags,
                starts_at=datetime(2031, month, day, hour, 0, tzinfo=timezone.utc),
                duration_minutes=minutes,
                capacity=capacity,
                published=published,
                organiser=users[organiser],
            )

        # The workshop has two seats, so the third person lands on the waitlist.
        workshop = events["Dumpling Workshop"]
        for email in ["ava@example.com", "cara@example.com", "dev@example.com"]:
            services.place_rsvp(workshop, users[email])

        services.place_rsvp(events["Intro to Python Night"], users["ben@example.com"])
        services.place_rsvp(events["Riverside 5K"], users["ava@example.com"])

        Comment.objects.create(
            event=events["Riverside 5K"],
            author=users["ava@example.com"],
            body="Is the path stroller-friendly?",
        )
        Comment.objects.create(
            event=events["Riverside 5K"],
            author=users["cara@example.com"],
            body="Yes, it is paved the whole way.",
        )

        if options["verbosity"] > 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Seeded {len(users)} users and {len(events)} events. "
                    f"Every password is '{PASSWORD}'."
                )
            )
