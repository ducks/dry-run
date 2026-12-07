import importlib.util
from datetime import date
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("content", ROOT / "scripts/check-content.py")
content = importlib.util.module_from_spec(spec)
spec.loader.exec_module(content)

class ContentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ["content", "templates", "static"]:
            shutil.copytree(ROOT / name, self.root / name)
        shutil.copy(ROOT / "config.toml", self.root)
    def validate(self):
        return content.validate(self.root, date(2026, 12, 6))
    def fixture(self, number=3, date_value="2026-12-06", draft="false", extra="", body="PRIVATE_SENTINEL"):
        (self.root / f"content/tracks/{number:03}.md").write_text(f'+++\nweight = {number}\ntitle = "PRIVATE_SENTINEL"\ndate = {date_value}\ndraft = {draft}\n{extra}\n+++\n{body}\n')
    def build(self):
        result = subprocess.run(["zola", "build"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    def test_seed_metadata(self):
        self.assertEqual(self.validate(), 2)
    def test_duplicate_numbers(self):
        shutil.copy(self.root / "content/tracks/001.md", self.root / "content/tracks/duplicate.md")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.validate()
    def test_bad_number_and_date(self):
        self.fixture(number=0)
        with self.assertRaises(ValueError): self.validate()
        (self.root / "content/tracks/000.md").unlink()
        self.fixture(date_value='"not a date"')
        with self.assertRaises(ValueError): self.validate()
    def test_future_requires_draft(self):
        self.fixture(date_value="2026-12-07")
        with self.assertRaisesRegex(ValueError, "Future tracks"):
            self.validate()
    def test_draft_is_absent_from_every_generated_asset(self):
        self.fixture(date_value="2026-12-01", draft="true")
        self.validate()
        self.build()
        for path in (self.root / "public").rglob("*"):
            if path.is_file(): self.assertNotIn(b"PRIVATE_SENTINEL", path.read_bytes(), str(path))
        self.assertFalse((self.root / "public/tracks/003").exists())
    def test_unknown_volume(self):
        self.fixture(extra='[extra]\nvolume = "missing"')
        with self.assertRaisesRegex(ValueError, "unknown"):
            self.validate()
    def test_partial_volume_and_optional_title(self):
        (self.root / "content/volumes/one.md").write_text('+++\ntitle = "Volume One"\n[extra]\nrelease_date = "2026-12-24"\n+++\n')
        self.fixture(extra='[extra]\nvolume = "one"', body='A fixture paragraph.\n\n```console\n$ test\n```\n\n![Fixture image](/assets/favicon.svg)')
        p = self.root / "content/tracks/003.md"
        p.write_text(p.read_text().replace('title = "PRIVATE_SENTINEL"\n', ''))
        self.validate()
        self.build()
        page = (self.root / "public/tracks/003/index.html").read_text()
        self.assertIn("A fixture paragraph.", page)
        self.assertIn('alt="Fixture image"', page)
        listing = (self.root / "public/volumes/one/index.html").read_text()
        self.assertIn("003", listing)
        self.assertNotIn("A fixture paragraph.", listing)
    def test_stable_permalink_and_empty_body(self):
        self.fixture(extra='slug = "renamed"')
        with self.assertRaisesRegex(ValueError, "stable numbers"):
            self.validate()
        self.fixture(body="")
        with self.assertRaisesRegex(ValueError, "empty"):
            self.validate()

if __name__ == "__main__": unittest.main()
