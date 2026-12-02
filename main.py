"""Report workstation BIOS versions against a minimum.

Usage: python3 main.py bios.csv minimums.csv
bios.csv columns: workstation,manufacturer,model,bios_version,
bios_date (YYYY-MM-DD). minimums.csv columns: manufacturer,
min_version. Versions are compared as dotted numbers
(1.9.0 is older than 1.20.0). Verdicts:
- OUTDATED: the BIOS version is below the minimum for its
  manufacturer.
- UNKNOWN: no minimum is on file for the manufacturer, so
  the version cannot be judged.
- OK: the BIOS version meets or beats the minimum.
OUTDATED first (oldest BIOS date first), then UNKNOWN, then
OK. Rows with an unparseable bios_version or bios_date are
reported as skipped, not silently dropped.
"""
import argparse, csv, sys
from datetime import date

VERDICT_ORDER = {"OUTDATED": 0, "UNKNOWN": 1, "OK": 2}

def _parse_version(text):
    parts = text.strip().split(".")
    if not parts or any(not p.isdigit() for p in parts):
        raise ValueError("not a dotted version")
    return tuple(int(p) for p in parts)

def _compare(a, b):
    width = max(len(a), len(b))
    a = a + (0,) * (width - len(a))
    b = b + (0,) * (width - len(b))
    return (a > b) - (a < b)

def report(bios_rows, minimum_rows):
    minimums = {}
    skipped = 0
    for row in minimum_rows:
        try:
            manufacturer = row["manufacturer"].strip()
            minimum = _parse_version(row["min_version"])
            if not manufacturer:
                raise ValueError("missing manufacturer")
        except (KeyError, AttributeError, ValueError, TypeError):
            skipped += 1
            continue
        minimums[manufacturer] = minimum
    out = []
    for row in bios_rows:
        try:
            workstation = row["workstation"].strip()
            manufacturer = row["manufacturer"].strip()
            model = row["model"].strip()
            version = _parse_version(row["bios_version"])
            bios_date = date.fromisoformat(row["bios_date"].strip())
            if not workstation or not manufacturer or not model:
                raise ValueError("missing value")
        except (KeyError, AttributeError, ValueError, TypeError):
            skipped += 1
            continue
        version_text = row["bios_version"].strip()
        if manufacturer not in minimums:
            verdict = "UNKNOWN"
            detail = (f"{manufacturer} {model} BIOS {version_text} "
                      f"({bios_date}), no minimum on file")
        elif _compare(version, minimums[manufacturer]) < 0:
            verdict = "OUTDATED"
            detail = (f"{manufacturer} {model} BIOS {version_text} "
                      f"({bios_date}), minimum is "
                      f"{'.'.join(str(p) for p in minimums[manufacturer])}")
        else:
            verdict = "OK"
            detail = (f"{manufacturer} {model} BIOS {version_text} "
                      f"({bios_date}), meets minimum "
                      f"{'.'.join(str(p) for p in minimums[manufacturer])}")
        out.append((workstation, bios_date, verdict, detail))
    out.sort(key=lambda r: (VERDICT_ORDER[r[2]], r[1], r[0]))
    return out, skipped

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bios")
    parser.add_argument("minimums")
    args = parser.parse_args(argv)
    with open(args.bios, newline="", encoding="utf-8") as f:
        bios_rows = list(csv.DictReader(f))
    with open(args.minimums, newline="", encoding="utf-8") as f:
        minimum_rows = list(csv.DictReader(f))
    results, skipped = report(bios_rows, minimum_rows)
    for workstation, _, verdict, detail in results:
        print(f"{workstation}: {verdict} - {detail}")
    counts = {v: sum(1 for *_, verdict, _ in results if verdict == v)
              for v in VERDICT_ORDER}
    print(f"{counts['OUTDATED']} outdated, {counts['UNKNOWN']} unknown, "
          f"{counts['OK']} ok out of {len(results)} workstation(s).")
    if skipped:
        print(f"Skipped {skipped} invalid row(s).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
