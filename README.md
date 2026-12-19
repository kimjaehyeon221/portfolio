# Portfolio — 김재현

앱을 만들고 혼자 운영하는 사람의 포트폴리오. iOS 앱 2종을 출시했고 2종을 더 만들고 있습니다.

- 라이브: https://portfolio-eight-ruddy-no3rqznign.vercel.app/
- GitHub Pages: https://kimjaehyeon221.github.io/portfolio/

## 구조

```
index.html                 메인 — 히어로(앱 캐릭터 4마리) + 작업 + 소개 + 경력 + 연락
ghost-orchard/index.html   유령 과수원 (출시)
pushup-dwarf/index.html    푸시업 드워프 (출시)
tailbite/index.html        Push to Mars (개발 중 · 계속 업데이트)
wilty/index.html           Spookie (기획·디자인 중 · 계속 업데이트)
dotstudio/index.html       도트스튜디오 (1인 사업자)
hundred-tower/index.html   예전 주소 → tailbite 로 이동

assets/data/projects.json  앱·경력의 유일한 데이터 원천
tools/sync_meta.py         JSON → 페이지 반영 (상태·버전·링크·화면·진행 기록)
tools/verify.py            배포 전 검사 (링크·파일·금지 문구·마커 동기화)
assets/css/site.css        유일한 스타일시트 (디자인 기준: DESIGN.md)
docs/COPY.md               연락·CTA 문구 규칙과 참고 사이트
assets/js/analytics.js     GA4 이벤트 브리지
assets/img/                썸네일 · 히어로 · 스크린샷 · 도면
```

## 앱 상태를 바꿀 때 — JSON만 고친다

페이지 HTML에 박힌 상태·버전·개수 문장은 손으로 고치지 않는다.
`assets/data/projects.json`을 고치고 두 스크립트를 돌리면 아래가 한 번에 바뀐다.

- 홈: 히어로 태그·상태 문장·첫 화면 캐릭터(앱마다 대표 캐릭터 1마리 + 한 마디, 목록 썸네일과 다른 파일), 작업 목록(정렬·썸네일·메타), 경력 목록, meta description
- 상세: 날짜 줄, 메타 줄, App Store·Figma 링크 pill, 기간·단계, 지금·다음, 화면 캡션, 진행 기록, og·canonical
- `?v=` 캐시 값(파일 해시)

```bash
python3 tools/sync_meta.py          # 반영
python3 tools/sync_meta.py --check  # 바뀔 것이 있으면 1 (배포 전 확인)
python3 tools/verify.py             # 링크 200 · 파일 · 금지 문구 · 동기화 전부 검사
```

### Push to Mars · Spookie — 계속 바뀌는 두 앱

이 둘은 버전·화면·출시 상태가 계속 움직인다. 그래서 바뀌는 값은 전부 JSON에 있고, 페이지에는 마커로 감싼 자리만 있다.

| 하려는 일 | JSON에서 고칠 곳 |
| --- | --- |
| 상태 바꾸기 (`building` → `beta` → `live`) | `status`, `version`, `releasedAt` |
| 스크린샷 교체·추가 | `screens[]` (`src`, `alt`, `caption`, `state`) — 파일은 `assets/img/`에 같은 이름으로 |
| 새 소식 한 줄 | `progress[]` 맨 위에 `{date, text}` 추가 |
| 지금·다음 문장 | `nowExtra`, `next` |
| Figma 주소 | `figmaUrl` |
| 도면·큰 그림 | `blueprints[]` |

- 상태 어휘는 `statusCopy`에 있다. `live` · `beta` · `building` · `design` · `operating` · `working` · `paused`.
  문구는 표에서 자동으로 나오므로, 표 밖의 설명이 필요하면 `nowExtra`에 한 줄만 쓴다.
- `status`를 `live`로 바꾸면 목록 정렬·배지·점·링크 pill이 같이 바뀐다. 손으로 빼먹을 자리가 없다.
- 출시 상태(`live`/`beta`)인데 `storeUrl`·`version`·`releasedAt`이 비면 `verify.py`가 실패한다.
- 금지 문구(`forbiddenPhrases`)는 JSON에 있다. "아직 없", "출시일도 안 정했", "성과 숫자를 안 써요" 같은
  문장이 다시 들어오면 배포 전 검사에서 걸린다.

### 스크린샷 규칙

- 경로: `assets/img/shot-{slug}-{n}.png` 또는 `assets/img/{slug}/{n}-{state}.png`
- `state: design`이면 "Figma 시안" 화면, `live`면 "App Store에 올라간 화면"으로 읽힌다.
  출시하면 파일만 바꾸고 `state`를 `live`로 고친다. 캡션 문장은 JSON에서 고친다.

## 원칙

- 폰트는 Pretendard 하나, 숫자·메타만 시스템 모노.
- 섹션은 4개(작업·소개·경력·연락)이고 내비 항목과 1:1로 맞춘다.
- 작업 섹션에는 앱만 둔다. 사업(도트스튜디오)은 `경력`에 두고 상세로 링크한다. 근무처는 이름 · 업무를 싣지 않고 `career`에 한 줄만 둔다(상세 페이지 없음).
- 목록 순서는 상태 순서(출시 → 시험 → 개발 → 디자인)다. JSON이 정하고 코드가 정렬한다.
- 액센트는 '지금 쓸 수 있는 것' 점과 링크 호버에만. 의미 없는 강조는 쓰지 않는다.
- 콘텐츠 노출을 JS에 맡기지 않는다. 스크롤 등장 애니메이션 없음.
- 숫자는 저장소에서 확인한 값만 쓴다. 확인하지 않은 체험담은 쓰지 않는다.

## 상세 페이지 형식

히어로 → 요약 → 만든 이유 → 정한 것 → (도면) → 화면 → 지금(최근·처음·배운 것·다음·진행 기록).

번호 배지 대신 12px 라벨을 쓰고, 출시하지 않은 앱은 상태 어휘로만 표시하며 확인되지 않은 성과 숫자를 쓰지 않는다.

## 남은 일

- [ ] GA4 측정 ID 발급 → 각 페이지 `<head>`에 gtag 스니펫 추가 (analytics.js는 준비됨)
- [ ] 프로젝트용 인스타그램 계정 개설 → 앱 페이지 '채널' 한 줄 (빈 자리는 만들지 않음)
- [ ] Push to Mars TestFlight 진입 시 `status: beta`, 출시 시 `live`로 JSON만 고치기

## 로컬에서 보기

```bash
python3 -m http.server 8000
# http://localhost:8000
```

## 언어 (D125)

- 홈과 나머지 페이지는 한국어다. 앱 상세 두 쪽(`/tailbite/` · `/wilty/`)만 영어가 기본이고, 머리말의 버튼으로 한국어 · 영어를 바꾼다.
- 한국어로 열리는 경우: 주소에 `?lang=ko`, 같은 탭에서 이미 한국어를 고름, 같은 사이트의 한국어 페이지(홈)에서 넘어옴. 인스타용 짧은 주소 `/mars` · `/spookie`는 항상 영어로 넘긴다. 규칙은 `assets/js/lang.js`.
- 영어로 바뀌는 값(상태 · 캡션 · 진행 기록)은 `projects.json`의 `en`과 `statusCopyEn`에 있고, `sync_meta.py`가 `en-*` 마커를 채운다. 본문 문단은 페이지 안 `<div data-l="en">`에 직접 쓴다. 한국어 문단을 고치면 영어 문단도 같이 고친다.
