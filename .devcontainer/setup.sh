#!/usr/bin/env bash
# Gets the drill ready to run. The clock does not start here; it starts on
# the first ./drill test.

pip install --quiet -r requirements.txt

# The bug in this drill may stop the database from being built or seeded.
# That is part of the drill, so setup carries on either way.
if python manage.py migrate --verbosity 0 && python manage.py seed_data; then
  echo "Database ready."
else
  echo "The database could not be prepared. Read the error above: it may be your first clue."
fi

echo
echo "Read README.md, then run ./drill test to start the clock."
