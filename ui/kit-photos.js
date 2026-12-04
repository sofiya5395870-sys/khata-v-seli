/* Поки знімка немає — на його місці стоїть підписаний прямокутник.

   Те саме правило, що й у вайрфреймах (wireframes/wire-hifi.js): краще
   чесне «місце для фото» з підписом, ніж битий значок або чужий кадр.
   Підпис береться з alt — з того, що на знімку мало бути. Тут він не
   вигадується, він уже написаний у розмітці.

   Коли файли з'являться у visuals/, скрипт не зробить нічого: він чіпає
   лише ті зображення, які не завантажились. */
(function () {
  'use strict';

  function swap(img) {
    if (!img.parentNode) return;
    var round = img.classList.contains('k-portrait');
    var box = document.createElement('p');
    box.className = img.className;   /* успадковує розмір і форму кадру */
    box.classList.add('k-shot-missing');
    box.classList.add(round ? 'k-shot-missing--round' : 'k-shot-missing--box');

    if (round) {
      /* Портрет підписаний сусіднім рядком — ім'я стоїть поруч у
         figcaption або в заголовку панелі. Другий раз його читати не
         треба, тож кружок тут суто декоративний. */
      box.setAttribute('aria-hidden', 'true');
    } else {
      box.textContent = img.getAttribute('alt') || 'місце для фото';
    }
    img.parentNode.replaceChild(box, img);
  }

  /* Помилки завантаження не спливають — ловимо на фазі перехоплення. */
  document.addEventListener('error', function (e) {
    if (e.target && e.target.tagName === 'IMG') swap(e.target);
  }, true);

  /* Ті, що вже встигли впасти до того, як скрипт піднявся. */
  function sweep() {
    [].slice.call(document.images).forEach(function (img) {
      if (img.complete && img.naturalWidth === 0) swap(img);
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', sweep);
  } else {
    sweep();
  }
  window.addEventListener('load', sweep);
})();
