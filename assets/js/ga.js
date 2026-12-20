/* GA4 설치 — 측정 ID는 수업 사이트와 같은 것을 쓴다(D77).
 * 다른 사이트와 섞이므로 보고서에서는 '호스트 이름'으로 이 사이트만 거른다.
 * ?internal=1 로 한 번 연 기기 · 브라우저는 GA4를 아예 불러오지 않는다(?internal=0 으로 해제).
 */
(function () {
  var ID = 'G-NEMT8REKHH';
  var internal = false;
  try {
    var m = /(?:\?|&)internal=([01])(?:&|$)/.exec(window.location.search);
    if (m) window.localStorage.setItem('ga-internal', m[1]);
    internal = window.localStorage.getItem('ga-internal') === '1';
  } catch (e) {
    internal = /(?:\?|&)internal=1(?:&|$)/.test(window.location.search);
  }
  if (internal) return;
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag('js', new Date());
  window.gtag('config', ID);
})();
