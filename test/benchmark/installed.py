"""Compare the installed personal plugin to the checkout and verify its actual CLI."""
from pathlib import Path
import json
import os
import subprocess
import sys

source = Path(__file__).resolve().parents[2] / "src/plugin/tubtrbe-plugin"
installed, provider = map(Path, sys.argv[1:])
if installed.resolve() == source.resolve():
    raise SystemExit("Select a separate installation")
files = [p for p in source.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
for file in files:
    if (installed / file.relative_to(source)).read_bytes() != file.read_bytes():
        raise SystemExit(f"Different file: {file.name}")
script = installed / "skills/portfolio-management/scripts/status.py"
output = subprocess.check_output(
    [sys.executable, "-B", str(script.resolve()), "--installed", str(provider.resolve())],
    cwd=installed, env=dict(os.environ, PYTHONUTF8="1"), encoding="utf-8")
rows = dict((row[0], row[1:]) for row in (s.split(" | ") for s in output.splitlines()))
records = json.loads((installed / "portfolio/skills.json").read_text(encoding="utf-8"))
for key, record in records.items():
    if not key.startswith("pstack:"):
        continue
    last = record["history"][-1]
    expected = "추천 가능" if last["state"] == "편입" else "추천 보류"
    if rows[key] != [last["state"], "파일 일치", expected]:
        raise SystemExit(f"Unexpected status for {key}")
    for entry in record["history"]:
        if "evidence" not in entry:
            continue
        path = (installed / entry["evidence"]).resolve()
        if not path.is_relative_to(installed.resolve()) or not path.read_text(encoding="utf-8").strip():
            raise SystemExit(f"Invalid evidence for {key}")
selector = installed / "skills/plugin-chain/scripts/select_skill.py"
for key, fields in rows.items():
    name, slug = key.split(":", 1)
    result = subprocess.run([sys.executable, "-B", str(selector), name, slug, str(provider)],
                            capture_output=True, env=dict(os.environ, PYTHONUTF8="1"))
    if fields[-1] == "추천 가능":
        original = (provider / "skills" / slug / "SKILL.md").read_text(encoding="utf-8")
        if result.returncode or result.stdout.decode("utf-8").replace("\r\n", "\n").strip() != original.strip():
            raise SystemExit(f"Selection mismatch: {key}")
    elif not result.returncode or result.stdout or "적용 보류" not in result.stderr.decode("utf-8"):
        raise SystemExit(f"Expected hold: {key}")
print(f"{len(files)} files verified / {len(rows)} selections verified")
print(output)
