from django.contrib.auth.models import AbstractUser
from django.db import models

SUMMARY_LENGTH = 120


def make_summary(text):
    """Shorten a description to a one-line summary.

    Text that already fits is returned unchanged. Longer text is cut at the
    last whole word inside the limit and marked with an ellipsis.
    """
    text = " ".join(text.split())
    if len(text) <= SUMMARY_LENGTH:
        return text
    cut = text[:SUMMARY_LENGTH].rsplit(" ", 1)[0]
    return cut + "..."


class User(AbstractUser):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=120)
    bio = models.TextField(blank=True, default="")

    def __str__(self):
        return self.email


class Event(models.Model):
    CATEGORIES = ["Tech", "Music", "Sports", "Food", "Art"]
    CATEGORY_CHOICES = [(name, name) for name in CATEGORIES]

    title = models.CharField(max_length=200)
    description = models.TextField()
    summary = models.CharField(max_length=160, blank=True, default="")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    tags = models.JSONField(default=list, blank=True)
    starts_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=60)
    capacity = models.PositiveIntegerField()
    published = models.BooleanField(default=True)
    organiser = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="events"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Soonest first; the id keeps events at the same time in a stable order.
        ordering = ["starts_at", "id"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        # A summary the organiser wrote is kept; an empty one is generated.
        if not self.summary:
            self.summary = make_summary(self.description)
        super().save(*args, **kwargs)

    @property
    def going_count(self):
        return self.rsvps.filter(status=Rsvp.GOING).count()

    @property
    def seats_left(self):
        return max(self.capacity - self.going_count, 0)


class Rsvp(models.Model):
    GOING = "going"
    WAITLIST = "waitlist"
    STATUS_CHOICES = [(GOING, "Going"), (WAITLIST, "Waitlist")]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="rsvps")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="rsvps")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["event", "user"], name="one_rsvp_per_user_per_event"
            )
        ]

    def __str__(self):
        return f"{self.user} -> {self.event} ({self.status})"


class Comment(models.Model):
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="comments"
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"{self.author}: {self.body[:40]}"
