/* Ліве меню процесу — єдине джерело правди для всіх сторінок кейсу.
   Сторінка лише каже, на якому вона кроці: <body data-page="03">.
   Щоб додати крок — додати рядок у STEPS нижче, більше ніде.
   Стилі — в assets/sidebar.css. */
(function () {
  'use strict';

  var STEPS = [
    { n: '01', t: 'Ресерч і бенчмарк', href: 'research.html', sub: [
      ['#competitors', 'Конкуренти'],
      ['#language', 'Мова конкурентів'],
      ['#benchmark', 'Бенчмарк'],
      ['#patterns', 'Патерни'],
      ['#conclusions', 'Висновки']
    ] },
    { n: '02', t: 'Персони і JTBD', href: 'personas.html', sub: [
      ['#personas', 'Персони'],
      ['#jobs', 'Джоби'],
      ['#matrix', 'Матриця'],
      ['#audit', 'Перевірка']
    ] },
    { n: '03', t: 'Структура, флоу та навігація', href: 'ia.html', sub: [
      ['#entities', "Об'єкти"],
      ['#screens', 'Екрани'],
      ['#navigation', 'Навігація'],
      ['#trace', 'Трасування'],
      ['#flows', 'Флоу'],
      ['#review', 'Критика']
    ] },
    { n: '04', t: 'Прототипування', href: 'wireframes.html', sub: [
      ['#proto', 'Прототип'],
      ['#rules', 'Правила'],
      ['#screens', 'Екрани'],
      ['#decisions', 'Рішення в макеті']
    ] },
    { n: '05', t: 'Тон оф войс і мікрокопі', href: 'voice.html', sub: [
      ['#market', 'Мова ринку'],
      ['#principles', 'Принципи'],
      ['#words', 'Місцеве слово'],
      ['#dictionary', 'Словник'],
      ['#forbidden', 'Заборонене'],
      ['#microcopy', 'Мікрокопі'],
      ['#inventory', 'Інвентаризація']
    ] },
    { n: '06', t: 'Концепт', href: 'concept.html', sub: [
      ['#main', 'Напрямок'],
      ['#colors', 'Кольори'],
      ['#contrast', 'Контраст'],
      ['#type', 'Шрифти'],
      ['#shape', 'Форма'],
      ['#components', 'Компоненти']
    ] },
    { n: '07', t: 'Збірка UI', href: 'ui/kit.html', sub: [
      ['#chips', 'Смуга чіпів'],
      ['#card', 'Картка оселі'],
      ['#photo', 'Знімки'],
      ['#panel', 'Панелі'],
      ['#portrait', 'Портрет людини'],
      ['#forms', 'Кнопки й поля']
    ] },
    { n: '08', t: 'Design Tokens', href: 'tokens.html', sub: [
      ['#overview', 'Два рівні'],
      ['#primitive', 'Колір'],
      ['#scales', 'Геометрія'],
      ['#semantic', 'Ролі кольору'],
      ['#motion', 'Рух'],
      ['#contrast', 'Контраст'],
      ['#fixes', 'Правки'],
      ['#decision', 'Що відкрито']
    ] },
    { n: '09', t: 'Дизайн-система', href: 'design-system/docs/showcase.html', sub: [
      ['design-system/docs/showcase.html', 'Усі компоненти'],
      ['design-system/docs/patterns.html', 'Патерни'],
      ['design-system/docs/example.html', 'Екран із системи'],
      ['design-system/docs/why.html', 'Чому система така']
    ] },
    { n: '10', t: 'Responsive' },
    { n: '11', t: 'Анімація' },
    { n: '12', t: 'Хендофф' }
  ];

  var FOOT = 'Платформа пошуку тихої оселі в українському селі — для відпочинку, відновлення і зимівлі.';

  /* У вбудованому прототипі панель кейсу не потрібна — вона вже є навколо рамки. */
  if (/[?&]embed/.test(location.search)) return;

  var current = document.body.getAttribute('data-page') || '';
  var base = document.body.getAttribute('data-base') || '';
  var isHome = current === 'home';

  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  /* --- розмітка --- */

  var html = '<a class="skip" href="#main">Перейти до змісту</a>' +
    '<button class="sbtoggle" type="button" aria-expanded="false" aria-controls="sidebar">' +
      '<span aria-hidden="true">☰</span> Меню</button>' +
    '<div class="sbscrim" hidden></div>' +
    '<aside class="sb" id="sidebar">' +
      '<a class="home" href="' + base + 'index.html"' + (isHome ? ' aria-current="page"' : '') + '>' +
        '<b>Хата в селі</b><span>кейс-стаді · UX/UI</span></a>' +
      '<nav aria-label="Кроки процесу">';

  STEPS.forEach(function (s) {
    var on = s.n === current;
    html += '<div class="step' + (on ? ' on' : '') + '">';
    if (s.href) {
      html += '<a href="' + esc(base + s.href) + '"' + (on ? ' aria-current="page"' : '') + '>' +
              '<span class="n">' + esc(s.n) + '</span><span class="t">' + esc(s.t) + '</span></a>';
    } else {
      html += '<span class="dead"><span class="n">' + esc(s.n) + '</span><span class="t">' + esc(s.t) + '</span>' +
              '<span class="sr">, ще не готово</span></span>';
    }
    if (on && s.sub) {
      html += '<ul class="sub">';
      s.sub.forEach(function (p) {
        /* Підпункт — або якір на сторінці кроку ('#flows'), або власна
           сторінка кроку ('design-system/docs/why.html'). Крок 9 розкладений
           на двадцять одну сторінку, і якорем його зміст не описати. */
        var h = p[0].charAt(0) === '#' ? (base ? base + s.href + p[0] : p[0]) : base + p[0];
        /* Хостинг зрізає .html з адреси, тож порівнюємо без розширення. */
        var here = p[0].charAt(0) !== '#' &&
          location.pathname.replace(/\.html$/, '').indexOf('/' + p[0].replace(/\.html$/, '')) ===
          location.pathname.replace(/\.html$/, '').length - p[0].replace(/\.html$/, '').length - 1;
        html += '<li><a href="' + esc(h) + '"' + (here ? ' aria-current="page"' : '') + '>' + esc(p[1]) + '</a></li>';
      });
      html += '</ul>';
    }
    html += '</div>';
  });

  html += '</nav><div class="foot">' + esc(FOOT) + '</div></aside>';

  var holder = document.createElement('div');
  holder.innerHTML = html;
  while (holder.firstChild) document.body.insertBefore(holder.firstChild, document.body.firstChild);

  /* --- поведінка --- */

  /* --- перемикач теми ---
     Стоїть у панелі, а не на вітрині: так тему видно на будь-якому
     екрані, де підключений /tokens.css. Де токенів немає — кнопки теж
     немає: перемикати нічого, і обіцяти людині те, чого не станеться,
     не треба. Тема перевизначає лише ролі кольору, тож сама панель
     кейсу лишається світлою: вона риштування, а не продукт. */

  (function () {
    var root = document.documentElement;
    /* Мало того, щоб токени були підключені: на сторінці має стояти
       щось, що їх читає. Екрани кроку 4 підключають систему пакетом,
       але намальовані ще попереднім шаром, і кнопка на них нічого б не
       перемикала. Кнопка, яка нічого не робить, гірша за її відсутність.
       Тому сторінка просить кнопку сама: data-theme-switch на body. */
    if (!getComputedStyle(root).getPropertyValue('--bg-page').trim()) return;
    if (!document.body.hasAttribute('data-theme-switch')) return;

    var saved = null;
    try { saved = localStorage.getItem('theme'); } catch (e) {}
    if (saved === 'dark') root.setAttribute('data-theme', 'dark');

    var box = document.createElement('div');
    box.className = 'themeswitch';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = 'Темна тема';
    btn.setAttribute('aria-pressed', saved === 'dark' ? 'true' : 'false');
    btn.addEventListener('click', function () {
      var dark = root.getAttribute('data-theme') !== 'dark';
      if (dark) { root.setAttribute('data-theme', 'dark'); }
      else { root.removeAttribute('data-theme'); }
      btn.setAttribute('aria-pressed', dark ? 'true' : 'false');
      try { localStorage.setItem('theme', dark ? 'dark' : 'light'); } catch (e) {}
    });
    box.appendChild(btn);
    var aside = document.getElementById('sidebar');
    var foot = aside && aside.querySelector('.foot');
    if (foot) aside.insertBefore(box, foot);
  })();

  var sb = document.getElementById('sidebar');
  var tg = document.querySelector('.sbtoggle');
  var sc = document.querySelector('.sbscrim');

  function setOpen(open) {
    sb.classList.toggle('open', open);
    sc.classList.toggle('on', open);
    sc.hidden = !open;
    tg.setAttribute('aria-expanded', open ? 'true' : 'false');
  }

  tg.addEventListener('click', function () {
    setOpen(!sb.classList.contains('open'));
  });
  sc.addEventListener('click', function () { setOpen(false); tg.focus(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && sb.classList.contains('open')) { setOpen(false); tg.focus(); }
  });

  var links = [].slice.call(sb.querySelectorAll('.sub a'));
  links.forEach(function (a) { a.addEventListener('click', function () { setOpen(false); }); });
  if (!links.length) return;

  /* підсвітка розділу, в якому людина зараз */
  var secs = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
  function spy() {
    var best = 0;
    secs.forEach(function (s, i) { if (s && s.getBoundingClientRect().top <= 120) best = i; });
    links.forEach(function (a, i) { a.setAttribute('aria-current', i === best ? 'true' : 'false'); });
  }
  window.addEventListener('scroll', spy, { passive: true });
  spy();
})();
