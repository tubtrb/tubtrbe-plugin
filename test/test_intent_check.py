"""Check the common intent step independently of task selection."""
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

package = Path(__file__).resolve().parents[1] / "src/plugin/tubtrbe-plugin"
router = runpy.run_path(str(package / "skills/language-router/scripts/route.py"))


class IntentCheck(unittest.TestCase):
    def test_all_roles_keep_their_primary_task(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(Path, "home", return_value=Path(tmp)):
            for role in [*router["LOCAL"], *router["ROLES"], "other"]:
                with self.subTest(role=role):
                    result = router["resolve"](role, [])
                    check = result["intent_check"]
                    self.assertEqual(check["skill"], "andrej-karpathy-skills:karpathy-guidelines")
                    self.assertIn("blocked", check)
                    self.assertNotIn("instructions", check)
                    self.assertIn("instructions", result)
                    if role in router["LOCAL"]:
                        self.assertEqual(result["skill"], router["route"](role, [])["skill"])

    def test_verified_instruction_is_separate(self):
        with patch.dict(router["resolve"].__globals__, {"intent_check": lambda: {"instructions": "guard"}}):
            for role in ("conversation", "scope", "review"):
                plan = router["resolve"](role, [])
                self.assertEqual(plan["intent_check"]["instructions"], "guard")
                self.assertNotEqual(plan["instructions"], "guard")
