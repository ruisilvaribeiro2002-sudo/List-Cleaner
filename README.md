# List Cleaner

A small Python script that turns a messy prospect list into one row per firm, and lists the rows a person should check.

## The problem

A prospect list that grows every week repeats itself. The same firm comes back with its name in capitals, or its website written another way:

```
larkfieldsolicitors.example
https://www.larkfieldsolicitors.example/
LARKFIELDSOLICITORS.EXAMPLE
```

A spreadsheet sees three different websites, so the same firm could be contacted three times. Some rows also have no email, or an email that doesn't match the firm's website.

## How to run it

You need Python 3. It was tested on 3.9, and there is nothing else to install.

```bash
python3 clean.py sample-prospects.csv
```

Your CSV needs the columns `week` (as `YYYY-MM-DD`), `firm`, `email` and `website`. Any other columns are kept.

The script writes two files beside your CSV, replacing any from an earlier run:

- `clean.csv`: one row per firm, from its latest week
- `review.csv`: firms to check, with a reason. They stay in `clean.csv` too.

Two rows are the same firm when their websites match, ignoring capitals, `http://`, `https://`, `www.` and trailing slashes. Your original file is never changed.

To run the tests:

```bash
python3 -m unittest -v
```

## Example output

**The sample data is invented.** The firms in `sample-prospects.csv` are made up, and their websites use `.example`, an ending reserved for examples.

Running the script on it prints:

```
40 rows in, 29 firms out, 3 firms to review
```

`review.csv` then contains these firms (some columns left out here):

| week | firm | email | reason |
|---|---|---|---|
| 2026-11-02 | Dunmore Legal Ltd | | email missing |
| 2026-11-16 | Vale & Co LLP | info@valeandpartners.example | email domain (valeandpartners.example) differs from website (valeandcollp.example) |
| 2026-11-16 | Copperfield Law | | email missing |

## What I would add next

- **A contacted list**, so firms already contacted are left out of later lists. For now, repeats are only removed within one file.
- **Tidier output**: consistent website addresses, and normal capitals for names such as `LARKFIELD SOLICITORS`.
- **Signal history**, to show how a firm's `signal` changed between weeks. For now, only the latest is kept.
