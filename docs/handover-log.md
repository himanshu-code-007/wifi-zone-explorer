# Fresh-environment handover log (Task 1 sign-off)

Rule: the tester uses ONLY the README. The author does not help. Record every point of friction, even small ones.

| # | Tester | Date | OS / Python | README step | What went wrong | Fix (commit / PR) | Re-tested by |
|---|--------|------|-------------|-------------|-----------------|-------------------|--------------|
| 1 |        |      |             |             |                 |                   |              |

## Sign-off checklist

- [ ] Fresh clone + new virtual environment
- [ ] `python -m pytest` passes (56 tests)
- [ ] `python -m wifizone rank ...` works for one valid and one malformed example
- [ ] `python -m wifizone report fixtures/mixed.csv` output matches `reports/sample_report.txt` (SHA-256 line included)
- [ ] At least one failure point above was fixed and re-tested
