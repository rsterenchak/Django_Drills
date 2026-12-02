from django.urls import path

from . import views

urlpatterns = [
    path("auth/login/", views.login, name="login"),
    path("categories/", views.categories, name="categories"),
    path("events/", views.event_collection, name="event-collection"),
    path("events/mine/", views.my_events, name="my-events"),
    path("events/<int:pk>/", views.event_item, name="event-item"),
    path("events/<int:pk>/rsvp/", views.event_rsvp, name="event-rsvp"),
    path("events/<int:pk>/attendees/", views.event_attendees, name="event-attendees"),
    path("events/<int:pk>/comments/", views.event_comments, name="event-comments"),
]
