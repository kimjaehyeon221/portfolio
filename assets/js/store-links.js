/* App Store 링크 — 출시 전에는 배지를 누르면 출시 예정 안내를 띄운다. */
window.STORE_LINKS = {
  tailbite: '', // Push to Mars
  wilty: ''     // Spookie
};

(function () {
  function run() {
    var nodes = document.querySelectorAll('[data-store-badge]');
    for (var i = 0; i < nodes.length; i++) {
      (function (box) {
        var slug = box.getAttribute('data-store-badge');
        var url = window.STORE_LINKS[slug];
        var badge = box.querySelector('.store-badge__link');
        if (!badge) return;
        if (url) {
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
          return;
        }
        /* 출시 전: 배지를 누르면 배지 아래에 출시 예정 안내가 잠깐 뜬다. */
        badge.setAttribute('role', 'button');
        badge.setAttribute('tabindex', '0');
        var hideTimer = null;
        function showToast() {
          box.classList.add('is-noted');
          clearTimeout(hideTimer);
          hideTimer = setTimeout(function () { box.classList.remove('is-noted'); }, 3200);
        }
        badge.addEventListener('click', showToast);
        badge.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); showToast(); }
        });
      })(nodes[i]);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();
})();
