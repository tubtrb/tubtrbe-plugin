"""Inspect staged files or every new commit, without printing private content."""
import re
import subprocess as sp
import sys
import unicodedata
from pathlib import Path

BASE = "fc070a72bbace7ea268d25f152f2cb299d3252d6"
ROOT = Path.cwd()
TEXT = {".md", ".json", ".py", ".cjs", ".mjs", ".html"}
SPECIAL = {"LICENSE", ".gitignore", ".gitattributes", ".githooks/pre-commit",
           ".githooks/pre-push", ".github/workflows/public-scope.yml"}
PRIVATE = re.compile(
    r"(?i)(?:[a-z]:[\\/]users[\\/]|/ho[m]e/|/use[r]s/|"
    r"che[f][\s._&/-]*(?:and[\s._-]*)?boss|test[m]emo|unity[e]ngine|streaming[a]ssets|"
    r"tubtrb/ga[m]emaker|[조]리|[요]리|[셰]프|[채]보|[배]식|[식]당|[주]방|[대]파|[꼬]치|[드]레싱|[주]문표|"
    r"-----BEGIN [A-Z ]*PRIVATE KE[Y]-----|github_pa[t]_|gh[pousr]_[a-z0-9]{30,})"
)

def git(*args):
    return sp.check_output(["git", *args], cwd=ROOT)

def blocked(path, data):
    if path not in SPECIAL and not (
        path.startswith(("src/plugin/tubtrbe-plugin/", "spec/", "test/", ".agents/plugins/"))
        and (Path(path).suffix.lower() in TEXT or Path(path).name == "LICENSE")
        or path in {"AGENTS.md", "README.md"}):
        return True
    if len(data) > 1024 * 1024 or b"\0" in data:
        return True
    try:
        text = unicodedata.normalize("NFKC", path + "\n" + data.decode("utf8"))
    except UnicodeError:
        return True
    return bool(PRIVATE.search(text) or re.search(r"(?m)^version https://git-lfs[.]github", text))

def scan(tree=None, seen=None):
    records = git("ls-tree", "-rz", tree) if tree else git("ls-files", "-sz")
    with sp.Popen(["git", "cat-file", "--batch"], stdin=sp.PIPE, stdout=sp.PIPE) as proc:
        for i, line in enumerate(records.split(b"\0"), 1):
            if not line:
                continue
            header, raw = line.split(b"\t", 1)
            mode, oid = header.split()[:2] if not tree else header.split()[::2]
            if mode not in (b"100644", b"100755"):
                raise SystemExit("Links and submodules are not public inputs")
            if seen is not None:
                if line in seen:
                    continue
                seen.add(line)
            proc.stdin.write(oid + b"\n")
            proc.stdin.flush()
            _, kind, size = proc.stdout.readline().split()
            if kind != b"blob" or int(size) > 1024 * 1024 or blocked(raw.decode(), proc.stdout.read(int(size))):
                proc.kill()
                raise SystemExit("Public scope blocked. Review local file #" + str(i))
            if proc.stdout.read(1) != b"\n":
                raise SystemExit("Incomplete object")
        proc.stdin.close()

def check_tip(tip):
    commit = git("rev-parse", "--verify", tip+"^{commit}").decode().strip()
    sp.run(["git", "merge-base", "--is-ancestor", BASE, commit], check=True)
    seen = set()
    scan(commit, seen)
    for rev in git("rev-list", commit, "^"+BASE).decode().splitlines():
        if rev != commit:
            scan(rev, seen)
        if PRIVATE.search(git("show", "-s", "--format=%B", rev).decode("utf8")):
            raise SystemExit("Public scope blocked commit message")

if __name__ == "__main__":
    if sys.argv[1:] == ["--push"]:
        for line in sys.stdin:
            local, oid, remote, old = line.split()
            if oid.strip("0"):
                if PRIVATE.search(remote) or not remote.startswith(("refs/heads/", "refs/tags/")):
                    raise SystemExit("Review destination ref")
                if git("cat-file","-t",oid).strip()==b"tag" and PRIVATE.search(git("cat-file","tag",oid).decode()):
                    raise SystemExit("Review tag")
                check_tip(oid)
    elif len(sys.argv) == 2:
        check_tip(sys.argv[1])
    else:
        scan()
    print("Public scope OK")
