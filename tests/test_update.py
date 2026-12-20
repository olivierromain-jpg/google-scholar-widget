import sys
import subprocess
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from update_scholar import normalize, save

# Valeurs uniquement synthétiques, isolées des données publiées.
class TestUpdate(unittest.TestCase):
    def test_normalize_save(self):
        raw = {"citations": 100, "h_index": 5, "i10_index": 3, "annual": {"2024": 30, "2023": 20}}
        result = normalize(raw)
        self.assertEqual(result["annual"][0]["year"], 2023)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "data.js"
            save(result, out)
            self.assertTrue(out.read_text().startswith("window.SCHOLAR_DATA = "))
    def test_failed_collection_preserves_previous_file(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "data.js"
            out.write_text("last valid snapshot")
            manual = Path(folder) / "bad.json"
            manual.write_text('{"citations": null}')
            proc = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "scripts" / "update_scholar.py"), "--manual", str(manual), "--output", str(out)], capture_output=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(out.read_text(), "last valid snapshot")

    def test_missing_and_invalid(self):
        for annual in ({}, {"2023": -1}, {"2023": 999}):
            with self.assertRaises(ValueError):
                normalize({"citations": 100, "h_index": 5, "i10_index": 3, "annual": annual})

if __name__ == "__main__":
    unittest.main()
