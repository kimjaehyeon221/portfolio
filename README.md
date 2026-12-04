# Portfolio — 김재현

기획하고, 만들고, 직접 파는 사람의 포트폴리오 사이트. iOS 앱 2종을 출시했고 2종을 더 만들고 있습니다.

- GitHub Pages: https://kimjaehyeon221.github.io/portfolio/
- Vercel: https://portfolio-eight-ruddy-no3rqznign.vercel.app/ (브랜치 push 시 자동 배포)
- 올해 작업: 유령 과수원(iOS 출시) · 푸시업 드워프(iOS 출시) · Tailbite(개발 중) · Wilty(기획·디자인 중) · 도트스튜디오(1인 사업자) · 제이지에듀(AI PM)

## 구조

```
index.html                 메인 (첫 화면·가치제안 + Projects + About + Skills + Channel + Experience + Contact)
ghost-orchard/index.html   유령 과수원
pushup-dwarf/index.html    푸시업 드워프
tailbite/index.html        Tailbite (개발 중)
wilty/index.html           Wilty (기획·디자인 중)
hundred-tower/index.html   예전 주소 → tailbite 로 이동
dotstudio/index.html       도트스튜디오
jg-edu/index.html          제이지에듀
assets/css/style.css       스타일 (기본 컴포넌트)
assets/css/elevate.css     디자인 기준 레이어 — DESIGN.md의 토큰·히어로·섹션·목록 (style.css 뒤에 로드)
assets/js/motion.js        스크롤 등장 애니메이션
assets/js/analytics.js     GA4 이벤트 브리지 (data-ga → gtag). 측정 ID 넣기 전엔 아무 것도 보내지 않음
DESIGN.md                  디자인 기준 (레퍼런스 16곳 · Refero 토큰 · 접근성 · 유지·수정 조건)
assets/img/                썸네일 · 히어로 · 스크린샷
docs/channel-utm.md        스레드·사이트 링크와 UTM 규칙
```

## 프로젝트 페이지 형식

모든 프로젝트는 같은 순서를 씁니다 — 문제(Problem) → 역할(Role) → 판단(Decision) → 현재 상태(Status) → 배운 점(Lesson).
`flow-steps` 블록으로 적고, 출시하지 않은 앱은 “개발 중”으로 표시하며 성과 숫자를 쓰지 않습니다.

## 고칠 곳 (TODO)

- [ ] 스레드 핸들: `@threads_handle` 플레이스홀더를 실제 핸들로. 자세한 규칙은 `docs/channel-utm.md`.
- [ ] 인스타그램 핸들: `index.html` 의 `계정 준비 중` 자리.
- [ ] Tailbite·Wilty 이미지는 Figma 시안입니다. 실제 화면이 나오면 `assets/img/` 교체.
- [ ] GA4 연결 후 UTM 유입 확인.
- [ ] 이미지를 바꿀 때는 HTML의 `?v=` 숫자도 같이 올려야 브라우저 캐시에 옛 이미지가 남지 않음.

## 로컬에서 보기

```bash
python3 -m http.server 8000
# http://localhost:8000
```
