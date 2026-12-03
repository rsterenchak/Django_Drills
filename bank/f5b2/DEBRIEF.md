## Where an efficient start looks

Two tests fail and their names say what is wrong:
`test_create_rejects_a_capacity_of_zero` and `test_update_rejects_bad_values`.
A value that should be refused is accepted. Refusing values is validation,
and validation lives in the serializer, so go straight to the `capacity`
field there.

## The trail

- failing tests: `201` and `200` where `400` was expected, both with `capacity: 0`
- `events/views.py`: both views return 400 only when `serializer.is_valid()` fails
- `events/serializers.py`: `capacity = serializers.IntegerField(min_value=0)`

## The cause

The minimum is 0. The contract says at least 1.

## The fix

`min_value=1`.

## What to take away

When input that should be rejected gets through, skip the view and open the
serializer field for that input. Then check its limits against the contract's
field table, number for number.
