This drill has three bugs. Each one hides the next.

## Where an efficient start looks

Thirty-one failures, and nearly all are `415`. They are spread over login,
events and comments, which share no view. What they share is that each sends
a JSON body. 415 means "I do not accept this content type", and what the API
accepts is decided once for the whole project.

## The trail

**1. The 415.** `gather/settings.py`, `REST_FRAMEWORK`:
`DEFAULT_PARSER_CLASSES` lists only `FormParser`. The contract says bodies
are JSON. Fix: `"rest_framework.parsers.JSONParser"`.

**2. Run again: one failure.** Adding a comment crashes with
`IntegrityError: NOT NULL constraint failed: events_comment.author_id`. The
last project frame is `event_comments`, at `serializer.save(event=event)`.
`author` is read-only in the serializer, so the view has to pass it. Fix:
`serializer.save(event=event, author=request.actor)`.

**3. Run again: the same test, a new error.** `KeyError: 'createdAt'`. The
comment comes back without that key and nothing raised. In
`CommentSerializer`, `createdAt` has `source="created"`; the model's
attribute is `created_at`. REST framework quietly leaves out a read-only
field whose attribute does not exist. Fix: `source="created_at"`.

## The cause

Three separate edits on one path: the project stopped parsing JSON, the
comment view stopped passing the author, and the comment serializer points at
an attribute that does not exist.

## What to take away

A failure that crosses unrelated views has a project-wide cause, so start in
settings. After that, the same test failed three times with three different
errors. That is progress, not a loop: each error was further down the
request than the last. Rerun after every fix and read the new error fresh.
