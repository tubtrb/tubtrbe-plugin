import runpy
import unittest
from pathlib import Path

api = runpy.run_path(str(Path(__file__).resolve().parents[1] /
    "src/plugin/tubtrbe-plugin/skills/language-router/scripts/route.py"))


class LanguageRouter(unittest.TestCase):
    def test_mixed_targets(self):
        result = api["route"]("diagnose", ["save.py", "Save.cs", "file.PY"])
        self.assertEqual(list(result["checks"]), ["Python", "C#"])
        self.assertTrue(result["skill"].endswith("fix-root-causes"))

    def test_changed_intent(self):
        result = api["route"]("prevent", ["game.yyp"])
        self.assertIn("GML", result["checks"])
        self.assertTrue(result["skill"].endswith("encode-lessons-in-structure"))

    def test_unknown(self):
        result = api["route"]("simplify", ["package.json"])
        self.assertEqual(list(result["checks"]), ["공통"])
        self.assertTrue(result["skill"].endswith("subtract-before-you-add"))


    def test_missing_role_and_user_evaluation_use_finder(self):
        for role in ("discover", "user-evaluation", "unmapped"):
            with self.subTest(role=role):
                plan = api["route"](role, [])
                self.assertEqual(plan["skill"], "tubtrbe-plugin:plugin-finder")
                self.assertNotIn("fallback", plan)

    def test_external_roles_have_a_finder(self):
        for role in api["ROLES"]:
            self.assertEqual(api["route"](role, [])["fallback"], "tubtrbe-plugin:plugin-finder")

    def test_every_local_role_has_instructions(self):
        skills = Path(__file__).resolve().parents[1] / "src/plugin/tubtrbe-plugin/skills"
        for role in api["LOCAL"]:
            plan = api["route"](role, [])
            name = plan["skill"].split(":")[1]
            self.assertTrue((skills / name / "SKILL.md").is_file())
            self.assertNotIn("fallback", plan)


    def test_resolve_without_external_provider(self):
        plan = api["resolve"]("diagnose", ["a.cs"])
        self.assertIn("fix-root-causes", plan["blocked"])
        self.assertIn("name: plugin-finder", plan["instructions"])

    def test_resolve_local_and_unmapped(self):
        for role, name in [("review", "review-result"), ("new-role", "plugin-finder"),
                           ("user-evaluation", "plugin-finder")]:
            plan = api["resolve"](role, [])
            self.assertIn("name: " + name, plan["instructions"])
            self.assertNotIn("blocked", plan)


    def test_visual_review_fallback(self):
        plan = api["resolve"]("visual-review", ["page.html"], Path(__file__).parent)
        self.assertIn("critiquing-visual-design", plan["blocked"])
        self.assertEqual(plan["skill"], "tubtrbe-plugin:plugin-finder")

    def test_automatic_presentation(self):
        for role in ("flow", "branch", "state", "dependency"):
            plan = api["resolve"](role, [])
            self.assertEqual(plan["presentation"], "diagram")
            self.assertIn("name: visual-communication", plan["instructions"])
        self.assertEqual(api["route"]("fact", [])["presentation"], "text")
        self.assertEqual(api["route"]("comparison", [])["presentation"], "table")

    def test_text_request_wins(self):
        plan = api["resolve"]("branch", [], presentation="text")
        self.assertEqual(plan["presentation"], "text")
        self.assertNotIn("presentation_instructions", plan)
        self.assertNotIn("name: visual-communication", plan["instructions"])

    def test_keep_domain_role(self):
        plan = api["resolve"]("review", ["app.py"], presentation="diagram")
        self.assertEqual(plan["skill"], "tubtrbe-plugin:review-result")
        self.assertIn("name: visual-communication", plan["presentation_instructions"])

    def test_unverified_drawing_provider(self):
        plan = api["resolve"]("draw", [], installed=Path(__file__).parent)
        self.assertEqual(plan["blocked"], "draw-diagram:draw-diagram")
        self.assertNotIn("references", plan)

    def test_unverified_game_ui_provider(self):
        plan = api["resolve"]("game-ui", ["Counter.cs"], installed=Path(__file__).parent)
        self.assertEqual(plan["blocked"], "game-ui-ux:game-ui-ux")
        self.assertNotIn("references", plan)
