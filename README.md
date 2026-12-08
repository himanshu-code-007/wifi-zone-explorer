# Wi-Fi Indoor Zone Explorer - Task 1 (Python)

A command-line tool that parses exactly seven Wi-Fi signal-strength readings, ranks them, and validates/summarises CSV files with seven signal columns. Standard library only; `pytest` is needed just for the tests.

## Setup (needs Python 3.9+)

```bash
git clone <repo-url> wifi-zone-explorer
cd wifi-zone-explorer
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest                   # expect: 56 passed
```

## Use

Rank seven readings (space- or comma-separated, always run from the repo root):

```bash
python -m wifizone rank -45 -50 -50 -60 -70 -70 -80
python -m wifizone rank -50,-50,-60,-70,-70,-80,-80
python -m wifizone rank --json -45 -52 -60 -71 -66 -80 -58
```

Validate and summarise a CSV file:

```bash
python -m wifizone report fixtures/mixed.csv
python -m wifizone report fixtures/mixed.csv --format json --output report.json
python -m wifizone report fixtures/mixed.csv --strict      # exit 1 if any row is rejected
```

Example output is in `reports/` (`sample_report.txt`, `sample_report.json`, `cli_examples.txt`).

**Exit codes:** `0` success - `1` bad readings, bad file, or `--strict` with rejected rows - `2` usage error (unknown option, missing argument).

## Rules (these become the Task 3 data contract)

| Rule | Value |
|---|---|
| Readings per row | exactly 7: `signal_1` ... `signal_7` |
| Type | whole numbers only (`-50` ok, `-50.5` and `abc` rejected; a leading `+` is accepted) |
| Range | `-120` to `0` dBm inclusive (change in `wifizone/config.py`) |
| Strongest | the value closest to 0 dBm (`-40` beats `-70`) |
| Weakest | the value furthest below 0 |
| **Tie rule** | the **lowest signal number wins**; the other tied signals are listed as `tie with ...`. Same rule for strongest and weakest. If all seven are equal, `signal_1` is both. |
| Missing value | an empty cell. The whole row is rejected (no guessing/imputation). |
| Optional `room` column | whole number 1-4; anything else rejects the row |

### CSV format

- First line is a header with `signal_1` ... `signal_7` and optionally `room`, in any order. Missing, duplicate or unknown columns stop the run with one message listing every problem.
- Every data row must have the same number of cells as the header.
- Line numbers in messages are physical lines in the file (header = line 1).
- A bad row never stops the run: it is skipped and listed under "Rejected rows" with all of its problems. A blank line counts as a rejected row.
- **Statistics** (count, min, max, mean) use accepted rows only. **Missing counts** cover every row read, so you can see how much data was lost to blanks (rows with the wrong number of cells can't be mapped to columns, so they add 0).
- The report has no timestamps and includes the file's SHA-256, so the same input always gives byte-identical output.

## Layout

```
wifizone/
  config.py      constants: names, bounds, valid rooms
  parsing.py     text -> integers (no range knowledge)
  validation.py  count, range, header, row rules (uses parsing)
  ranking.py     strongest / weakest / order + tie rule
  csv_input.py   read file -> raw cells, file-level errors
  stats.py       per-signal count/min/max/mean (pure functions)
  pipeline.py    input -> validation -> stats, returns a Summary
  report.py      text and JSON output
  cli.py         argument handling, exit codes
fixtures/        one CSV per scenario (see below)
tests/           56 automated checks
reports/         sample outputs
docs/handover-log.md   fresh-environment test record
```

### Fixtures

| File | Covers |
|---|---|
| `valid.csv` | clean data with `room`; hand-checked means (-53, -63, ... -33) |
| `empty.csv`, `header_only.csv` | empty input; header without data |
| `bad_header.csv` | missing + duplicate + unexpected columns |
| `wrong_columns.csv` | rows with too few / too many cells |
| `missing_values.csv` | blank cells, one and several per row |
| `nonnumeric.csv` | `abc`, `-50.5`, `-4O` (letter O) |
| `out_of_range.csv` | `-121` and `1` rejected; `-120` and `0` accepted |
| `ties.csv` | tied strongest/weakest, all-equal, alternating |
| `rooms.csv` | invalid / non-numeric / missing room labels |
| `mixed.csv` | valid + every kind of bad row, one blank line |

## Troubleshooting

- `No module named wifizone` - run commands from the repo root, not from inside `wifizone/` or `tests/`.
- `rank` complains about a negative number - put it after `rank`; for a comma-separated string no quoting is needed.
