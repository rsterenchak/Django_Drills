from rest_framework import serializers

from .models import Comment, Event, Rsvp, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "name", "email", "bio"]


class EventSerializer(serializers.ModelSerializer):
    """Reads and writes an event in the API's camelCase shape.

    The model uses snake_case, so each renamed field names its model
    attribute with `source`.
    """

    summary = serializers.CharField(required=False, allow_blank=True, max_length=160)
    tags = serializers.ListField(
        child=serializers.CharField(max_length=40), required=False
    )
    startsAt = serializers.DateTimeField(source="starts_at")
    durationMinutes = serializers.IntegerField(
        source="duration_minutes", required=False, min_value=1
    )
    capacity = serializers.IntegerField(min_value=1)
    published = serializers.BooleanField(required=False)
    goingCount = serializers.IntegerField(source="going_count", read_only=True)
    seatsLeft = serializers.IntegerField(source="seats_left", read_only=True)
    organiser = UserSerializer(read_only=True)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "summary",
            "category",
            "tags",
            "startsAt",
            "durationMinutes",
            "capacity",
            "goingCount",
            "seatsLeft",
            "published",
            "organiser",
            "createdAt",
            "updatedAt",
        ]

    def validate_title(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value


class RsvpSerializer(serializers.ModelSerializer):
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)

    class Meta:
        model = Rsvp
        fields = ["status", "createdAt"]


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "body", "author", "createdAt"]

    def validate_body(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value
