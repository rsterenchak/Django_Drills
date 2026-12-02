from django.contrib import admin

from .models import Comment, Event, Rsvp, User

admin.site.register(User)
admin.site.register(Event)
admin.site.register(Rsvp)
admin.site.register(Comment)
