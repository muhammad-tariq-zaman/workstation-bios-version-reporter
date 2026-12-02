import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from main import report

def bios(workstation, manufacturer, version, bios_date, model="OptiPlex 7090"):
    return {"workstation": workstation, "manufacturer": manufacturer,
            "model": model, "bios_version": version, "bios_date": bios_date}

def minimum(manufacturer, version):
    return {"manufacturer": manufacturer, "min_version": version}

class TestBiosVersionReporter(unittest.TestCase):
    def test_outdated(self):
        r, _ = report([bios("WS-01", "Dell", "1.14.0", "2023-05-10")],
                      [minimum("Dell", "1.20.0")])
        self.assertEqual(r[0][2], "OUTDATED")
        self.assertIn("minimum is 1.20.0", r[0][3])

    def test_ok(self):
        r, _ = report([bios("WS-02", "Dell", "1.22.1", "2025-02-15")],
                      [minimum("Dell", "1.20.0")])
        self.assertEqual(r[0][2], "OK")

    def test_exactly_minimum_is_ok(self):
        r, _ = report([bios("WS-02", "Dell", "1.20.0", "2025-02-15")],
                      [minimum("Dell", "1.20.0")])
        self.assertEqual(r[0][2], "OK")

    def test_version_1_9_is_older_than_1_20(self):
        r, _ = report([bios("WS-01", "Dell", "1.9.0", "2023-05-10")],
                      [minimum("Dell", "1.20.0")])
        self.assertEqual(r[0][2], "OUTDATED")

    def test_unknown_manufacturer(self):
        r, _ = report([bios("WS-05", "Lenovo", "1.05", "2021-06-30")],
                      [minimum("Dell", "1.20.0")])
        self.assertEqual(r[0][2], "UNKNOWN")
        self.assertIn("no minimum on file", r[0][3])

    def test_oldest_outdated_first(self):
        r, _ = report([bios("WS-01", "Dell", "1.14.0", "2023-05-10"),
                       bios("WS-03", "HP", "2.15.0", "2022-11-20")],
                      [minimum("Dell", "1.20.0"), minimum("HP", "2.18.0")])
        self.assertEqual(r[0][0], "WS-03")

    def test_unparseable_version_is_skipped(self):
        r, skipped = report([bios("WS-06", "Dell", "not-a-version", "2024-01-01"),
                             bios("WS-02", "Dell", "1.22.1", "2025-02-15")],
                            [minimum("Dell", "1.20.0")])
        self.assertEqual((len(r), skipped), (1, 1))

    def test_bad_minimum_is_skipped(self):
        r, skipped = report([bios("WS-05", "Lenovo", "1.05", "2021-06-30")],
                            [minimum("Lenovo", "soon")])
        self.assertEqual((r[0][2], skipped), ("UNKNOWN", 1))

    def test_empty_input(self):
        self.assertEqual(report([], []), ([], 0))
