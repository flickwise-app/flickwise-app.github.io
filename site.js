// Castflow website: the subtitles on the hero TV, and the "as it is or converted" picker.
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Hero TV: lines from the demo film "The Long Coast", in the page's language ("own") or as the AI
  // track makes them (Chinese above English). The page gives them in data-cues.
  var tv = document.querySelector('.tv');
  var data = tv ? JSON.parse(tv.dataset.cues) : { own: [], ai: [] };
  var box = document.querySelector('.tv-cue');
  var mode = 'own', i = 0, timer = null;
  function render() {
    if (!box) return;
    box.innerHTML = '';
    if (mode === 'off') return;
    var lines = mode === 'ai' ? data.ai[i] : [data.own[i]];
    lines.forEach(function (text, n) {
      var el = document.createElement('span');
      if (mode === 'ai') { var zh = document.documentElement.lang === 'zh-Hans' ? 'zh-Hans' : 'zh-Hant'; el.lang = n === 0 ? zh : 'en'; if (n === 0) el.className = 'zh'; }
      el.textContent = text;
      box.appendChild(el);
    });
  }
  function next() {
    if (reduce) return;
    box.classList.add('out');
    setTimeout(function () { i = (i + 1) % data.own.length; render(); box.classList.remove('out'); }, 380);
  }
  if (box) {
    render();
    if (!reduce) timer = setInterval(next, 3600);
    document.querySelectorAll('.track button').forEach(function (b) {
      b.addEventListener('click', function () {
        mode = b.dataset.mode;
        document.querySelectorAll('.track button').forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
        render();
      });
    });
    // Don't keep changing lines while the TV is off screen or the tab is hidden.
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { clearInterval(timer); timer = null; } else if (!reduce && !timer) { timer = setInterval(next, 3600); }
    });
  }

  // "As it is, or converted": what Castflow does with a file for a screen. Text comes from the page
  // (data-* on the .route element) so each language keeps its own words.
  var route = document.querySelector('.route');
  if (route) {
    var out = route.querySelector('.result');
    var t = JSON.parse(route.dataset.text);
    function update() {
      var f = route.querySelector('input[name=file]:checked').value;
      var s = route.querySelector('input[name=screen]:checked').value;
      var r = t.rules[f + '/' + s] || t.rules[f + '/*'];
      out.querySelector('.badge').className = 'badge ' + (r[0] === 'as-is' ? 'as-is' : 'convert');
      out.querySelector('.badge').textContent = r[0] === 'as-is' ? t.asIs : t.convert;
      out.querySelector('.what').textContent = r[1];
      out.querySelector('.how').textContent = r[2];
    }
    route.addEventListener('change', update);
    update();
  }
})();
