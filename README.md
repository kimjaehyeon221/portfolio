# Portfolio — 김재현

기획하고, 만들고, 직접 파는 사람의 포트폴리오. iOS 앱 2종을 출시했고 2종을 더 만들고 있습니다.

- 라이브: https://portfolio-eight-ruddy-no3rqznign.vercel.app/
- GitHub Pages: https://kimjaehyeon221.github.io/portfolio/

## 구조

```
index.html                 메인 — 히어로 + 작업 + 소개 + 경력 + 연락
ghost-orchard/index.html   유령 과수원 (출시)
pushup-dwarf/index.html    푸시업 드워프 (출시)
tailbite/index.html        Tailbite (개발 중)
wilty/index.html           Wilty (기획·디자인 중)
dotstudio/index.html       도트스튜디오 (1인 사업자)
jg-edu/index.html          제이지에듀 (재직)
hundred-tower/index.html   예전 주소 → tailbite 로 이동
assets/css/site.css        유일한 스타일시트 (디자인 기준: DESIGN.md)
assets/js/analytics.js     GA4 이벤트 브리지
assets/img/                썸네일 · 히어로 · 스크린샷
```

## 원칙

- 폰트는 Pretendard 하나, 숫자·메타만 시스템 모노.
- 섹션은 4개(작업·소개·경력·연락)이고 내비 항목과 1:1로 맞춘다.
- 액센트는 '운영 중' 점과 링크 호버에만. 의미 없는 강조(밑줄 바·색 숫자·배지)는 쓰지 않는다.
- 콘텐츠 노출을 JS에 맡기지 않는다. 스크롤 등장 애니메이션 없음.
- 채널(스레드·인스타)은 앱별로 운영하고, 각 앱 페이지의 '채널' 블록이 그 자리다.

## 상세 페이지 형식

요약 → 과정(문제·역할·판단·지금·배운 점) → 기능/규칙 → 디테일 → (앱이면) 채널.
번호 배지 대신 12px 라벨을 쓰고, 출시하지 않은 앱은 "개발 중"으로 표시하며 성과 숫자를 쓰지 않는다.

## 남은 일

- [ ] 앱 전용 스레드 핸들 확정 → 각 앱 페이지 '채널' 블록에 실제 링크 추가 (지금은 플레이스홀더 링크 없음)
- [ ] Tailbite·Wilty 이미지는 Figma 시안. 실제 화면이 나오면 `assets/img/` 교체 + HTML `?v=` 올리기
- [ ] GA4 측정 ID 연결 후 유입 확인

## 로컬에서 보기

```bash
python3 -m http.server 8000
# http://localhost:8000
```
