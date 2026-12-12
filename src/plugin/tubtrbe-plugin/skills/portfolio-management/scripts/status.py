"""Read local files only. Never import or execute provider code."""
import argparse
import runpy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
licenses = runpy.run_path(str(ROOT / "skills/license-review/scripts/review.py"))
STATES = {"후보", "시험", "편입", "재검토", "제외"}
CHECKS = ("license", "data", "cost", "originals", "permissions")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


LABELS = {"version": "버전", "manifest": "플러그인 정보", "sha256": "지침 해시",
          "baseline": "기존 결과", "observed": "시험 결과", "evidence": "근거 문서",
          "license": "라이선스", "data": "데이터 전달", "cost": "비용",
          "originals": "원본 보호", "permissions": "권한", "checks": "사용 조건"}


def review_reason(history, provider, skill):
    if len(history) < 2 or history[-2]["state"] != "시험":
        return "편입 직전의 시험이 없습니다. 다시 시험하세요"
    trial, last = history[-2:]
    identity = {"version": provider["version"], "manifest": provider["manifest"],
                "sha256": skill["sha256"]}
    for key, expected in identity.items():
        if trial.get(key) != expected:
            return f"시험의 {LABELS[key]} 불일치. 현재 설치본으로 재시험하세요"
    checks = trial.get("checks")
    if not isinstance(checks, dict):
        return "시험의 사용 조건을 기록하세요"
    for key in ("baseline", "observed", "evidence", *CHECKS):
        value = (checks if key in CHECKS else trial).get(key)
        if not isinstance(value, str) or value.strip() in ("", "미확인", "미측정"):
            return f"{LABELS[key]} 항목을 확인해 시험 기록에 남기세요"
    if not readable_evidence(trial["evidence"]):
        return "시험 근거 문서를 설치본에서 열 수 없습니다. 경로와 내용을 확인하세요"

    # Older admission entries duplicated the trial. Never ignore a conflicting copy.
    duplicated = (*identity, "baseline", "observed", "evidence", "checks")
    if any(key in last for key in duplicated):
        for key in duplicated:
            if last.get(key) != trial[key]:
                if key == "checks" and isinstance(last.get(key), dict):
                    key = next((k for k in CHECKS if last[key].get(k) != checks[k]), key)
                return f"시험과 편입의 {LABELS[key]} 기록이 다릅니다. 두 기록을 대조하세요"
    return ""


def readable_evidence(value):
    relative = Path(value)
    if relative.anchor or ".." in relative.parts or relative.suffix != ".md":
        return False
    try:
        path = (ROOT / relative).resolve(strict=True)
        return (path.is_relative_to(ROOT) and path.is_file()
                and bool(path.read_text(encoding="utf-8").strip()))
    except (OSError, ValueError, RuntimeError):
        return False


def inspect(provider, records, installed=None):
    name = provider["name"]
    reason = "설치 경로 미확인"
    if installed is not None:
        manifest = installed / provider.get("manifest_path", "plugin.json")
        reason = ""
        if not manifest.is_file():
            reason = "설치본 없음"
        elif digest(manifest) != provider["manifest"]:
            reason = "버전 또는 manifest 변경"
        elif any((installed / p).exists() for p in ("hooks/hooks.json", ".mcp.json")):
            reason = "추가 연동 검토 필요"
    license_issue = licenses["problem"](provider, installed) if not reason or installed is None else ""
    for slug, skill in provider["skills"].items():
        key = name + ":" + slug
        history = records[key]["history"]
        if not history or any(h["state"] not in STATES or not h["reason"].strip() for h in history):
            raise ValueError(f"{key} 상태와 사유를 확인하세요")
        state = history[-1]["state"]
        if state == "편입":
            issue = review_reason(history, provider, skill)
            issue = issue or license_issue
            if not issue and history[-2].get("license_fingerprint") != licenses["fingerprint"](provider):
                issue = "라이선스 검토 기록 변경 또는 누락. 다시 검토하세요"
            if issue:
                yield key, "재검토", issue, False
                continue
        problem = reason or license_issue
        if not problem:
            path = installed / "skills" / slug / "SKILL.md"
            if not path.is_file() or digest(path) != skill["sha256"]:
                problem = "지침 누락 또는 변경"
            elif any(not (path.parent / ref).resolve().is_relative_to(path.parent.resolve())
                     or not (path.parent / ref).is_file() or digest(path.parent / ref) != expected
                     for ref, expected in skill.get("references", {}).items()):
                problem = "참고자료 누락 또는 변경"
        if problem and installed is not None and state != "제외":
            state = "재검토"
        yield key, state, problem or "파일 일치", state == "편입" and not problem


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", default="pstack", choices=[p.stem for p in (ROOT / "provider").glob("*.json")])
    parser.add_argument("--installed", type=Path)
    args = parser.parse_args()
    info = load(ROOT / "provider" / (args.provider + ".json"))
    records = load(ROOT / "portfolio/skills.json")
    for key, state, reason, eligible in inspect(info, records, args.installed):
        print(key, state, reason, "추천 가능" if eligible else "추천 보류", sep=" | ")
