"""Run the schedule-poll snippet as written, and check the one merge rule."""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
POLL = ROOT / "archive/schedule-poll-orchestrator-pattern/SKILL.md"  # retired, still readable
MULTI = ROOT / "plugins/overnight-multi-issue-implementation"
TRACKS = ["track_a", "track_b", "track_c", "track_d"]
STUBS = """
def run_consolidation_and_pr():
    print("CONSOLIDATE")
def schedule_self_at(minutes_from_now):
    print("RESCHEDULE", minutes_from_now)
"""


def snippet():
    blocks = re.findall(r"```python\n(.*?)```", POLL.read_text(encoding="utf-8"), re.S)
    found = [b for b in blocks if "orchestrator_poll_log" in b]
    if len(found) != 1:
        raise AssertionError(f"could not check: {len(found)} poll snippets found")
    return found[0]


class PollSnippet(unittest.TestCase):
    def poll(self, folder, status, times=1):
        state = pathlib.Path(folder, "state")
        state.mkdir(exist_ok=True)
        (state / "status.json").write_text(json.dumps(status))
        out = []
        for _ in range(times):
            run = subprocess.run([sys.executable, "-c", STUBS + snippet()], cwd=folder,
                                 capture_output=True, text=True, timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr)
            out.append(run.stdout.strip())
        log = (state / "orchestrator_poll_log.jsonl").read_text().splitlines()
        return out, [json.loads(line) for line in log], json.loads((state / "status.json").read_text())

    def test_each_poll_adds_a_line_to_the_log(self):
        with tempfile.TemporaryDirectory() as d:
            status = {"dispatch_epoch": time.time(), "track_a": {"phase": "running"}}
            out, log, _ = self.poll(d, status, times=3)
        self.assertEqual(out, ["RESCHEDULE 30"] * 3)
        self.assertEqual(len(log), 3)
        self.assertEqual(log[0]["phases"]["track_a"], "running")

    def test_all_tracks_finished_consolidates(self):
        with tempfile.TemporaryDirectory() as d:
            status = {"dispatch_epoch": time.time(), **{t: {"phase": "complete"} for t in TRACKS}}
            out, log, _ = self.poll(d, status)
        self.assertEqual(out, ["CONSOLIDATE"])
        self.assertEqual(len(log), 1)

    def test_ceiling_taps_out_a_track_that_never_wrote(self):
        with tempfile.TemporaryDirectory() as d:
            status = {"dispatch_epoch": time.time() - 15 * 3600, "track_a": {"phase": "complete"}}
            out, _, after = self.poll(d, status)
        self.assertEqual(out, ["CONSOLIDATE"])
        self.assertEqual([after[t]["phase"] for t in TRACKS], ["complete"] + ["tapped_out"] * 3)


class OneMergeRule(unittest.TestCase):
    RULE = "merges only what the user said it may merge at the start"

    def texts(self):
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        plugin = json.loads((MULTI / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        entry = next(p for p in marketplace["plugins"] if p["name"] == plugin["name"])
        return {"SKILL.md": (MULTI / "SKILL.md").read_text(encoding="utf-8"),
                "plugin.json": plugin["description"], "marketplace.json": entry["description"]}

    def test_the_rule_is_stated(self):
        flat = " ".join(self.texts()["SKILL.md"].replace("**", "").split())
        self.assertIn(self.RULE, flat)

    def test_nothing_promises_or_assumes_merging(self):
        for where, text in self.texts().items():
            flat = " ".join(text.split())
            for claim in ("ships them to merged", "Auto-merge is authorized", "own PR + auto-merge cycle"):
                self.assertNotIn(claim, flat, where)

    def test_trigger_phrases_stay(self):
        front = " ".join(self.texts()["SKILL.md"].split("---")[1].split())
        for phrase in ("implement these issues overnight", "autonomously", "wake up to merged PRs",
                       "two-PR overnight plan", "triage this backlog first", "some of these might be stale",
                       "apply the owner's rulings"):
            self.assertIn(phrase, front)


if __name__ == "__main__":
    unittest.main()
