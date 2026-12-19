import unittest
from public_scope import blocked

class PublicScope(unittest.TestCase):
    def test_shared(self):
        self.assertFalse(blocked("README.md", b"Generic UI feedback"))

    def test_private(self):
        for path in ("output/data.json", "test/Scene.cs", "test/song.WAV", ".agents/skills/local/SKILL.md", "test/raw.png"):
            self.assertTrue(blocked(path, b"example"))

    def test_disguised(self):
        for data in (b"\0", b"\xff", b"C:/Us"+b"ers/example/path", b"Unity"+b"Engine", b"test"+b"memo", b"version https://git-lfs.github.com/spec/v1"):
            self.assertTrue(blocked("README.md", data))
