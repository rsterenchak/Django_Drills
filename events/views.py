from django.db.models import Q
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import services
from .models import Comment, Event, Rsvp, User
from .serializers import (
    CommentSerializer,
    EventSerializer,
    RsvpSerializer,
    UserSerializer,
)


def error(message, code):
    return Response({"error": message}, status=code)


def auth_required():
    return error("Authentication required", status.HTTP_401_UNAUTHORIZED)


def not_found():
    return error("Event not found", status.HTTP_404_NOT_FOUND)


def visible_event(pk, actor):
    """Return the event a caller is allowed to see, or None.

    A published event is visible to everyone. An unpublished one is visible
    only to its organiser, and looks like a missing event to anyone else.
    """
    try:
        event = Event.objects.select_related("organiser").get(pk=pk)
    except Event.DoesNotExist:
        return None
    if not event.published and event.organiser != actor:
        return None
    return event


@api_view(["POST"])
def login(request):
    email = request.data.get("email")
    password = request.data.get("password")
    if not email or not password:
        return error("Email and password are required", status.HTTP_400_BAD_REQUEST)
    user = User.objects.filter(email__iexact=email).first()
    if user is None or not user.check_password(password):
        return error("Invalid email or password", status.HTTP_401_UNAUTHORIZED)
    return Response({"message": "Login successful", "user": UserSerializer(user).data})


@api_view(["GET", "POST"])
def event_collection(request):
    if request.method == "POST":
        return create_event(request)
    return list_events(request)


def list_events(request):
    events = Event.objects.filter(published=True).select_related("organiser")

    category = request.query_params.get("category")
    if category:
        events = events.filter(category__iexact=category)

    search = request.query_params.get("search")
    if search:
        events = events.filter(
            Q(title__icontains=search) | Q(description__icontains=search)
        )

    events = list(events)

    # Tags are stored as a JSON list, which SQLite cannot search, so the tag
    # filter runs here instead of in the query.
    tag = request.query_params.get("tag")
    if tag:
        wanted = tag.lower()
        events = [e for e in events if wanted in (t.lower() for t in e.tags)]

    data = EventSerializer(events, many=True).data
    return Response({"events": data, "count": len(data)})


def create_event(request):
    if request.actor is None:
        return auth_required()
    serializer = EventSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    event = serializer.save(organiser=request.actor)
    return Response(
        {"message": "Event created successfully", "event": EventSerializer(event).data},
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
def my_events(request):
    if request.actor is None:
        return auth_required()
    # Unpublished events are included: this is the organiser's own list.
    events = request.actor.events.select_related("organiser").order_by("-created_at", "-id")
    data = EventSerializer(events, many=True).data
    return Response({"events": data, "count": len(data)})


@api_view(["GET", "PUT", "DELETE"])
def event_item(request, pk):
    event = visible_event(pk, request.actor)
    if event is None:
        return not_found()

    if request.method == "GET":
        return Response({"event": EventSerializer(event).data})

    if request.actor is None:
        return auth_required()
    if event.organiser != request.actor:
        return error(
            "Only the organiser can change this event", status.HTTP_403_FORBIDDEN
        )

    if request.method == "DELETE":
        event.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # PUT accepts any subset of the fields.
    serializer = EventSerializer(event, data=request.data, partial=True)
    if not serializer.is_valid():
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    event = serializer.save()
    # A larger capacity may have opened seats for people on the waitlist.
    services.fill_seats(event)
    return Response(
        {"message": "Event updated successfully", "event": EventSerializer(event).data}
    )


@api_view(["POST", "DELETE"])
def event_rsvp(request, pk):
    if request.actor is None:
        return auth_required()
    event = visible_event(pk, request.actor)
    if event is None:
        return not_found()

    if request.method == "POST":
        try:
            rsvp = services.place_rsvp(event, request.actor)
        except services.AlreadyResponded:
            return error(
                "You have already responded to this event", status.HTTP_409_CONFLICT
            )
        message = (
            "You're going" if rsvp.status == Rsvp.GOING else "You're on the waitlist"
        )
        return Response(
            {
                "message": message,
                "rsvp": RsvpSerializer(rsvp).data,
                "event": EventSerializer(event).data,
            },
            status=status.HTTP_201_CREATED,
        )

    try:
        services.cancel_rsvp(event, request.actor)
    except services.NoRsvp:
        return error("You have no RSVP for this event", status.HTTP_404_NOT_FOUND)
    return Response({"message": "RSVP cancelled", "event": EventSerializer(event).data})


@api_view(["GET"])
def event_attendees(request, pk):
    event = visible_event(pk, request.actor)
    if event is None:
        return not_found()
    rsvps = event.rsvp_set.select_related("user")
    going = [r.user for r in rsvps if r.status == Rsvp.GOING]
    waitlist = [r.user for r in rsvps if r.status == Rsvp.WAITLIST]
    return Response(
        {
            "going": UserSerializer(going, many=True).data,
            "waitlist": UserSerializer(waitlist, many=True).data,
        }
    )


@api_view(["GET", "POST"])
def event_comments(request, pk):
    event = visible_event(pk, request.actor)
    if event is None:
        return not_found()

    if request.method == "GET":
        data = CommentSerializer(event.comments.select_related("author"), many=True).data
        return Response({"comments": data, "count": len(data)})

    if request.actor is None:
        return auth_required()
    serializer = CommentSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    comment = serializer.save(event=event, author=request.actor)
    return Response(
        {"message": "Comment added", "comment": CommentSerializer(comment).data},
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
def categories(request):
    published = Event.objects.filter(published=True)
    data = [
        {"name": name, "count": published.filter(category=name).count()}
        for name in Event.CATEGORIES
    ]
    return Response({"categories": data})
