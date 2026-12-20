/* GA4 이벤트 브리지 — 김재현 포트폴리오
 *
 * 이 파일은 이벤트 이름만 준비해 두고, 실제 전송은 ga.js가 불러온 GA4(gtag)가 한다.
 * 측정 ID는 ga.js에 있다(G-NEMT8REKHH, D77). gtag가 없으면 아무 것도 보내지 않는다.
 *
 * 붙이는 방법
 *   <head>에 ga.js를 먼저 두고 이 파일을 그 뒤에 둔다.
 *   그러면 아래 data-ga 속성이 자동으로 이벤트가 된다.
 *
 * 이벤트 이름 (기획 A · B의 KPI와 1:1)
 *   contact_open  : 메일 문의 열기 (주 행동)
 *   channel_open  : 인스타 · 스레드 · Figma로 이동 (보조, label = instagram_<slug> 등)
 *   lang_switch   : 앱 상세의 한국어 · 영어 버튼
 *   project_open  : 프로젝트 상세로 이동
 *   case_read     : 앱 상세의 '정한 것' 칸이 화면에 50% 이상 보임 (data-ga-view)
 *
 * 규칙
 *   - 내부 이동(같은 사이트 안 앵커 · 페이지)에는 UTM을 붙이지 않는다. 위 이벤트로만 잰다.
 *   - 유입은 링크 쪽에서 UTM으로 구분한다.
 *       인스타 프로필  /mars · /spookie → ?utm_source=instagram&utm_medium=bio&utm_campaign=pushtomars_prelaunch|spookie_prelaunch&utm_content=bio
 *       스레드 프로필  /mars?utm_source=threads&utm_medium=bio&utm_campaign=<앱>_prelaunch&utm_content=bio
 *       스레드 글      /mars?utm_source=threads&utm_medium=post&utm_campaign=<앱>_prelaunch&utm_content=post_01, post_02 …
 *       네이버 블로그  ?utm_source=naver_blog
 *       직접 보낸 링크 ?utm_source=direct_share
 *   - 내 기기에서 확인할 때만 ?internal=1 을 붙인다. 아래 코드가 그 접속을 이벤트에서 뺀다.
 */
(function () {
  // ?internal=1 로 한 번 열면 이 기기 · 브라우저는 계속 본인 접속으로 본다(?internal=0 으로 해제)
  var isInternal = false;
  try {
    var m = /(?:\?|&)internal=([01])(?:&|$)/.exec(window.location.search);
    if (m) window.localStorage.setItem('ga-internal', m[1]);
    isInternal = window.localStorage.getItem('ga-internal') === '1';
  } catch (e) {
    isInternal = /(?:\?|&)internal=1(?:&|$)/.test(window.location.search);
  }

  function send(name, params) {
    if (isInternal) return;
    if (typeof window.gtag !== 'function') return;
    window.gtag('event', name, params || {});
  }

  document.addEventListener('click', function (event) {
    var el = event.target.closest ? event.target.closest('[data-ga]') : null;
    if (!el) return;
    send(el.getAttribute('data-ga'), {
      place: el.getAttribute('data-ga-place') || 'unknown',
      label: el.getAttribute('data-ga-label') || '',
      page_location: window.location.pathname
    });
  });

  // 사례·측정 영역 도달 (2차 KPI: 목록에서 사례 칸까지 내려온 비율)
  var targets = document.querySelectorAll('[data-ga-view]');
  if (!targets.length || !('IntersectionObserver' in window)) return;
  var seen = {};
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting || seen[entry.target.id]) return;
      seen[entry.target.id] = true;
      send(entry.target.getAttribute('data-ga-view'), { label: entry.target.id });
    });
  }, { threshold: 0.5 });
  targets.forEach(function (target) { io.observe(target); });
})();
