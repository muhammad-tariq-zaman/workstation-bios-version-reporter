# workstation-bios-version-reporter

Report workstation BIOS versions against a minimum: bios.csv lists workstation, manufacturer, model, bios_version and bios_date (YYYY-MM-DD); minimums.csv lists manufacturer and min_version — versions are compared as dotted numbers (1.9.0 is older than 1.20.0) — OUTDATED when the BIOS version is below the minimum for its manufacturer, UNKNOWN when no minimum is on file for the manufacturer, OK when the BIOS version meets or beats the minimum — OUTDATED first (oldest BIOS date first), then UNKNOWN, then OK. Rows with an unparseable bios_version or bios_date are reported as skipped, not silently dropped.

Sample input is included (sample-bios.csv with six workstations (one invalid row) and sample-minimums.csv with two manufacturers).

## How to run

```sh
python3 main.py sample-bios.csv sample-minimums.csv
```

## Example output

```
WS-03: OUTDATED - HP ProDesk 400 BIOS 2.15.0 (2022-11-20), minimum is 2.18.0
WS-01: OUTDATED - Dell OptiPlex 7090 BIOS 1.14.0 (2023-05-10), minimum is 1.20.0
WS-05: UNKNOWN - Lenovo ThinkCentre M70 BIOS 1.05 (2021-06-30), no minimum on file
WS-04: OK - HP ProDesk 400 BIOS 2.20.3 (2024-08-01), meets minimum 2.18.0
WS-02: OK - Dell OptiPlex 7090 BIOS 1.22.1 (2025-02-15), meets minimum 1.20.0
2 outdated, 1 unknown, 2 ok out of 5 workstation(s).
Skipped 1 invalid row(s).
```

Standard library only. Run the tests with `python3 -m unittest discover`.
