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
PAGES = ["index.html"] + [f"{p}/index.html" for p in ["tailbite", "wilty", "ghost-orchard", "pushup-dwarf", "dotstudio"]]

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

        cast = p.get("cast") or {}
        for asset in [p["thumb"]["src"]] + [s["src"] for s in p.get("screens", [])] + [b["src"] for b in p.get("blueprints", [])] + ([cast["src"]] if cast else []):
            check((ROOT / asset).is_file(), f"{p['slug']}: 파일 있음 {asset}")
        if p["kind"] == "app":
            check(bool(cast.get("src") and cast.get("alt") and cast.get("line")), f"{p['slug']}: 히어로 캐릭터 값(그림·대체글·한 마디) 있음")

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
        for name in ("\uc81c\uc774\uc9c0\uc5d0\ub4c0", "\x6a\x67-edu", "JG\uc5d0\ub4c0"):  # 근무처 이름(유니코드로 적음)
            check(name not in body, f"{page}: 근무처 이름 없음 '{name}' (D108)")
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

    # 영어가 기본인 앱 상세(D125) — 두 언어 본문 · 언어 버튼 · 그 앱의 인스타 링크(D123)
    for p in projects:
        if "en" not in p:
            continue
        body = read(ROOT / p["slug"] / "index.html")
        check('<html lang="en" data-lang="en"' in body, f"{p['slug']}: 기본 언어가 영어")
        check('<div data-l="en" lang="en">' in body and '<div data-l="ko" lang="ko">' in body, f"{p['slug']}: 영어 · 한국어 본문이 둘 다 있음")
        check("data-lang-toggle" in body and "assets/js/lang.js" in body, f"{p['slug']}: 언어 버튼과 스크립트 있음")
        check(p["en"]["summary"] in body.split("</head>")[0], f"{p['slug']}: 공유 미리보기(og) 설명이 영어")
        check(len(p["en"].get("screens", [])) == len(p.get("screens", [])), f"{p['slug']}: 영어 화면 캡션 수가 화면 수와 같음")
        for s in p["en"].get("screens", []):
            if s.get("src"):
                check((ROOT / s["src"]).is_file(), f"{p['slug']}: 영어 화면 파일 있음 {s['src']}")
        check(len(p["en"].get("progress", [])) == len(p.get("progress", [])), f"{p['slug']}: 영어 진행 기록 수가 한국어와 같음")
        if p.get("instagram"):
            check(re.sub(r'<script type="application/ld\+json">.*?</script>', '', body, flags=re.S).count(f'https://www.instagram.com/{p["instagram"]}/') == 2, f"{p['slug']}: 인스타 @{p['instagram']} 링크가 두 언어에 있음")
    check('html[data-lang="en"] [data-l="ko"]' in read(ROOT / "assets" / "css" / "site.css"), "언어에 맞는 쪽만 보이는 규칙 있음")
    home_body = read(ROOT / "index.html")
    for p in projects:
        if p.get("instagram"):
            check(f'https://www.instagram.com/{p["instagram"]}/' in home_body, f"홈 연락 칸에 {p['slug']} 인스타 링크 있음")
        if p.get("threads"):
            check(f'https://www.threads.com/@{p["threads"]}' in home_body, f"홈 연락 칸에 {p['slug']} 스레드 링크 있음")
            check(re.sub(r'<script type="application/ld\+json">.*?</script>', '', read(ROOT / p["slug"] / "index.html"), flags=re.S).count(f'https://www.threads.com/@{p["threads"]}') == 2, f"{p['slug']}: 스레드 링크가 두 언어에 있음")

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
    total = live + making
    check(f"iOS 앱 {live}개 출시, {making}개 개발 중" in home, "홈 메타 설명의 출시 · 개발 중 앱 개수가 데이터와 같음")
    check("마지막 업데이트" in home and data["updated"].replace("-", ".") in home, "홈의 마지막 업데이트 날짜가 데이터와 같음")
    check("2028" in home, "소개에 졸업 예정 한 줄 있음")

    # 첫 화면 캐릭터 — 네 앱 대표 캐릭터가 접힘선 위에 있고, 목록 썸네일과 같은 그림을 쓰지 않는가
    # SEO · GEO — 검색엔진 · AI 답변이 읽는 파일과 구조화 정보
    import json as _json, re as _re
    sm = read(ROOT / "sitemap.xml") if (ROOT / "sitemap.xml").exists() else ""
    check(all(f"{data['site']['url']}/{pg}</loc>" in sm for pg in ["", "tailbite/", "wilty/", "ghost-orchard/", "pushup-dwarf/", "dotstudio/"]), "sitemap.xml에 공개 6쪽이 모두 있음")
    check((ROOT / "robots.txt").exists() and "Sitemap:" in read(ROOT / "robots.txt"), "robots.txt가 sitemap을 가리킴")
    check((ROOT / "llms.txt").exists() and all(p["name"] in read(ROOT / "llms.txt") for p in data["projects"]), "llms.txt에 프로젝트 5개가 모두 있음")
    for page in ["index.html", "tailbite/index.html", "wilty/index.html", "ghost-orchard/index.html", "pushup-dwarf/index.html", "dotstudio/index.html"]:
        blocks = _re.findall(r'<script type="application/ld\+json">(.*?)</script>', read(ROOT / page), _re.S)
        ok = len(blocks) == 1
        try:
            ok = ok and "@context" in _json.loads(blocks[0])
        except Exception:
            ok = False
        check(ok, f"{page}: 구조화 정보(JSON-LD) 1개, 읽힘")
    for page in ["tailbite/index.html", "wilty/index.html"]:
        check('hreflang="en"' in read(ROOT / page) and 'hreflang="ko"' in read(ROOT / page), f"{page}: 영어 · 한국어 hreflang 있음")
    for page in ["mars/index.html", "spookie/index.html"]:
        check('content="noindex"' in read(ROOT / page), f"{page}: 짧은 주소는 noindex")

    # GA4 — 모든 쪽에 ga.js(측정 ID)가 analytics.js보다 먼저 붙어 있는가 (D77)
    ga_src = read(ROOT / "assets/js/ga.js")
    check("G-NEMT8REKHH" in ga_src, "ga.js에 GA4 측정 ID 있음")
    for page in ["index.html", "tailbite/index.html", "wilty/index.html", "ghost-orchard/index.html", "pushup-dwarf/index.html", "dotstudio/index.html"]:
        src = read(ROOT / page)
        ok = "assets/js/ga.js" in src and "assets/js/analytics.js" in src and src.index("assets/js/ga.js") < src.index("assets/js/analytics.js")
        check(ok, f"{page}: ga.js → analytics.js 순서로 붙음")
    check("meta:home:hero-cast" in home, "홈 첫 화면 캐릭터 마커 있음")
    for p in app_list:
        check(
            f'class="cast__link" href="./{p["slug"]}/"' in home,
            f"홈 첫 화면 캐릭터에 {p['slug']} 링크 있음",
        )
        cast = p.get("cast") or {}
        check(f"cast__img" in home and cast["src"] in home, f"{p['slug']}: 캐릭터 그림이 첫 화면에 있음")
        check(f'alt="{cast["alt"]}"' in home, f"{p['slug']}: 캐릭터 대체글 있음")
        check(f'width="{cast["width"]}" height="{cast["height"]}"' in home, f"{p['slug']}: 캐릭터 그림 크기 속성 있음")
    cast_start = home.find('class="cast"')
    check(cast_start > 0 and cast_start < home.find('id="work"'), "첫 화면 캐릭터가 작업 목록보다 위에 있음")
    cast_block = home[cast_start : home.find('id="work"')]
    cast_srcs = set(re.findall(r'class="cast__img[^"]*" src="\./([^"?]+)', cast_block))
    other_srcs = {p["thumb"]["src"] for p in app_list} | {s["src"] for p in app_list for s in p.get("screens", [])}
    check(len(cast_srcs) == len(app_list) and not (cast_srcs & other_srcs), "첫 화면 캐릭터가 목록·상세와 다른 그림을 씀")
    pixel_count = len(re.findall(r"cast__img--pixel", cast_block))
    check(pixel_count == sum(1 for p in app_list if (p.get("cast") or {}).get("pixel")), "픽셀 캐릭터에만 픽셀 렌더링 클래스")
    css = read(ROOT / "assets" / "css" / "site.css")
    check("image-rendering: pixelated" in css, "픽셀 캐릭터를 흐리지 않게 그리는 규칙 있음")
    check("prefers-reduced-motion: reduce" in css, "움직임 줄이기 설정을 존중하는 규칙 있음")
    check(".cast__img" in css and "translateY(-4px)" in css, "캐릭터 호버 반응 규칙 있음")
    check("cast__line" in css and "cast__line" in cast_block, "캐릭터 한 마디가 첫 화면에 있음")

    # 태그 — 비유와 팩트를 섞지 않는다
    check("온라인 건축가" not in home.split('id="work"')[0], "첫 화면 태그에 비유('온라인 건축가')가 없음")
    check("스크린타임 앱 둘, 푸시업 앱 둘" in home, "첫 화면 태그가 만드는 앱의 갈래를 말함")
    check("온라인 건축가" in home, "소개 섹션에 '온라인 건축가' 설명이 남아 있음")

    # 첫 화면 설명 — 모바일에서는 캐릭터 카드와 겹치는 문장을 접고 한 줄만 남긴다
    check('class="hero__lead hero__lead--short"' in home, "히어로에 모바일용 한 줄 설명이 있음")
    check(".hero__lead--short { display: none; }" in css, "데스크톱에서는 한 줄 설명을 숨김")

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
