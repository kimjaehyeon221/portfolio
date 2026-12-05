#!/usr/bin/env python3
"""배포 전 검사. 실패하면 종료 코드 1.

    python3 tools/verify.py            # 링크·파일·문구·마커 전부 검사
    python3 tools/verify.py --offline  # 네트워크 검사(스토어 링크) 생략

검사 항목
  1. projects.json이 읽히고 slug·필수 값이 맞는가
  2. 썸네일·화면·도면 파일이 실제로 있는가
  3. App Store 링크가 200으로 열리는가 (리다이렉트 따라감)
  4. 금지 문구가 페이지에 남아 있지 않은가
  5. 상세 페이지에 title·description·og·canonical이 있는가
  6. 상태와 링크가 맞는가 (출시 = 스토어 링크, 제작 중 = 스토어 링크 없음)
  7. 홈 목록이 앱만, 상태 순서대로 나오는가 · 개수 문장이 맞는가
  8. sync_meta.py를 돌렸을 때 바뀔 것이 없는가 (손으로 고친 곳이 없는가)
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "assets" / "data" / "projects.json"
PAGES = ["index.html"] + [f"{p}/index.html" for p in ["tailbite", "wilty", "ghost-orchard", "pushup-dwarf", "dotstudio", "jg-edu"]]

results: list[tuple[bool, str]] = []


def check(ok: bool, message: str) -> None:
    results.append((ok, message))


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def http_status(url: str) -> int | str:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            return response.status
    except Exception as error:  # noqa: BLE001 - 상태 코드만 알면 된다
        return getattr(error, "code", "ERR")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()

    data = json.loads(read(DATA) or "{}")
    projects = data.get("projects", [])
    check(bool(projects), f"projects.json 프로젝트 {len(projects)}개")

    slugs = [p["slug"] for p in projects]
    check(len(slugs) == len(set(slugs)), "slug 중복 없음")

    required = ["slug", "name", "kind", "status", "since", "summary", "roles", "thumb"]
    for p in projects:
        missing = [k for k in required if not p.get(k)]
        check(not missing, f"{p.get('slug', '?')}: 필수 값 {missing or 'OK'}")
        check(p["status"] in data["statusCopy"], f"{p['slug']}: status '{p['status']}' 어휘표에 있음")

        for asset in [p["thumb"]["src"]] + [s["src"] for s in p.get("screens", [])] + [b["src"] for b in p.get("blueprints", [])]:
            check((ROOT / asset).is_file(), f"{p['slug']}: 파일 있음 {asset}")

        if p.get("status") in ("live", "beta"):
            check(bool(p.get("storeUrl")), f"{p['slug']}: 출시 상태인데 storeUrl 있음")
            check(bool(p.get("version")) and bool(p.get("releasedAt")), f"{p['slug']}: 버전·출시일 있음")
        if p.get("status") in ("building", "design"):
            check(not p.get("storeUrl"), f"{p['slug']}: 제작 중인데 스토어 링크 없음")

        if p.get("storeUrl") and not args.offline:
            status = http_status(p["storeUrl"])
            check(status == 200, f"{p['slug']}: App Store 링크 {status}")

    for page in PAGES:
        check((ROOT / page).exists(), f"페이지 있음 {page}")

    # 금지 문구 · 사실 오류 흔적
    allowed = data.get("allowedPolicyPhrases", [])
    for page in PAGES:
        body = read(ROOT / page)
        stripped = body
        for phrase in allowed:
            stripped = stripped.replace(phrase, "")
        for phrase in data.get("forbiddenPhrases", []):
            check(phrase not in stripped, f"{page}: 금지 문구 없음 '{phrase}'")
        check("단국대" not in body, f"{page}: 단국대 스펙 없음")
        check("<title>" in body and 'name="description"' in body, f"{page}: title·description 있음")

    # 상세 페이지 메타
    for p in projects:
        page = ROOT / p["slug"] / "index.html"
        body = read(page)
        for token in ['property="og:title"', 'property="og:description"', 'property="og:image"', 'rel="canonical"']:
            check(token in body, f"{p['slug']}: {token} 있음")
        if p.get("storeUrl"):
            check(p["storeUrl"] in body, f"{p['slug']}: 스토어 링크가 페이지에 있음")
        if p.get("status") in ("building", "design"):
            check("App Store에 올라간" not in body, f"{p['slug']}: 출시 화면이라고 쓰지 않음")
            if p.get("figmaUrl"):
                check(p["figmaUrl"] in body, f"{p['slug']}: Figma 링크 있음")

    # 홈 구조
    home = read(ROOT / "index.html")
    rank = {s: i for i, s in enumerate(data["statusRank"])}
    app_list = sorted([p for p in projects if p["kind"] == "app"], key=lambda p: (rank.get(p["status"], 99), p["name"]))
    positions = [home.find(f'href="./{p["slug"]}/"') for p in app_list]
    check(all(pos > 0 for pos in positions), "홈 목록에 앱 4종 링크 있음")
    check(positions == sorted(positions), "홈 목록이 상태 순서(출시 → 제작)대로")
    for p in projects:
        if p["kind"] in ("venture", "work"):
            check(f'class="exp__row" href="./{p["slug"]}/"' in home, f"홈 경력에 {p['slug']} 링크 있음")
    live = sum(1 for p in app_list if p["status"] in ("live", "beta"))
    making = sum(1 for p in app_list if p["status"] in ("building", "design"))
    check(f"App Store 운영 중 {live}종" in home, "홈 상태 문장의 출시 개수가 데이터와 같음")
    check(f"제작 중 {making}종" in home, "홈 상태 문장의 제작 개수가 데이터와 같음")
    check("2028" in home, "소개에 졸업 예정 한 줄 있음")

    # 첫 화면 스트립 — 네 앱의 화면이 접힘선 위에 있고, 목록 썸네일과 같은 그림을 쓰지 않는가
    check("meta:home:hero-strip" in home, "홈 첫 화면 스트립 마커 있음")
    for p in app_list:
        check(
            f'class="strip__link" href="./{p["slug"]}/"' in home,
            f"홈 첫 화면 스트립에 {p['slug']} 링크 있음",
        )
    strip_start = home.find('class="strip"')
    check(strip_start > 0 and strip_start < home.find('id="work"'), "첫 화면 스트립이 작업 목록보다 위에 있음")
    strip_block = home[strip_start : home.find('id="work"')]
    strip_srcs = set(re.findall(r'class="strip__img" src="\./([^"?]+)', strip_block))
    thumb_srcs = {p["thumb"]["src"] for p in app_list}
    check(strip_srcs and not (strip_srcs & thumb_srcs), "첫 화면 스트립과 목록 썸네일이 같은 그림을 두 번 쓰지 않음")

    # 마커 동기화
    sync = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "sync_meta.py"), "--check", "--quiet"],
        capture_output=True,
        text=True,
    )
    check(sync.returncode == 0, "sync_meta.py --check 통과 (손으로 고친 곳 없음)")
    if sync.returncode != 0:
        print(sync.stdout.strip() or sync.stderr.strip())

    failed = [m for ok, m in results if not ok]
    for ok, message in results:
        print(("  OK  " if ok else "  FAIL") + "  " + message)
    print(f"\n{len(results) - len(failed)}/{len(results)} 통과")
    if failed:
        print("실패:\n- " + "\n- ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
