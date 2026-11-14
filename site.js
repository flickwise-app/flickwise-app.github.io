// Castflow website: the subtitles on the hero TV, and the "as it is or converted" picker.
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Hero TV: lines from the demo film "The Long Coast", shown like a subtitle track.
  var cues = [
    ['潮水每日漲兩次，日日如是。', 'The tide comes in twice a day, every day.'],
    ['你祖父以前就在這裡捕魚。', 'Your grandfather used to fish right here.'],
    ['等太陽下山，我們就回家。', 'When the sun goes down, we head home.'],
    ['明天還會再來嗎？', 'Will we come back tomorrow?'],
    ['每一天都會。', 'Every single day.']
  ];
  var box = document.querySelector('.tv-cue');
  var mode = 'both', i = 0, timer = null;
  function render() {
    if (!box) return;
    var c = cues[i];
    box.innerHTML = '';
    if (mode === 'off') return;
    if (mode === 'both') { var z = document.createElement('span'); z.className = 'zh'; z.lang = 'zh-Hant'; z.textContent = c[0]; box.appendChild(z); }
    var e = document.createElement('span'); e.lang = 'en'; e.textContent = c[1]; box.appendChild(e);
  }
  function next() {
    if (reduce) return;
    box.classList.add('out');
    setTimeout(function () { i = (i + 1) % cues.length; render(); box.classList.remove('out'); }, 380);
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
