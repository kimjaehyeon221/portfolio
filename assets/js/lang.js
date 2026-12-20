/* 언어 고르기 — 앱 상세 페이지(Push to Mars · Spookie) 전용 (D125)
 *
 * 기본은 영어다(인스타 · 스레드에서 오는 외국 방문자). 한국어로 바뀌는 경우:
 *   1) 주소에 ?lang=ko            (가장 먼저 본다. ?lang=en 도 같다)
 *   2) 이 탭에서 이미 고른 언어   (sessionStorage)
 *   3) 같은 사이트의 한국어 페이지(홈 등)에서 넘어온 경우
 *   4) 브라우저 언어가 한국어인 경우
 * <head>에서 바로 실행해 글자가 깜박이지 않게 한다. 스크립트가 꺼져 있으면 영어로 보인다.
 */
(function () {
  var root = document.documentElement;
  var KEY = 'detail-lang';

  function pick() {
    var m = /[?&]lang=(en|ko)(?:&|$)/.exec(window.location.search);
    if (m) return m[1];
    try {
      var saved = window.sessionStorage.getItem(KEY);
      if (saved === 'en' || saved === 'ko') return saved;
    } catch (e) { /* 저장소를 못 쓰면 넘어간다 */ }
    try {
      var ref = document.referrer ? new URL(document.referrer) : null;
      // /mars · /spookie 는 인스타용 짧은 주소라 같은 사이트여도 영어로 둔다
      if (ref && ref.host === window.location.host && !/\/(mars|spookie)\/?$/.test(ref.pathname)) return 'ko';
    } catch (e) { /* 옛 브라우저 */ }
    // 브라우저 언어가 한국어면 한국어로 시작한다 (그 밖에는 기본값인 영어)
    if (/^ko\b/i.test(window.navigator.language || '')) return 'ko';
    return root.getAttribute('data-default-lang') || 'en';
  }

  function apply(lang) {
    root.setAttribute('data-lang', lang);
    root.setAttribute('lang', lang);
    var title = root.getAttribute('data-title-' + lang);
    if (title) document.title = title;
    try { window.sessionStorage.setItem(KEY, lang); } catch (e) { /* 무시 */ }
  }

  apply(pick());

  document.addEventListener('click', function (event) {
    var button = event.target.closest ? event.target.closest('[data-lang-toggle]') : null;
    if (!button) return;
    apply(root.getAttribute('data-lang') === 'ko' ? 'en' : 'ko');
  });
})();
