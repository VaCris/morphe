import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "scripts" / "morphe-alpha.mjs"


class AlphaInstallTests(unittest.TestCase):
    def install(self, project):
        return subprocess.run(["node", str(INSTALL), "install", "--project", str(project)],
                              capture_output=True, text=True, timeout=10)

    def test_install_and_query_from_another_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            result = self.install(project)
            self.assertEqual(result.returncode, 0, result.stderr)
            skill = project / ".agents/skills/morphe-alpha"
            self.assertTrue((skill / "SKILL.md").is_file())
            for source in ("context.py", "query.py", "references.jsonl", "visual-observations.jsonl",
                           "ART-DIRECTION.md", "SOURCES.md", "sources.jsonl", "source_router.py", "VISUAL-TAXONOMY.md"):
                self.assertEqual((skill / "atlas" / source).read_bytes(),
                                 (ROOT / "atlas" / source).read_bytes())
            self.assertEqual((skill / "SKILL.md").read_bytes(),
                             (ROOT / "experimental/morphe-alpha/SKILL.md").read_bytes())
            result = subprocess.run([sys.executable, str(skill / "atlas/context.py"),
                                     "--sector", "hospitality", "--page-type", "marketing-homepage",
                                     "--intent", "reserve"], cwd=project,
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual([s["reference_id"] for s in data["sources"]], ["REF-001", "REF-002"])
            self.assertEqual(sum(len(s["visual_observations"]) for s in data["sources"]), 4)
            result = subprocess.run([sys.executable, str(skill / "atlas/source_router.py"),
                                     "--sector", "software", "--page-type", "operations-dashboard",
                                     "--intent", "review-records", "--section", "dashboard",
                                     "--topic", "design-system", "--category", "ui-components"],
                                    cwd=project, capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["source_count"], 59)
            self.assertEqual(data["topics"]["design-system"]["sources"][0]["id"], "SRC-041")
            self.assertEqual(len(data["categories"]["ui-components"]["sources"]), 10)
            queue = data["research_queue"]
            self.assertEqual(queue["recommended_ids"][0], "SRC-041")
            self.assertEqual(len(queue["sources"]), len({r["id"] for r in queue["sources"]}))
            self.assertFalse((skill / ".git").exists())

    def test_existing_install_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / ".agents/skills/morphe-alpha"
            skill.mkdir(parents=True)
            existing = skill / "SKILL.md"
            existing.write_text("existing skill", encoding="utf-8")
            result = self.install(Path(tmp))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("EEXIST", result.stderr)
            self.assertEqual(existing.read_text(), "existing skill")
            self.assertEqual(list(skill.iterdir()), [existing])

    def test_symlinked_skill_parent_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            outside = Path(tmp) / "outside"
            project.mkdir()
            outside.mkdir()
            (project / ".agents").symlink_to(outside, target_is_directory=True)
            result = self.install(project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Not a regular directory", result.stderr)
            self.assertEqual(list(outside.iterdir()), [])

    def test_nonexistent_project_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "missing"
            result = self.install(project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("ENOENT", result.stderr)
            self.assertFalse(project.exists())

    def test_missing_project_argument_does_not_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(["node", str(INSTALL), "install"], cwd=tmp,
                                    capture_output=True, text=True, timeout=5)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Usage:", result.stderr)
            self.assertFalse((Path(tmp) / ".agents").exists())

    def test_rejects_unknown_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(["node", str(INSTALL), "install", "--project", tmp,
                                     "--force"], capture_output=True, text=True, timeout=5)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Usage:", result.stderr)
            self.assertFalse((Path(tmp) / ".agents").exists())
