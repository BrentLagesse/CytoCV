import tempfile
import unittest
from pathlib import Path

import verify_runtime as runtime


class RuntimeTests(unittest.TestCase):
    def test_distinctive_names_normalize(self):
        pinned = {"example-lib": "1.0"}
        for alias in ("Example_Lib", "example.lib", "example-lib"):
            self.assertEqual(list(runtime.discrepancies(pinned, [(alias, "1.0")])), [])

    def test_inventory_drift(self):
        pinned = {"app": "2", "absent": "1"}
        installed = [("app", "1"), ("App", "1"), ("extra", "2")]
        failures = list(runtime.discrepancies(pinned, installed))
        self.assertEqual(len(failures), 4)
        for name in ("app", "absent", "extra", "Multiple distributions"):
            self.assertTrue(any(name in message for message in failures))

    def test_reject_ambiguous_and_nonversioned_entries(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "requirements.txt"
            for raw in ("", "a>=1", "a==1\nA==2", "package @ file:///tmp/package"):
                path.write_text(raw)
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    runtime.read_pins(path)
