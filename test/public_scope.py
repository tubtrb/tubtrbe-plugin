"""Check the Git index before publishing. No private samples in tests."""
import re, subprocess as sp
from pathlib import Path
root = Path(__file__).resolve().parents[1]
def git(*args):
    return sp.check_output(["git", *args], cwd=root)
def blocked(path, data):
    return (path.lower().endswith((".unity", ".cs", ".prefab", ".asset", ".meta", ".fbx", ".blend", ".wav", ".mp3", ".ogg", ".mp4", ".psd", ".png", ".jpg"))
            or path.lower().startswith(("engine/", "output/", "workflow/", ".agents/skills/"))
            or b"\x00" in data or re.search(rb"(?i)(?:[a-z]:[\\/]users[\\/]|/ho[m]e/)[^/\\\s]+[\\/]", data))
if __name__ == "__main__":
    bad = []
    for raw in git("ls-files", "-z").split(b"\0"):
        if raw:
            path = raw.decode()
            if blocked(path, git("show", ":" + path)):
                bad.append(path)
    if bad:
        raise SystemExit("Review staged private files: " + repr(bad))
    print("Public file scope OK. Review prose manually.")
