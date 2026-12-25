#!/usr/bin/env python3
"""Gemini 검수 스크립트.

Claude가 만든 초안(파일 또는 stdin)을 Gemini에게 평가시키고 평가 결과를 출력한다.
사용:
  .venv/bin/python gemini_review.py draft.md --task "카드뉴스 카피 초안" [--criteria roles/02_에디터_카피.md]
  cat draft.md | .venv/bin/python gemini_review.py - --task "..."
환경변수: GEMINI_API_KEY (.env), GEMINI_MODEL (선택, 없으면 gemini-3.8-flash 부터 폴백)
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent


def load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def review(draft: str, task: str, criteria: str = "", images=()) -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY 가 .env 에 없습니다.")
    models = [m for m in [os.environ.get("GEMINI_MODEL"), "gemini-3.8-flash",
              "gemini-3.5-flash", "gemini-3-flash-preview", "gemini-pro-latest"] if m]
    prompt = (
        "당신은 엄격한 시니어 검수자입니다. 아래 작업물(초안)을 평가하세요.\n"
        f"[작업 목적]\n{task}\n\n"
        + (f"[평가 기준/가이드]\n{criteria}\n\n" if criteria else "")
        + f"[초안]\n{draft}\n\n"
        "출력 형식:\n"
        "1) 총평 (한두 문장, 10점 만점 점수 포함)\n"
        "2) 문제점 (사실 오류·논리 허점·기준 위반 순으로, 구체적 위치 인용)\n"
        "3) 구체적 수정안 (바로 반영 가능한 문장/코드 단위)\n"
        "추측성 지적은 '확실하지 않음'으로 표시하세요."
    )
    import base64, mimetypes
    parts = [{"text": prompt}]
    for p in images:  # 이미지 첨부: 파일명 안내 텍스트 + 이미지
        mt = mimetypes.guess_type(p)[0] or "image/jpeg"
        parts.append({"text": f"[첨부 이미지: {Path(p).name}]"})
        parts.append({"inline_data": {"mime_type": mt, "data": base64.b64encode(Path(p).read_bytes()).decode()}})
    body = json.dumps({"contents": [{"parts": parts}]}).encode()
    data, last = None, ""
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for attempt in range(3):  # 과부하(503)·한도(429)는 재시도 후 다음 모델로 폴백
            req = urllib.request.Request(
                url, data=body,
                headers={"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = json.load(r)
                break
            except urllib.error.HTTPError as e:
                last = f"{model}: HTTP {e.code}"
                if e.code in (503, 500):
                    time.sleep(3 * (attempt + 1))
                    continue
                break  # 404/429 등은 다음 모델로
            except (OSError, TimeoutError) as e:  # 소켓 타임아웃·네트워크 오류
                last = f"{model}: {type(e).__name__}"
                break
        if data:
            sys.stderr.write(f"[gemini model: {model}]\n")
            break
    if not data:
        sys.exit(f"Gemini 호출 실패 (마지막 오류 {last})")
    try:
        return "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
    except (KeyError, IndexError):
        return json.dumps(data, ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft", help="초안 파일 경로, 또는 - (stdin)")
    ap.add_argument("--task", required=True, help="작업 목적 설명")
    ap.add_argument("--criteria", help="평가 기준 파일 경로 (예: roles/02_에디터_카피.md)")
    ap.add_argument("--image", action="append", default=[], help="첨부할 이미지 경로 (여러 번 지정 가능)")
    a = ap.parse_args()
    load_env()
    draft = sys.stdin.read() if a.draft == "-" else Path(a.draft).read_text(encoding="utf-8")
    criteria = Path(a.criteria).read_text(encoding="utf-8") if a.criteria else ""
    print(review(draft, a.task, criteria, a.image))


if __name__ == "__main__":
    main()
