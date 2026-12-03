# Django Drills

Timed fix-the-bug practice on a real Django REST API. Each drill is a copy of
the app with a bug put in, a bug report, and a suite of tests where some fail.
The job is to make every test pass by changing the application code, inside 60
minutes.

The app is **Gather**, a small events platform: people publish events, others
take a seat or join the waitlist. Its contract is in [`app/API.md`](app/API.md).

## Results

<!-- results:start -->
No drills finished yet. The first result appears here about a minute after `./drill done`.
<!-- results:end -->

Finishing a drill in its Codespace adds it here about a minute later. Time is
measured from the first `./drill test` to the `./drill done` that passes.
"Test runs" counts how often the suite was run on the way.

## Start a drill

1. Open the **Actions** tab, choose **Start drill**, then **Run workflow**.
   Pick a level, and an area of the code if you want to work on a weak spot.
2. When the run finishes, open it. The summary has a link that opens the drill
   in a Codespace.
3. In the Codespace, read the README and run `./drill test`. That starts the
   clock.

`./drill done` checks the fix. When every test passes it shows the time taken
and a debrief: where an efficient start would have looked, and the trail from
the failing test to the cause. It also sends the result to the table above.
`./drill reveal` before solving is logged as giving up.

### The next drill, without leaving the Codespace

Once a Codespace is open there is no need to come back here. In its terminal:

| Command | What it does |
|---|---|
| `./drill next` | Deals another drill at the same level and switches the Codespace to it. |
| `./drill next 3` | The same, at level 3. |
| `./drill next any view` | Any level, in the `view` area. |

After a finished drill this simply moves on. On a drill that is not finished
it asks first, then drops it: the drill goes back into the bank as if it had
never been dealt, and nothing is added to the results. Either way the old
drill's branch is deleted and its edits are discarded.

The same drop is available from this page: run **Start drill** with **Drop
drills I have not finished** ticked. Without the tick, **Start drill** deals a
new drill and leaves the earlier one open.

Each drill is its own branch, named like `drill/L2-3fa9`. The branch has a
single commit, so its history cannot show where the bug went in. Delete the
branch and its Codespace when you are finished with them.

## Levels

A level says how far the cause sits from the symptom, not how hard the fix is.
Most fixes are one line.

| Level | What it is like |
|---|---|
| 1 | The failure names the file and the line, or the one value that is wrong. |
| 2 | The failure shows up in one place and the cause is one step away: a model behind a serializer, middleware in front of a view. |
| 3 | The code on the obvious path reads correctly, and the cause is somewhere you would not open first. Often nothing crashes and the data is simply wrong. |
| 4 | Several bugs. The first hides the others, so fixing it uncovers the next. |

## What the drills cover

Every drill is a bug in existing code that the tests catch. The bank is
sorted by the area of the app the bug sits in:

<!-- coverage:start -->
| Area | Where it is | What goes wrong there | Drills | Finished |
|---|---|---|---|---|
| routing | `events/urls.py` | A URL reaches the wrong view or no view at all | 2 | 0 |
| middleware | `events/middleware.py` | Code that runs before every view gets something wrong, such as who the caller is | 1 | 0 |
| view | `events/views.py` | Request handling: status codes, allowed methods, what is passed on, error handling | 5 | 0 |
| permission | `events/views.py` | Who may see or change what | 2 | 0 |
| query | `events/views.py, events/models.py` | What is fetched from the database: filters, lookups, counts | 3 | 0 |
| serializer | `events/serializers.py` | The JSON shape: field names, missing fields, what is required, validation | 4 | 0 |
| model | `events/models.py` | Data rules: choices, defaults, computed values, ordering | 3 | 0 |
| service | `events/services.py` | Business rules: who gets a seat and who waits | 1 | 0 |
| migration | `events/migrations/` | The database tables do not match the models | 1 | 0 |
| settings | `gather/settings.py` | Configuration: something is switched off, missing or in the wrong order | 3 | 0 |
| seed | `events/management/commands/seed_data.py` | The starting data is wrong, so correct code gives wrong answers | 1 | 0 |

19 drills in the bank (level 1: 4, level 2: 6, level 3: 5, level 4: 4).
A drill with several bugs is counted under each area it touches.
<!-- coverage:end -->

To work on one area, name it when starting a drill: pick it in **Start
drill**, or run `./drill next any view` in a Codespace.

## What is in this repository

| Path | What it holds |
|---|---|
| `app/` | The working app. Every test passes here. |
| `bank/` | One folder per bug: the patch that breaks the app, the report, and the debrief. **Reading this folder spoils the drills.** |
| `bank/dealt.json` | Which drills have been dealt, so the next one is new. |
| `results/` | One file per finished drill, sent from the Codespace by `./drill done`. |
| `bank/areas.json` | The areas a bug can sit in, with the file each one means. |
| `tools/render_readme.py` | Rebuilds the Results and coverage sections of this README. The Update README workflow runs it. |
| `tools/make_drill.py` | Builds a drill from the app and one bank entry. The Start drill workflow runs it. |
| `tools/capture_bug.py` | Turns edits in your working tree into a new bank entry. |
| `tools/verify_bank.py` | Proves every bank entry is a fair drill. |
| `tools/drill_template/` | The files added to every drill: the `drill` command, the README, the Codespace setup. |

## A fair drill

`tools/verify_bank.py` runs on every push and checks that:

- the untouched app passes every test;
- each bug's patch applies cleanly and leaves the tests alone;
- with the patch in, exactly the tests the entry lists fail;
- taking the patch out makes every test pass again;
- the report and the debrief are written.

A bug that no test catches, or that cannot be fixed without editing a test,
never reaches a drill.

## Add a bug to the bank

Open a Codespace on `main`, then:

1. Break the app by editing files under `app/`. Edit existing code only.
2. Capture it:

   ```
   python tools/capture_bug.py --level 2 --category middleware \
       --title "Signed-in users are told to sign in"
   ```

   This saves the edits as a patch, records which tests they break, creates
   `bank/<id>/`, and puts `app/` back the way it was.
3. Write `bank/<id>/ISSUE.md` as a user or a teammate would report it. Describe
   what they see and never where the bug is.
4. Write `bank/<id>/DEBRIEF.md`: the efficient first look, the trail, the cause,
   the fix, and the habit to take away.
5. Run `python tools/verify_bank.py`, then commit and push.

The category must be an area listed in `bank/areas.json`. To use a new one,
add it there and to the choices in `.github/workflows/start-drill.yml`.

When a drill has bugs in more than one area, add an `areas` list to its
`meta.json`, for example `"areas": ["routing", "view"]`. `./drill hint` shows
that list.

## Change the app

Changes to `app/` can shift the lines a bank patch expects. After any change,
run `python tools/verify_bank.py`. An entry that no longer applies is reported
by name; recapture it or delete its folder.

## Run things locally

```
pip install -r app/requirements.txt
cd app && python -m pytest
python tools/verify_bank.py
python tools/make_drill.py --level 2 --out /tmp/drill
```
