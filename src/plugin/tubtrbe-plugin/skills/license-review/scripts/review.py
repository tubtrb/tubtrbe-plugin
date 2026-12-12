"""Inventory local notices without running provider code or following links."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat

NOTICE = re.compile(r"^(?:licen[cs]es?|copying|notice|copyright|authors|patents|terms|third[-_ ]?party|attribution|readme)(?:[._ -]|$)|\.license$", re.I)
METADATA = {"package.json", "plugin.json", "pyproject.toml", "cargo.toml", "reuse.toml", "dep5"}


def inventory(root):
    root = Path(root).resolve(strict=True)
    files = {}

    def visit(folder, inherited=False):
        for path in sorted(folder.iterdir()):
            if path.name == ".git" and folder == root:
                continue
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError("연결 경로 별도 확인 필요")
            name = path.name.lower()
            relevant = inherited or bool(NOTICE.search(name))
            if stat.S_ISDIR(info.st_mode):
                visit(path, relevant)
            elif relevant or name in METADATA:
                if not stat.S_ISREG(info.st_mode):
                    raise ValueError("일반 파일만 검토 가능")
                with path.open("rb") as stream:
                    digest = hashlib.sha256()
                    for block in iter(lambda: stream.read(131072), b""):
                        digest.update(block)
                files[path.relative_to(root).as_posix()] = digest.hexdigest()

    visit(root)
    return files


def fingerprint(provider):
    values = [provider.get(k) for k in ("name", "version", "source", "license", "license_review")]
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()


def problem(provider, installed=None):
    review = provider.get("license_review")
    if not isinstance(review, dict) or review.get("decision") != "approved" or review.get("scope") != "local-instructions":
        return "라이선스 사용 범위 미승인"
    files = review.get("files")
    if not isinstance(files, dict) or not files or not isinstance(review.get("terms"), str) or review["terms"] not in files:
        return "라이선스 원문 근거 누락"
    if not all(isinstance(p, str) and re.fullmatch("[a-f0-9]{64}", str(h)) for p, h in files.items()):
        return "라이선스 해시 오류"
    if not all(isinstance(x, str) and x.strip() and x.strip() != "미확인"
               for x in (provider.get("license"), provider.get("source"), review.get("obligations"))):
        return "라이선스 조건 누락"
    if installed is not None:
        try:
            current = inventory(installed)
        except (OSError, ValueError, RuntimeError):
            return "라이선스 경로 또는 파일 읽기 실패"
        if current != files:
            changed = sorted(k for k in files.keys() | current.keys() if files.get(k) != current.get(k))
            return "라이선스 관련 파일 추가·삭제·변경 " + ", ".join(changed[:3])
    return ""


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--provider", type=Path)
    args = parser.parse_args()
    if args.provider:
        provider = json.loads(args.provider.read_text(encoding="utf-8"))
        issue = problem(provider, args.root)
        if issue:
            raise SystemExit(issue)
        print("등록된 검토 자료 일치", fingerprint(provider))
    else:
        print(json.dumps(inventory(args.root), ensure_ascii=False, indent=2))
