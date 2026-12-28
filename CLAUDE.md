# List Cleaner

`clean.py` takes a CSV of prospect firms and writes two files beside it:
- `clean.csv`: one row per firm (matched by website), keeping the latest week
- `review.csv`: firms a person must check, with a reason

It uses only Python's standard library and never changes the input file.

## Run
- Clean a list: `python3 clean.py sample-prospects.csv`
- Test: `python3 -m unittest -v`

## Rules
- Real data lives only in `private/`. Never copy it into code, tests or docs.
- `sample-prospects.csv` is made-up data; use it for tests and examples.
- Every change must pass the test before you say it is done.
