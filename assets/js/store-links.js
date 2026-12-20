/* App Store 링크 — 앱 상세 두 쪽(Push to Mars · Spookie) 히어로의 공식 배지 (D-badge)
 *
 * 출시해서 주소가 생기면 아래 값 한 줄만 채운다. 예) tailbite: 'https://apps.apple.com/app/id0000000000'
 * 빈 값이면 배지는 비활성(링크 없음 · 흐리게)으로 보이고 "추후 공개" 문구가 붙는다.
 * 주소가 들어가면 배지가 링크로 바뀌고 안내 문구는 사라진다. 배지 그림은 스크립트 없이도 보인다.
 */
window.STORE_LINKS = {
  tailbite: '', // Push to Mars
  wilty: ''     // Spookie
};

(function () {
  function run() {
    var nodes = document.querySelectorAll('[data-store-badge]');
    for (var i = 0; i < nodes.length; i++) {
      var box = nodes[i];
      var slug = box.getAttribute('data-store-badge');
      var url = window.STORE_LINKS[slug];
      if (!url) continue;
      var badge = box.querySelector('.store-badge__link');
      var a = document.createElement('a');
      a.className = 'store-badge__link';
      a.href = url;
      a.target = '_blank';
      a.rel = 'noopener';
      a.setAttribute('data-ga', 'store_open');
      a.setAttribute('data-ga-place', 'detail');
      a.setAttribute('data-ga-label', 'appstore_' + slug);
      while (badge.firstChild) a.appendChild(badge.firstChild);
      var imgs = a.querySelectorAll('img');
      for (var k = 0; k < imgs.length; k++) imgs[k].alt = imgs[k].alt.replace(/\s*\((coming soon|추후 공개)\)$/, '');
      badge.parentNode.replaceChild(a, badge);
      var notes = box.querySelectorAll('.store-badge__note');
      for (var j = 0; j < notes.length; j++) notes[j].parentNode.removeChild(notes[j]);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();
})();
