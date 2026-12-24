"""The structure validator accepts a plugin that lives in another repo and checks the renames map."""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
VALIDATOR = ROOT / ".github/scripts/validate_plugins.py"
EXTERNAL = {"name": "elsewhere", "source": {"source": "git-subdir", "url": "https://example.com/elsewhere.git",
                                           "path": "plugins/elsewhere"}}


class Validator(unittest.TestCase):
    def check(self, change=lambda d: None, folder=None):
        with tempfile.TemporaryDirectory() as d:
            repo = pathlib.Path(d, "repo")
            for part in (".claude-plugin", "plugins", ".github", "VERSION"):
                src = ROOT / part
                if src.is_dir():
                    shutil.copytree(src, repo / part)
                else:
                    shutil.copy(src, repo / part)
            if folder:
                (repo / "plugins" / folder).mkdir()
            path = repo / ".claude-plugin/marketplace.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            change(data)
            path.write_text(json.dumps(data), encoding="utf-8")
            return subprocess.run([sys.executable, str(repo / ".github/scripts/validate_plugins.py")],
                                  capture_output=True, text=True, timeout=30)

    def refuses(self, words, *args, **kwargs):
        run = self.check(*args, **kwargs)
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn(words, run.stdout)

    def add(self, **extra):
        return lambda d: d["plugins"].append({**json.loads(json.dumps(EXTERNAL)), **extra})

    def test_the_repo_as_it_is_passes(self):
        run = self.check()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_a_plugin_from_another_repo_passes(self):
        run = self.check(self.add())
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_an_external_entry_must_not_pin_a_version(self):
        self.refuses("remove `version`", self.add(version="1.0.0"))

    def test_an_external_entry_needs_url_and_path(self):
        self.refuses("source is missing `path`", self.add(source={"source": "git-subdir", "url": "https://example.com/x.git"}))

    def test_no_local_copy_of_an_external_plugin(self):
        self.refuses("is a copy of a plugin", self.add(), folder="elsewhere")

    def test_a_rename_must_lead_somewhere(self):
        self.refuses("renames `old`", lambda d: d.setdefault("renames", {}).update(old="nowhere"))

    def test_a_renamed_name_must_not_still_be_listed(self):
        self.refuses("still listed", lambda d: d.setdefault("renames", {}).update(
            {"overnight-multi-issue-implementation": None}))


if __name__ == "__main__":
    unittest.main()
