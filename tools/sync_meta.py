#!/usr/bin/env python3
"""프로젝트 메타데이터를 페이지에 다시 쓴다.

한 곳(assets/data/projects.json)만 고치고 이 스크립트를 돌리면
목록·상세의 상태 줄, 버전, App Store 링크, 화면 캡션, 진행 기록이 같이 바뀐다.

    python3 tools/sync_meta.py          # 페이지에 반영
    python3 tools/sync_meta.py --check  # 바뀔 것이 있으면 종료 코드 1 (배포 전 검사용)

HTML 쪽 규칙: 바뀌는 부분만 마커로 감싼다.

    <!-- meta:ghost-orchard:now -->...<!-- /meta:ghost-orchard:now -->

이렇게 하면 페이지 전체를 템플릿으로 바꾸지 않고도 손으로 고치는 실수를 막는다.
`?v=` 쿼리는 파일 내용 해시 앞 6자리로 자동 갱신한다.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "assets" / "data" / "projects.json"

MARKER_RE = re.compile(r"<!-- meta:([a-z0-9-]+):([a-z-]+) -->(.*?)<!-- /meta:\1:\2 -->", re.S)
META_ATTR_RE = re.compile(r'<(meta|link)\b[^>]*data-meta="([a-z0-9-]+:[a-z-]+)"[^>]*>')
CONTENT_RE = re.compile(r'content="([^"]*)"')
HREF_RE = re.compile(r'href="([^"]*)"')
VERSION_RE = re.compile(r'(\?v=)[0-9a-f]+')


# ---------------------------------------------------------------- helpers
def fmt(project: dict, template: str | None) -> str:
    if template is None:
        return ""
    return template.format(**{k: ("" if v is None else v) for k, v in project.items()})


def status_copy(project: dict, lang: str = "ko") -> dict:
    table = DATA_JSON["statusCopy"]
    copy = dict(table.get(project["status"], {}))
    if lang == "en":
        copy.update(DATA_JSON.get("statusCopyEn", {}).get(project["status"], {}))
    copy.setdefault("dot", False)
    return copy


def text(value: str | None) -> str:
    return "" if value is None else value


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:6]


def apps() -> list[dict]:
    rank = {s: i for i, s in enumerate(DATA_JSON["statusRank"])}
    return sorted(
        [p for p in DATA_JSON["projects"] if p["kind"] == "app"],
        key=lambda p: (rank.get(p["status"], 99), p["name"]),
    )


def non_apps() -> list[dict]:
    return [p for p in DATA_JSON["projects"] if p["kind"] in ("venture", "work")]


def counts() -> tuple[int, int]:
    live = sum(1 for p in apps() if p["status"] in ("live", "beta"))
    making = sum(1 for p in apps() if p["status"] in ("building", "design"))
    return live, making


# ---------------------------------------------------------------- render
def render_work_list() -> str:
    rows = []
    for p in apps():
        copy = status_copy(p)
        dot = '<span class="work__dot" aria-hidden="true"></span>' if copy["dot"] else ""
        meta = fmt(p, copy.get("listMeta"))
        thumb = p["thumb"]
        rows.append(
            f"""
        <a class="work__item" href="./{p['slug']}/" data-ga="project_open" data-ga-place="list" data-ga-label="{p['slug']}">
          <div class="work__thumb">
            <img src="./{thumb['src']}?v={file_hash(ROOT / thumb['src'])}" alt="{html.escape(thumb['alt'])}" loading="lazy" width="{thumb['width']}" height="{thumb['height']}" />
          </div>
          <div>
            <h2 class="work__title">{p['name']}</h2>
            <p class="work__desc">{p['summary']}</p>
            <p class="work__meta">{dot}{meta} <span aria-hidden="true">·</span> {p['since']} <span aria-hidden="true">·</span> {p['roles']}</p>
          </div>
          <span class="work__arrow" aria-hidden="true">→</span>
        </a>"""
        )
    return software_space("\n".join(rows))


def software_space(value: str) -> str:
    return value.strip("\n")


def render_hero_cast() -> str:
    """첫 화면 오른쪽의 앱 캐릭터 네 마리.

    화면 캐처 대신 앱미다 대표 캐릭터 한 마리만 세운다. 아래 `작업` 목록은
    여전히 16:10 콜라주 썸네일이라 첫 화면과 같은 그림을 두 번 쓰지 않는다.
    상태 라벨은 데이터에서, 캐릭터 한 마디는 `cast.line`에서 온다.
    """
    items = []
    for index, p in enumerate(apps()):
        cast = p["cast"]
        copy = status_copy(p)
        meta = fmt(p, copy.get("listMeta"))
        pixel = " cast__img--pixel" if cast.get("pixel") else ""
        priority = ' fetchpriority="high"' if index == 0 else ""
        items.append(
            f"""
        <li class="cast__item">
          <a class="cast__link" href="./{p['slug']}/" data-ga="project_open" data-ga-place="hero" data-ga-label="{p['slug']}">
            <span class="cast__stage"><img class="cast__img{pixel}" src="./{cast['src']}?v={file_hash(ROOT / cast['src'])}" alt="{html.escape(cast['alt'])}" width="{cast['width']}" height="{cast['height']}"{priority} /></span>
            <span class="cast__name">{p['name']}</span>
            <span class="cast__meta"><span class="cast__status">{meta}</span><span class="cast__line">{html.escape(cast['line'])}</span></span>
          </a>
        </li>"""
        )
    return software_space("\n".join(items))


def render_game_list() -> str:
    """게임 칸(D115). 페이지 · 그림이 아직 없어 링크 없는 한 줄로만 둔다."""
    rows = []
    for g in DATA_JSON.get("games", []):
        rows.append(
            f"""
        <div class="exp__row">
          <span class="exp__date">{html.escape(g['stage'])}</span>
          <div>
            <h2 class="exp__title">{html.escape(g['name'])}</h2>
            <p class="exp__desc">{html.escape(g['platform'])} 게임</p>
          </div>
        </div>"""
        )
    return software_space("\n".join(rows))


def render_experience() -> str:
    rows = []
    for p in non_apps():
        copy = status_copy(p)
        rows.append(
            f"""
        <a class="exp__row" href="./{p['slug']}/" data-ga="project_open" data-ga-place="experience" data-ga-label="{p['slug']}">
          <span class="exp__date">{p['since']} —</span>
          <div>
            <h2 class="exp__title">{p['periodRole']}</h2>
            <p class="exp__desc">{p['expDesc']}</p>
          </div>
          <span class="exp__arrow" aria-hidden="true">→</span>
        </a>"""
        )
    # 상세 페이지 없는 경력(회사 이름 · 업무 비공개, D108)
    for c in DATA_JSON.get("career", []):
        rows.append(
            f"""
        <div class="exp__row">
          <span class="exp__date">{html.escape(c['since'])} —</span>
          <div>
            <h2 class="exp__title">{html.escape(c['role'])}</h2>
            <p class="exp__desc">{html.escape(c['desc'])}</p>
          </div>
        </div>"""
        )
    return software_space("\n".join(rows))


def localized(p: dict, lang: str) -> dict:
    """영어판이 있는 앱(`en` 키)은 영어 값을 덮어쓴 사본을 돌려준다.

    화면 · 도면은 대체글 · 캡션을 바꾸고, 영어 값에 src가 있으면 그림도 그 파일로 바꾼다(없으면 그대로).
    """
    if lang != "en" or "en" not in p:
        return p
    q = {**p, **{k: v for k, v in p["en"].items() if k not in ("screens", "blueprints")}}
    for key in ("screens", "blueprints"):
        if key in p["en"]:
            q[key] = [{**base, **over} for base, over in zip(p.get(key, []), p["en"][key])]
    return q


def render_pills(p: dict, prefix: str = "../", lang: str = "ko") -> str:
    copy = status_copy(p)
    pills = []
    if p.get("storeUrl"):
        label = copy.get("pill") or "App Store"
        pills.append(
            f'<a class="link-pill" href="{p["storeUrl"]}" target="_blank" rel="noopener">{label} <span class="link-pill__arrow" aria-hidden="true">↗</span></a>'
        )
    if p.get("supportUrl"):
        label = "지원 · 개인정보" if "push-total-support" in p["supportUrl"] else "지원 페이지"
        pills.append(
            f'<a class="link-pill" href="{p["supportUrl"]}" target="_blank" rel="noopener">{label} <span class="link-pill__arrow" aria-hidden="true">↗</span></a>'
        )
    if p.get("figmaUrl"):
        pills.append(
            f'<a class="link-pill" href="{p["figmaUrl"]}" target="_blank" rel="noopener" data-ga="channel_open" data-ga-place="detail" data-ga-label="figma_{p["slug"]}">{"Figma design" if lang == "en" else "Figma 시안"} <span class="link-pill__arrow" aria-hidden="true">↗</span></a>'
        )
    if p.get("instagram"):
        # 사이트 → 그 앱의 인스타 계정(D123). 클릭은 channel_open으로 잰다.
        handle = p["instagram"]
        pills.append(
            f'<a class="link-pill" href="https://www.instagram.com/{handle}/" target="_blank" rel="noopener" data-ga="channel_open" data-ga-place="detail" data-ga-label="instagram_{p["slug"]}">Instagram @{handle} <span class="link-pill__arrow" aria-hidden="true">↗</span></a>'
        )
    if p.get("threads"):
        handle = p["threads"]
        pills.append(
            f'<a class="link-pill" href="https://www.threads.com/@{handle}" target="_blank" rel="noopener" data-ga="channel_open" data-ga-place="detail" data-ga-label="threads_{p["slug"]}">Threads @{handle} <span class="link-pill__arrow" aria-hidden="true">↗</span></a>'
        )
    return "".join(pills)


def render_screens(p: dict, prefix: str = "../") -> str:
    figures = []
    for s in p.get("screens", []):
        figures.append(
            f"""
        <figure class="screen">
          <div class="screen__frame"><img src="{prefix}{s['src']}?v={file_hash(ROOT / s['src'])}" alt="{html.escape(s['alt'])}" loading="lazy" /></div>
          <figcaption class="screen__cap">{s['caption']}</figcaption>
        </figure>"""
        )
    return software_space("\n".join(figures))


def render_progress(p: dict) -> str:
    items = p.get("progress") or []
    if not items:
        return ""
    rows = "\n".join(
        f'          <li><span class="progress__date">{i["date"]}</span> {i["text"]}</li>' for i in items
    )
    label = p.get("progressLabel", "진행 기록")
    return f"""<div class="progress">
          <p class="progress__label">{label}</p>
          <ul class="progress__list">
{rows}
          </ul>
        </div>"""


def render_blueprints(p: dict, prefix: str = "../") -> str:
    items = p.get("blueprints") or []
    if not items:
        return ""
    figures = []
    for b in items:
        figures.append(
            f"""
        <figure class="blueprint">
          <img src="{prefix}{b['src']}?v={file_hash(ROOT / b['src'])}" alt="{html.escape(b['alt'])}" loading="lazy" />
          <figcaption class="blueprint__cap">{b['caption']}</figcaption>
        </figure>"""
        )
    return software_space("\n".join(figures))


def detail_values(p: dict, lang: str = "ko") -> dict:
    copy = status_copy(p, lang)
    p = localized(p, lang)
    values = {
        "date": fmt(p, copy.get("heroDate")),
        "meta": f"{p['form']}"
        + (f" · v{p['version']}" if p.get("version") else "")
        + f" · {p['roles']}",
        "pills": render_pills(p, lang=lang),
        "period": fmt(p, copy.get("period")),
        "stage": fmt(p, copy.get("stage")),
        "now": fmt(p, copy.get("now")) + (f" {p['nowExtra']}" if p.get("nowExtra") else ""),
        "next": text(p.get("next")),
        "screens": render_screens(p),
        "screens-note": text(p.get("screensNote")),
        "progress": render_progress(p),
        "blueprints": render_blueprints(p),
        "head-meta": render_head_meta(p),
    }
    if lang == "en":
        values.pop("head-meta")
        return {f"en-{k}": v.strip("\n") for k, v in values.items()}
    out = {k: v.strip("\n") for k, v in values.items()}
    if "en" in p:
        # 영어가 기본인 페이지(D125): 공유 미리보기(og)는 영어, 본문은 두 언어를 모두 채운다.
        out["head-meta"] = render_head_meta(localized(p, "en"), owner=DATA_JSON["site"].get("studioEn", "Dot Studio"), bilingual=True).strip("\n")
        out.update(detail_values(p, "en"))
    return out


def person_ld() -> dict:
    site = DATA_JSON["site"]
    return {"@type": "Person", "name": site["owner"], "alternateName": site.get("ownerEn"), "url": site["url"] + "/"}


def json_ld(data: dict) -> str:
    """검색 · AI 답변이 읽는 구조화 정보(SEO · GEO). 값은 projects.json에서만 온다."""
    body = json.dumps({"@context": "https://schema.org", **data}, ensure_ascii=False, separators=(",", ":"))
    body = body.replace("</", "<\\/")
    return '\n  <script type="application/ld+json">' + body + '</script>'


def project_ld(p: dict, url: str, desc: str) -> dict:
    if p.get("kind") != "app":
        return {"@type": "Organization", "name": p["name"], "url": url, "description": desc, "founder": person_ld()}
    same = [x for x in [p.get("storeUrl"), p.get("instagram") and f"https://www.instagram.com/{p['instagram']}/",
                        p.get("threads") and f"https://www.threads.com/@{p['threads']}"] if x]
    studio = {"@type": "Organization", "name": DATA_JSON["site"].get("studioEn", "Dot Studio"), "alternateName": "도트스튜디오",
              "url": DATA_JSON["site"]["url"] + "/dotstudio/"}
    # 영어 기본인 출시 전 두 앱은 도트스튜디오의 앱으로 보인다(개인 이름 대신). 출시한 앱은 App Store 판매자와 같게 개인.
    ld = {"@type": "MobileApplication", "name": p["name"], "operatingSystem": "iOS", "url": url,
          "description": desc, "author": studio if "en" in p else person_ld()}
    if p.get("version"):
        ld["softwareVersion"] = p["version"]
    if p.get("releasedAt"):
        ld["datePublished"] = p["releasedAt"]
    if same:
        ld["sameAs"] = same
    return ld


def render_head_meta(p: dict, owner: str | None = None, bilingual: bool = False) -> str:
    url = f"{DATA_JSON['site']['url']}/{p['slug']}/"
    title = f"{p['name']} — {owner or DATA_JSON['site']['owner']}"
    desc = p["summary"].replace('"', "'")
    image = DATA_JSON["site"]["url"] + "/" + p["thumb"]["src"]
    alternates = (
        f"""
  <link rel="alternate" hreflang="en" href="{url}?lang=en" />
  <link rel="alternate" hreflang="ko" href="{url}?lang=ko" />
  <link rel="alternate" hreflang="x-default" href="{url}" />"""
        if bilingual else ""
    )
    return software_space(
        f"""
  <meta property="og:title" content="{html.escape(title)}" />
  <meta property="og:description" content="{html.escape(desc)}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{image}" />
  <link rel="canonical" href="{url}" />{alternates}"""
    ) + json_ld(project_ld(p, url, desc))


def render_channels() -> str:
    """홈 연락 칸: 앱마다 연 인스타 · 스레드 계정(D123). 사이트 → 인스타 연결."""
    rows = []
    for p in apps():
        if not p.get("instagram"):
            continue
        ig, th, slug = p["instagram"], p.get("threads"), p["slug"]
        links = [f'<a href="https://www.instagram.com/{ig}/" target="_blank" rel="noopener" data-ga="channel_open" data-ga-place="home" data-ga-label="instagram_{slug}">Instagram @{ig}</a>']
        if th:
            links.append(f'<a href="https://www.threads.com/@{th}" target="_blank" rel="noopener" data-ga="channel_open" data-ga-place="home" data-ga-label="threads_{slug}">Threads @{th}</a>')
        rows.append(f'<li><span class="contact__app">{p["name"]}</span> ' + ' · '.join(links) + '</li>')
    return '<ul class="contact__channels">' + ''.join(rows) + '</ul>'


def home_values() -> dict:
    live, making = counts()
    updated = DATA_JSON.get("updated", "")
    return {
        "hero-status": "마지막 업데이트 " + updated.replace("-", "."),
        "work-list": render_work_list(),
        "hero-cast": render_hero_cast(),
        "experience": render_experience(),
        "game-list": render_game_list(),
        "channels": render_channels(),
        "jsonld": json_ld({
            "@graph": [
                {"@type": "WebSite", "name": f"{DATA_JSON['site']['owner']} 포트폴리오", "url": DATA_JSON["site"]["url"] + "/", "inLanguage": "ko"},
                {**person_ld(), "description": "앱을 만들고, 혼자 운영합니다.",
                 "alumniOf": {"@type": "CollegeOrUniversity", "name": "연세대학교"},
                 "owns": [{"@type": "MobileApplication", "name": p["name"], "url": f"{DATA_JSON['site']['url']}/{p['slug']}/"} for p in apps()]},
            ]
        }).strip("\n"),
        "description": (
            f"앱을 만들고, 혼자 운영합니다. iOS 앱 {live}개 출시, {making}개 개발 중. "
            "기획·디자인·개발·출시를 혼자 하고, 왜 그렇게 만들었는지 앱마다 적어 둡니다."
        ),
    }


# ---------------------------------------------------------------- apply
ATTR_RE = re.compile(r'((?:href|src)=")([^"]+)(")')


def update_version_queries(content: str) -> str:
    """`?v=`가 이미 붙은 로컬 자산과 스타일시트는 내용 해시로 맞춘다.

    새로 붙이지는 않는다(캐시 무효화가 필요 없는 자산까지 주소가 바뀌면 diff만 커진다).
    스타일시트는 항상 붙인다 — site.css는 거의 모든 변경에 딸려 오기 때문.
    """

    def repl(match: re.Match) -> str:
        value = match.group(2)
        base = value.split("?")[0]
        if value.startswith(("http", "//", "data:", "mailto:", "#")):
            return match.group(0)
        if not base.startswith(("./", "../")) and not base.startswith("assets/"):
            return match.group(0)
        target = ROOT / base.lstrip("./")
        if not target.is_file():
            return match.group(0)
        keep = base.endswith(".css") or "?v=" in value
        if not keep:
            return match.group(0)
        return f"{match.group(1)}{base}?v={file_hash(target)}{match.group(3)}"

    return ATTR_RE.sub(repl, content)


INDEX_PAGES = ["", "tailbite/", "wilty/", "ghost-orchard/", "pushup-dwarf/", "dotstudio/"]


def static_files() -> dict:
    """검색엔진 · AI가 읽는 파일 세 개(SEO · GEO). 모두 projects.json에서 만든다."""
    base, updated = DATA_JSON["site"]["url"], DATA_JSON.get("updated", "")
    urls = "".join(f"  <url><loc>{base}/{page}</loc><lastmod>{updated}</lastmod></url>\n" for page in INDEX_PAGES)
    sitemap = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    robots = f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n"
    lines = [f"# {DATA_JSON['site']['owner']} ({DATA_JSON['site'].get('ownerEn')})", "",
             "> 앱을 만들고, 혼자 운영합니다. 기획·디자인·개발·출시를 혼자 하고, 왜 그렇게 만들었는지 앱마다 적어 둡니다.", "",
             f"마지막 업데이트: {updated}", "", "## 앱", ""]
    for p in DATA_JSON["projects"]:
        state = {"live": f"App Store 출시, v{p.get('version')}", "building": "개발 중", "design": "기획·디자인 중", "operating": "운영 중"}.get(p["status"], p["status"])
        lines.append(f"- [{p['name']}]({base}/{p['slug']}/): {state}. {p['summary']}")
    lines += ["", "## 연락", "", f"- 메일: {DATA_JSON['site']['email']}"]
    return {"sitemap.xml": sitemap, "robots.txt": robots, "llms.txt": "\n".join(lines) + "\n"}


def apply_markers(content: str, values: dict) -> tuple[str, list[str]]:
    missing = []

    def repl(match: re.Match) -> str:
        key = f"{match.group(1)}:{match.group(2)}"
        if key in values:
            return f"<!-- meta:{key} -->{values[key]}<!-- /meta:{key} -->"
        missing.append(key)
        return match.group(0)

    content = MARKER_RE.sub(repl, content)

    def attr_repl(match: re.Match) -> str:
        tag = match.group(0)
        key = match.group(2)
        if key not in values:
            missing.append(key)
            return tag
        if match.group(1) == "meta":
            return CONTENT_RE.sub(f'content="{html.escape(values[key])}"', tag, count=1)
        return HREF_RE.sub(f'href="{values[key]}"', tag, count=1)

    content = META_ATTR_RE.sub(attr_repl, content)
    return content, missing


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="바뀔 것이 있으면 1을 돌려준다")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()

    global DATA_JSON
    DATA_JSON = json.loads(DATA.read_text(encoding="utf-8"))

    home = {f"home:{k}": v for k, v in home_values().items()}
    details = {
        p["slug"]: {f"{p['slug']}:{k}": v for k, v in detail_values(p).items()}
        for p in DATA_JSON["projects"]
    }

    changed, problems = [], []
    for path in sorted(ROOT.glob("**/*.html")):
        if ".git" in path.parts:
            continue
        rel = path.relative_to(ROOT)
        original = path.read_text(encoding="utf-8")
        values = dict(home)
        values.update(details.get(path.parent.name, {}) if path.parent != ROOT else {})
        content, missing = apply_markers(original, values)
        content = update_version_queries(content)
        for key in missing:
            problems.append(f"{rel}: 마커 값을 찾을 수 없음 → {key}")
        if content != original:
            changed.append(str(rel))
            if not args.check:
                path.write_text(content, encoding="utf-8")

    for rel, body in static_files().items():
        path = ROOT / rel
        if not path.exists() or path.read_text(encoding="utf-8") != body:
            changed.append(rel)
            if not args.check:
                path.write_text(body, encoding="utf-8")

    if problems:
        print("\n".join(problems))
    if changed:
        verb = "바뀔 파일" if args.check else "갱신"
        print(f"{verb} {len(changed)}개: " + ", ".join(changed))
    elif not problems and not args.quiet:
        print("이미 최신입니다.")

    if args.check and (changed or problems):
        return 1
    return 1 if problems else 0


DATA_JSON: dict = {}


if __name__ == "__main__":
    sys.exit(main())
