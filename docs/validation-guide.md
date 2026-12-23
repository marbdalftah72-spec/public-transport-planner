# Validation Guide

This guide complements the README and existing documentation for **Public Transport Planner** (journey planning, schedules, fares, alerts and accessibility). It records checks that keep changes safe and test scenarios worth adding next.

## Validation checklist

- Test journeys crossing midnight and services running only on specific weekdays.
- Verify transfers respect minimum connection time; impossible transfers must not be offered.
- Check fares at zone boundaries and accessibility filtering for step-free access.

## Suggested test additions

- Add a golden journey test on a small synthetic network.
- Test a cancelled first leg and assert the planner finds the next alternative.

## Running the existing tests

From the repository root, run the project's documented test command. For `unittest`-style suites:

```bash
python -m unittest discover -s tests -v
```

If `pytest` is available, `python -m pytest -q` runs the same suite. A change is ready when the full suite passes and new behaviour ships with a test that fails without the change.

## Contribution notes

- Keep examples synthetic and self-contained; do not commit real personal data, credentials or private documents.
- Prefer small, focused commits stating the behaviour changed.
- Update README/API documentation in the same change whenever public behaviour changes.
