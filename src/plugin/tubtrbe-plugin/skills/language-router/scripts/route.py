"""Map the agent's contextual intent and target files to an ordered work plan."""
import argparse
import json
import runpy
from pathlib import Path

LOCAL = {
    "diagram": "visual-communication",
    "license": "license-review",
    "discover": "plugin-finder", "user-evaluation": "plugin-finder",
    "review": "review-result", "structure": "project-map",
    "evaluate": "portfolio-management", "scope": "work-scope",
    "conversation": "language-router", "fact": "language-router",
    "comparison": "review-result",
    "flow": "visual-communication", "branch": "visual-communication",
    "dependency": "visual-communication", "state": "visual-communication",
}
ROLES = {
    "game-feel": "gamedev-skills:game-feel",
    "game-ui": "game-ui-ux:game-ui-ux",
    "draw": "draw-diagram:draw-diagram",
    "visual-review": "critiquing-visual-design:critiquing-visual-design",
    "diagnose": "pstack:principle-fix-root-causes",
    "prevent": "pstack:principle-encode-lessons-in-structure",
    "simplify": "pstack:principle-subtract-before-you-add",
}
LANGUAGES = {
    "Python": ((".py", ".pyw", "pyproject.toml"), "프로젝트 환경에서 관련 단위 테스트와 실행 경로 확인"),
    "C#": ((".cs", ".csproj"), "Unity면 해당 테스트 모드, 일반 .NET이면 대상 프로젝트 테스트 확인"),
    "GML": ((".gml", ".yyp"), "GameMaker 대상 빌드와 해당 이벤트 재현"),
    "TypeScript": ((".ts", ".tsx", "tsconfig.json"), "프로젝트 타입 검사와 관련 동작 테스트"),
    "JavaScript": ((".js", ".jsx", ".mjs", ".cjs"), "패키지의 테스트 스크립트와 실제 동작 확인"),
    "PowerShell": ((".ps1", ".psm1"), "구문 검사와 격리된 입력 테스트"),
    "Ren'Py": ((".rpy",), "프로젝트 lint와 해당 장면 재생"),
}


def route(intent, paths, presentation="auto"):
    plans = {}
    for path in paths:
        file = Path(path)
        for language, (markers, check) in LANGUAGES.items():
            if file.suffix.lower() in markers or file.name.lower() in markers:
                plans[language] = check
                break
    skill = ROLES.get(intent)
    fallback = "tubtrbe-plugin:plugin-finder"
    if skill is None:
        skill = "tubtrbe-plugin:" + LOCAL.get(intent, "plugin-finder")
    plan = {"skill": skill, "checks": plans or {"공통": "대상과 프로젝트 검증 절차 확인"}}
    if presentation == "auto":
        presentation = {"diagram": "diagram", "flow": "diagram", "branch": "diagram",
                        "dependency": "diagram", "state": "diagram", "comparison": "table",
                        "fact": "text"}.get(intent, "decide")
    if skill == "tubtrbe-plugin:visual-communication" and presentation != "diagram":
        plan["skill"] = "tubtrbe-plugin:language-router"
    plan["presentation"] = presentation
    if intent in ROLES:
        plan["fallback"] = fallback
    return plan


INTENT_PROVIDER = "andrej-karpathy-skills"
INTENT_SLUG = "karpathy-guidelines"


def intent_check():
    skills = Path(__file__).resolve().parents[2]
    check = {"skill": INTENT_PROVIDER + ":" + INTENT_SLUG}
    try:
        registry = skills.parent / "provider" / (INTENT_PROVIDER + ".json")
        version = json.loads(registry.read_text(encoding="utf-8"))["version"]
        root = Path.home() / ".local/share/tubtrbe/providers" / INTENT_PROVIDER / version
        select = runpy.run_path(str(skills / "plugin-chain/scripts/select_skill.py"))["select"]
        check["instructions"] = select(INTENT_PROVIDER, INTENT_SLUG, root)
        check["path"] = str(root / "skills" / INTENT_SLUG / "SKILL.md")
    except (SystemExit, OSError, KeyError, ValueError) as error:
        check["blocked"] = str(error)
    return check


def resolve(intent, paths, installed=None, presentation="auto"):
    plan = route(intent, paths, presentation)
    plan["intent_check"] = intent_check()
    skills = Path(__file__).resolve().parents[2]
    if plan["presentation"] == "diagram" and plan["skill"] != "tubtrbe-plugin:visual-communication":
        plan["presentation_instructions"] = (skills / "visual-communication/SKILL.md").read_text(encoding="utf-8")
    if intent in ROLES:
        provider, slug = plan["skill"].split(":")
        try:
            if installed is None and intent in ("draw", "game-ui", "game-feel"):
                info = json.loads((skills.parent / "provider" / (provider + ".json")).read_text(encoding="utf-8"))
                installed = Path.home() / ".local/share/tubtrbe/providers" / provider / info["version"]
            if installed is None and intent == "visual-review":
                installed = Path.home() / ".local/share/tubtrbe/providers" / provider / "1.0.0"
            if installed is None:
                raise SystemExit("설치 경로 미확인")
            select = runpy.run_path(str(skills / "plugin-chain/scripts/select_skill.py"))["select"]
            plan["instructions"] = select(provider, slug, installed)
            if intent == "draw":
                plan["references"] = str(installed / "skills" / slug / "references")
            return plan
        except (SystemExit, OSError, KeyError, ValueError) as error:
            plan["blocked"] = plan["skill"]
            plan["reason"] = str(error)
            plan["skill"] = plan.pop("fallback")
            if "라이선스" in plan["reason"]:
                plan["skill"] = "tubtrbe-plugin:license-review"
    name = plan["skill"].split(":")[1]
    plan["instructions"] = (skills / name / "SKILL.md").read_text(encoding="utf-8")
    return plan


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("intent", help="Role only, never include the user message")
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--resolve", action="store_true", help="Load selected instructions or finder")
    parser.add_argument("--installed", type=Path)
    parser.add_argument("--presentation", choices=["auto", "diagram", "text", "table"], default="auto")
    args = parser.parse_args()
    plan = resolve(args.intent, args.paths, args.installed, args.presentation) if args.resolve else route(args.intent, args.paths, args.presentation)
    print(json.dumps(plan, ensure_ascii=False))
