"""Exercise synthetic providers only. No calls to external plugins."""
from pathlib import Path
from tempfile import TemporaryDirectory
import copy
import runpy
import unittest

api = runpy.run_path(str(Path(__file__).resolve().parents[1] /
    "src/plugin/tubtrbe-plugin/skills/portfolio-management/scripts/status.py"))


class Portfolio(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root / "skills/demo/SKILL.md"
        self.file.parent.mkdir(parents=True)
        self.file.write_bytes(b"fixture")
        manifest = self.root / "plugin.json"
        manifest.write_bytes(b'{"version":"1"}')
        sha = api["digest"](self.file)
        self.provider = dict(name="sample", version="1", manifest=api["digest"](manifest),
                             skills={"demo": dict(sha256=sha)})
        (self.root / "LICENSE").write_text("fixture MIT")
        self.provider.update(source="fixture", license="MIT", license_review=dict(
            scope="local-instructions", decision="approved", terms="LICENSE",
            obligations="keep notice", files=api["licenses"]["inventory"](self.root)))
        self.last = dict(state="편입", reason="fixture", version="1", sha256=sha,
                         manifest=self.provider["manifest"], baseline="a", observed="b",
                         evidence="rule/selection.md", checks=dict.fromkeys(api["CHECKS"], "reviewed"))
        self.trial = dict(copy.deepcopy(self.last), state="시험", reason="test")
        self.trial["license_fingerprint"] = api["licenses"]["fingerprint"](self.provider)
        self.history = [self.trial, self.last]

    def result(self, present=True):
        rows = api["inspect"](self.provider, {"sample:demo": dict(history=self.history)},
                              self.root if present else None)
        _, state, _, eligible = next(rows)
        return state, eligible

    def test_verified(self):
        self.assertEqual(self.result(), ("편입", True))

    def test_unselected(self):
        self.assertFalse(self.result(False)[1])

    def test_other_states(self):
        for state in ("후보", "시험", "제외", "재검토"):
            self.last["state"] = state
            self.assertEqual(self.result(), (state, False))

    def test_no_comparison(self):
        self.last.pop("baseline")
        self.assertEqual(self.result(), ("재검토", False))

    def test_unknown_permissions(self):
        self.last["checks"]["permissions"] = "미확인"
        self.assertFalse(self.result()[1])

    def test_version_change(self):
        (self.root / "plugin.json").write_bytes(b'{"version":"2"}')
        self.assertEqual(self.result(), ("재검토", False))

    def test_new_hook(self):
        (self.root / "hooks").mkdir()
        (self.root / "hooks/hooks.json").touch()
        self.assertFalse(self.result()[1])

    def test_instruction_drift(self):
        self.file.write_bytes(b"different")
        self.assertEqual(self.result(), ("재검토", False))

    def test_trial_required(self):
        self.history.pop(0)
        self.assertFalse(self.result()[1])

    def test_trial_identity(self):
        for key in ("version", "manifest", "sha256"):
            with self.subTest(key=key):
                original = self.history[0][key]
                self.history[0][key] = "stale"
                self.assertEqual(self.result(), ("재검토", False))
                self.history[0][key] = original

    def test_revoked_trial(self):
        self.history.insert(1, dict(state="제외", reason="withdrawn"))
        self.assertEqual(self.result(), ("재검토", False))

    def test_evidence_must_ship(self):
        for path in ("rule/missing.md", "../../../README.md", "test/benchmark/README.md",
                     str(self.file.resolve())):
            with self.subTest(path=path):
                self.last["evidence"] = path
                self.assertEqual(self.result(), ("재검토", False))

    def test_compact_decision(self):
        self.history[-1] = dict(state="편입", reason="accepted")
        self.assertEqual(self.result(), ("편입", True))
        self.trial.pop("observed")
        self.assertEqual(self.result(), ("재검토", False))

    def test_original_trial_must_be_valid_even_with_valid_copy(self):
        for key, value, label in (("observed", "미측정", "시험 결과"),
                                  ("evidence", "missing.md", "근거 문서"),
                                  ("permissions", "미확인", "권한"),
                                  ("baseline", "different", "기존 결과")):
            with self.subTest(key=key):
                trial = copy.deepcopy(self.trial)
                (trial["checks"] if key == "permissions" else trial)[key] = value
                rows = api["inspect"](self.provider, {"sample:demo": dict(history=[trial, self.last])}, self.root)
                _, state, message, eligible = next(rows)
                self.assertEqual((state, eligible), ("재검토", False))
                self.assertIn(label, message)

    def test_compact_permissions(self):
        self.history[-1] = dict(state="편입", reason="accepted")
        for key in api["CHECKS"]:
            with self.subTest(key=key):
                self.trial["checks"][key] = "미확인"
                self.assertFalse(self.result()[1])
                self.trial["checks"][key] = "reviewed"

    def test_license_drift(self):
        for name in ("LICENSE", "assets/NOTICE.txt", "data/LICENSE.md", "art.png.license",
                     "LICENSES/CC-BY-4.0.txt", "package.json"):
            with self.subTest(name=name):
                path = self.root / name
                path.parent.mkdir(exist_ok=True)
                path.write_text("Non-commercial use only")
                self.assertEqual(self.result(), ("재검토", False))
                path.unlink()
                (self.root / "LICENSE").write_text("fixture MIT")
        (self.root / "LICENSE").unlink()
        self.assertFalse(self.result()[1])

    def test_replacing_inventory_does_not_reapprove(self):
        (self.root / "LICENSE").write_text("new terms")
        self.provider["license_review"]["files"] = api["licenses"]["inventory"](self.root)
        self.assertFalse(self.result()[1])
        self.assertEqual(self.result(False)[0], "재검토")

    def test_unapproved_scope(self):
        self.provider["license_review"]["decision"] = "pending"
        self.trial["license_fingerprint"] = api["licenses"]["fingerprint"](self.provider)
        self.assertFalse(self.result()[1])

    def test_missing_review(self):
        del self.provider["license_review"]
        self.assertEqual(self.result(), ("재검토", False))
