# Portfolio — 김재현

데이터 · AI · 공간 감도로 아이디어를 실제 프로덕트까지 만드는 김재현의 포트폴리오 사이트.

- 라이브: https://kimjaehyeon221.github.io/portfolio/
- 올해 작업: 유령 과수원(iOS), 푸시업 드워프(iOS), 백 층의 탑(개발 중), 도트스튜디오(1인 사업자), 제이지에듀(AI PM)

## 구조

```
index.html                 메인 (Cover + Projects + Skills + Contact)
ghost-orchard/index.html   유령 과수원
pushup-dwarf/index.html    푸시업 드워프
hundred-tower/index.html   백 층의 탑
dotstudio/index.html       도트스튜디오
jg-edu/index.html          제이지에듀
assets/css/style.css       스타일 (레퍼런스: phsoft-ai/portfolio 톤)
assets/js/motion.js        스크롤 등장 애니메이션
assets/img/                썸네일 · 히어로 · 스크린샷
```

## 고칠 곳 (TODO)

- [ ] 인스타그램 핸들: `index.html` 의 `<!-- TODO: 디마 과제용 인스타그램 핸들 -->` 자리. 정해지면 `계정 준비 중` 글자를 링크로 바꾸기.
- [ ] 앱 스크린샷은 App Store 공개 이미지에서 잘라 만들었음. 앱 화면이 바뀌면 `assets/img/` 도 교체.
- [ ] 이미지를 바꿀 때는 HTML의 `?v=` 숫자도 같이 올려야 브라우저 캐시에 옛 이미지가 남지 않음.

## 로컬에서 보기

```bash
python3 -m http.server 8000
# http://localhost:8000
```
