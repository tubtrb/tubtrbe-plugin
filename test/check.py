"""Check local routes. Optionally verify identifiers against a pstack installation."""
import argparse
import json
import re
import runpy
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def read(path):
    return path.read_text(encoding="utf-8")


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def sync_agents(records, update=False, path=root / "AGENTS.md"):
    text = read(path)
    start, end = "<!-- portfolio:start -->", "<!-- portfolio:end -->"
    require(text.count(start) == text.count(end) == 1 and text.index(start) < text.index(end),
            "Check AGENTS.md portfolio boundaries")
    lines = [f"- `${key}`" for key, record in records.items()
             if record["history"][-1]["state"] == "편입"]
    expected = "\n".join([start, *lines, end])
    current = text[text.index(start):text.index(end) + len(end)]
    if update and current != expected:
        path.write_text(text.replace(current, expected), encoding="utf-8")
    else:
        require(current == expected, "AGENTS.md portfolio changed. Run python test/check.py --sync-agents")


def check(provider=None, update=False, project=None):
    entry, = json.loads(read(root / ".agents/plugins/marketplace.json"))["plugins"]
    package = root / entry["source"]["path"]
    meta = json.loads(read(package / ".codex-plugin/plugin.json"))
    require(entry["name"] == meta["name"] == "tubtrbe-plugin", "Plugin identity mismatch")
    require((package / "LICENSE").read_bytes() == (root / "LICENSE").read_bytes(), "Package LICENSE mismatch")
    skills = sorted((package / "skills").glob("*/SKILL.md"))
    docs = [root / "AGENTS.md", root / "README.md"]
    for page in docs + list(package.rglob("*.md")) + list((root/"spec").rglob("*.md")) + list((root/"test").rglob("*.md")):
        for link in re.findall(r"\]\(([^)]+)\)", read(page)):
            if link.startswith("https://"):
                continue
            dest = (page.parent / link).resolve()
            base = package if page.is_relative_to(package) else root
            require(dest.is_relative_to(base) and dest.is_file() and chr(92) not in link,
                    f"Invalid link in {page.name}: {link}")
    require(skills, "No skills")
    for path in skills:
        slug = path.parent.name
        for doc in docs:
            require(f"({path.relative_to(root).as_posix()})" in read(doc), f"Missing route: {slug}")
        require(f"${meta['name']}:{slug} " in read(docs[1]), f"Missing example: {slug}")
        require(read(path).startswith(f"---\nname: {slug}\ndescription: "), f"Invalid header: {slug}")
    table = read(package / "skills/plugin-chain/references/pstack.md")
    targets = re.findall(r"`\$pstack:([a-z0-9-]+)`", table)
    api = runpy.run_path(str(package / "skills/portfolio-management/scripts/status.py"))
    records = api["load"](package / "portfolio/skills.json")
    for key, record in records.items():
        for entry in record["history"]:
            if "evidence" in entry:
                require(api["readable_evidence"](entry["evidence"]), f"Missing evidence: {key}")
    inventory = set()
    for file in (package / "provider").glob("*.json"):
        source = api["load"](file)
        require(file.stem == source["name"], "Provider identity mismatch")
        for key, state, reason, eligible in api["inspect"](source, records):
            inventory.add(key)
            require(state == records[key]["history"][-1]["state"], f"{key}: {reason}")
    require(inventory == set(records), "Portfolio and provider inventory differ")
    registry = api["load"](package / "provider/pstack.json")
    require(targets and len(set(targets)) == len(targets) and set(targets) == set(registry["skills"]),
            "Routes must match registered pstack skills")
    if provider:
        info = json.loads(read(provider / "plugin.json"))
        require(info["name"] == "pstack", "Wrong provider")
        for slug in targets:
            path = provider / "skills" / slug / "SKILL.md"
            require(path.is_file(), f"Missing external skill: {slug}")
            header = read(path).split("---", 2)[1].splitlines()
            require(f"name: {slug}" in header and "disable-model-invocation: true" in header,
                    f"Review invocation rules for {slug}")
        for key, state, reason, eligible in api["inspect"](registry, records, provider):
            require(reason == "파일 일치", f"{key}: {reason}")
        print("Verified external names and invocation flags:", info["version"])
    sync_agents(records, update)
    if project is not None:
        sync_agents(records, update, project / "AGENTS.md")
    print(f"OK {meta['version']} / {len(skills)} local skills / {len(inventory)} provider skills")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pstack", type=Path, help="Installed pstack directory")
    parser.add_argument("--sync-agents", action="store_true", help="Refresh admitted skills in AGENTS.md")
    parser.add_argument("--project", type=Path, help="Also check a linked project with a managed portfolio block")
    args = parser.parse_args()
    check(args.pstack, args.sync_agents, args.project)
