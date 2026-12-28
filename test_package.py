"""Verify the importable package without a disc."""
from pathlib import Path
import re
import json
import sys
import unittest
import zipfile
import patch

archive = Path(sys.argv.pop(1)) if len(sys.argv) > 1 else Path(__file__).parent / "dist/UnlockAll.zip"

class Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        z = zipfile.ZipFile(archive)
        cls.addClassCleanup(z.close)
        cls.files = z.namelist()
        cls.info, cls.save, cls.shop = [
            z.read("data/goal_src/jakx/" + f).decode() for f in patch.HASHES]
        cls.unlock = cls.info.split("(defun jakx-unlock-all!")[1].split("(defmethod reset")[0]

    def test_layout(self):
        self.assertTrue({"gk.exe", "goalc.exe", "extractor.exe", "data/goal_src/jakx/game.gp",
                         "LICENSE-FFmpeg", "LICENSE-OpenGOAL"}.issubset(self.files))
        for name in self.files:
            self.assertFalse(name.startswith(("data/iso_data/", "data/out/", "data/decompiler_out/")))
            self.assertFalse(Path(name).is_absolute() or ".." in Path(name).parts)
            self.assertNotIn(Path(name).suffix.lower(), {".iso", ".dgo", ".cgo", ".vag", ".log", ".sav"})

    def test_launcher(self):
        source = json.loads(Path(__file__).with_name("mods.json").read_text())
        mod = source["mods"]["unlock-all"]
        self.assertIn("jakx", mod["supportedGames"])
        version = mod["versions"][0]
        self.assertIn("jakx", version["supportedGames"])
        self.assertTrue(version["assets"]["windows"].endswith("/UnlockAll.zip"))

    def test_hooks(self):
        self.assertIn("(('game 'boot 'new-game) (jakx-unlock-all! this))", self.info)
        self.assertIn("(jakx-unlock-all! this)\n  (label cfg-203)", self.save)
        for x in ("driver-unlock", "cif0", "tuning turbo", "car-part-info-arrays", "tli0",
                  "game-task-medal gold", "grand-prix i trophy", "m2v-info", "purchase-secrets"):
            self.assertIn(x, self.unlock)

    def test_shop(self):
        names = set(re.findall(r":price #x[0-9a-f]+\s+:secret \(game-secrets ([\w-]+)\)", self.shop))
        self.assertEqual(len(names), 38)
        self.assertEqual(names, set(re.search(r"\(game-secrets ([^)]+)\)", self.unlock)[1].split()))
        self.assertNotIn("(-> info secrets)", self.unlock)

if __name__ == "__main__":
    unittest.main()
