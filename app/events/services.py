"""Seat and waitlist rules for events.

Views call these functions and never change an RSVP's status themselves, so
the rules live in one place:

- An RSVP is "going" while the event has a free seat, otherwise "waitlist".
- When a seat frees up, the person who has waited longest gets it.
"""

from django.db import transaction

from .models import Rsvp


class AlreadyResponded(Exception):
    """The user already has an RSVP for this event."""


class NoRsvp(Exception):
    """The user has no RSVP for this event."""


@transaction.atomic
def place_rsvp(event, user):
    if Rsvp.objects.filter(event=event, user=user).exists():
        raise AlreadyResponded()
    status = Rsvp.GOING if event.seats_left > 0 else Rsvp.WAITLIST
    return Rsvp.objects.create(event=event, user=user, status=status)


@transaction.atomic
def cancel_rsvp(event, user):
    try:
        rsvp = Rsvp.objects.get(event=event, user=user)
    except Rsvp.DoesNotExist:
        raise NoRsvp()
    rsvp.delete()
    # Cancelling a waitlist place frees no seat, and fill_seats then finds
    # nothing to do.
    fill_seats(event)


def fill_seats(event):
    """Move people off the waitlist, longest wait first, while seats are free.

    Returns how many people were moved.
    """
    free = event.seats_left
    if free <= 0:
        return 0
    waiting = event.rsvps.filter(status=Rsvp.WAITLIST).order_by("created_at", "id")
    moved = 0
    for rsvp in waiting[:free]:
        rsvp.status = Rsvp.GOING
        rsvp.save(update_fields=["status"])
        moved += 1
    return moved
