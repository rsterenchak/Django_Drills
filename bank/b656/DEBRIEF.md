## Where an efficient start looks

The failures are `KeyError: 'seatsLeft'` and a set comparison that says
`'seatsLeft'` is missing. Nothing crashes on the server. So the question is
not "what broke" but "what decides which keys a response has", and in this
project that is the serializer.

## The trail

- failing tests: the event in the response has no `seatsLeft` key
- `events/serializers.py`: `EventSerializer` declares
  `seatsLeft = IntegerField(source="seats_remaining", read_only=True)`
- `events/models.py`: `Event` has `seats_left`. There is no `seats_remaining`.

## The cause

The field's `source` names an attribute the model does not have. You would
expect that to raise, and for a normal field it does. But a read-only field is
not required, and REST framework quietly leaves out a non-required field
whose attribute is missing. The key disappears and no error is logged.

## The fix

`source="seats_left"`.

## What to take away

A key that is missing from a REST framework response, with no error anywhere,
is nearly always a `source` that does not match the model. Compare each
`source=` against the model's attribute names. Silence does not mean the
serializer is fine.
