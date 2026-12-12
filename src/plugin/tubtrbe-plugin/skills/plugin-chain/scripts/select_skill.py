"""Resolve an agent-selected role against the approved local installation."""
import argparse
from pathlib import Path
import runpy
import hashlib

ROOT = Path(__file__).resolve().parents[3]
api = runpy.run_path(str(ROOT / "skills/portfolio-management/scripts/status.py"))


def select(provider, slug, installed):
    registry = api["load"](ROOT / "provider" / (provider + ".json"))
    records = api["load"](ROOT / "portfolio/skills.json")
    key = provider + ":" + slug
    for name, state, reason, eligible in api["inspect"](registry, records, installed):
        if name != key:
            continue
        if not eligible:
            raise SystemExit(f"{name} 적용 보류 · {state} · {reason}")
        path = (installed / "skills" / slug / "SKILL.md").resolve()
        if not path.is_relative_to(installed.resolve()):
            raise SystemExit("설치 경로 밖의 지침입니다")
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != registry["skills"][slug]["sha256"]:
            raise SystemExit("검사 중 지침이 변경되었습니다")
        return content.decode("utf-8").replace("\r\n", "\n")
    raise SystemExit("등록되지 않은 스킬입니다")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("provider", choices=[p.stem for p in (ROOT / "provider").glob("*.json")])
    parser.add_argument("slug")
    parser.add_argument("installed", type=Path)
    args = parser.parse_args()
    print(select(args.provider, args.slug, args.installed))
