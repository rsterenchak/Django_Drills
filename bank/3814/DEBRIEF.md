## Where an efficient start looks

Three tests fail. One gets a `400` when creating a Sports event; print its
body and it says `"Sports" is not a valid choice`. So validation refused it.
Search `views.py` and `serializers.py` for a list of categories and you find
none. `EventSerializer` is a `ModelSerializer` and declares no `category`
field, which means the field and its choices are built from the model.

## The trail

- `test_create_accepts_every_listed_category[Sports]`: 400 instead of 201
- `events/views.py`: `create_event` returns 400 when `serializer.is_valid()` fails
- `events/serializers.py`: no `category` field declared, so it comes from the model
- `events/models.py`: `Event.CATEGORIES`

## The cause

`CATEGORIES` holds `"Sport"`, not `"Sports"`. The serializer therefore
rejects `"Sports"`, and `/api/categories/`, which loops over the same list,
reports a `Sport` category with nothing in it.

The seeded Riverside 5K still exists as `Sports` because the seed command
creates events with `Event.objects.create`, and saving a model does not check
`choices`. Only serializers, forms and `full_clean` do.

## The fix

`"Sports"` in `Event.CATEGORIES`.

## What to take away

With a `ModelSerializer`, a validation rule you cannot find in the serializer
lives in the model. Also notice the two symptoms: a rejected form and an odd
sidebar look unrelated, but they share one word. Two symptoms with a shared
noun usually share a cause, and the cause is wherever that noun is defined.
