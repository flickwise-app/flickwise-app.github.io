#!/usr/bin/env python3
"""Builds the website pages, one per language, from src/page.html and src/strings.py.

    python3 src/build.py

English goes to index.html at the top; the others to <dir>/index.html (zh/, zh-hans/, ja/, ko/, es/, pt/).
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from strings import LANGS, S  # noqa: E402

BASE = "https://flickwise-app.github.io/"
STORE = "https://apps.apple.com/app/id6823795060"
# The same page with a campaign, so App Store Connect counts downloads that came from this site. mt=12: Mac.
STORE_LINK = "https://apps.apple.com/app/apple-store/id6823795060?pt=129578392&amp;ct=web_home&amp;mt=12"
ICON_FILM = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3.5" y="5" width="17" height="14" rx="2"/><path d="M7.5 5v14M16.5 5v14M3.5 9.5h4M3.5 14.5h4M16.5 9.5h4M16.5 14.5h4"/></svg>'
ICON_DONE = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
ICON_PLAY = '<svg class="ic" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>'
ARROW = '<svg class="arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'
SCREEN_ICONS = [
    '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><rect x="6" y="9" width="36" height="24" rx="3"/><path d="M18 39h12M24 33v6"/></svg>',
    # A smart TV (DLNA): a TV with waves above it.
    '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="15" width="36" height="22" rx="3"/><path d="M18 42h12"/><path d="M18 9a9 9 0 0 1 12 0M21 12a4.5 4.5 0 0 1 6 0"/></svg>',
    '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 32H9a3 3 0 0 1-3-3V11a3 3 0 0 1 3-3h30a3 3 0 0 1 3 3v18a3 3 0 0 1-3 3h-3"/><path d="M24 28l9 12H15z"/></svg>',
    '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="10" y="10" width="28" height="19" rx="2"/><path d="M5 35h38l-2 3H7z"/></svg>',
]


def attr(s):
    """For a value put inside an attribute in single quotes (JSON)."""
    return html.escape(s, quote=True)


def page(code):
    t = S[code]
    up = "../" if t["dir"] else ""
    v = {k: val for k, val in t.items() if isinstance(val, str)}
    v["lang"] = code
    v["up"] = up
    v["alternates"] = "\n".join(
        f'<link rel="alternate" hreflang="{c}" href="{BASE}{S[c]["dir"]}">' for c in LANGS
    ) + f'\n<link rel="alternate" hreflang="x-default" href="{BASE}">'
    current = ' aria-current="page"'
    links = "".join(
        f'<a href="{(up + S[c]["dir"]) or "./"}" lang="{c}" hreflang="{c}"{current if c == code else ""}>{S[c]["name"]}</a>'
        for c in LANGS)
    v["canonical"] = BASE + t["dir"]
    # In a script element "<" is the only character that could end it early.
    v["ld"] = json.dumps({"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "FlickWise",
                          "description": t["desc"], "url": BASE + t["dir"], "inLanguage": code,
                          "image": BASE + "img/icon.png", "screenshot": BASE + "img/window-ai.jpg",
                          "applicationCategory": "MultimediaApplication", "operatingSystem": "macOS 14 or later",
                          "installUrl": STORE, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}},
                         ensure_ascii=False).replace("<", "\\u003c")
    v["langmenu"] = (f'<details class="langs"><summary aria-label="{t["lang_label"]}">'
                     '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>'
                     f'<span>{t["name"]}</span></summary><div class="lang-menu">{links}</div></details>')
    v["badge"] = (f'<a class="store-badge" href="{STORE_LINK}" rel="noopener"><img src="{up}img/badges/mac-app-store-{t["badge"]}-black.svg" '
                  f'alt="{t["badge_alt"]}" height="54"></a>')
    v["ai_button"] = ('          <button type="button" data-mode="ai" aria-pressed="false">' + t["track_ai"] + '</button>\n'
                      if t.get("ai_track", True) else "")
    v["cues"] = attr(json.dumps({"own": t["cues"], "ai": t["ai_cues"]}, ensure_ascii=False))
    v["route_json"] = attr(json.dumps({"asIs": t["as_is"], "convert": t["convert"], "rules": t["rules"]}, ensure_ascii=False))
    v["files"] = "".join(f'<label><input type="radio" name="file" value="{a}"{" checked" if i == 0 else ""}><span>{b}<small>{c}</small></span></label>'
                         for i, (a, b, c) in enumerate(t["files"]))
    v["screens_opts"] = "".join(f'<label><input type="radio" name="screen" value="{a}"{" checked" if i == 0 else ""}><span>{b}</span></label>'
                                for i, (a, b) in enumerate(t["screen_opts"]))
    v["formats"] = "".join(f"<li><b>{a}</b> {b}</li>" for a, b in t["formats"])
    v["sources"] = "".join(f'<li><span class="from">{a}</span>{ARROW}<span class="to">{b}</span></li>' for a, b in t["sources"])
    v["facts"] = "".join(f"<li>{f}</li>" for f in t["facts"])
    v["step_rows"] = "".join(f'<li><span class="from">{a}</span>{ARROW}<span class="to">{b}</span></li>' for a, b in t["step_rows"])
    v["keys"] = "".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a, b in t["keys"])
    q = [f'<li class="done">{ICON_DONE}<span>{t["ep"].format(n=1)}</span><span class="t">{t["watched"]}</span></li>',
         f'<li class="done">{ICON_DONE}<span>{t["ep"].format(n=2)}</span><span class="t">{t["watched"]}</span></li>',
         f'<li class="now">{ICON_PLAY}<span>{t["ep"].format(n=3)}<span class="meter"><i style="width:38%"></i></span></span><span class="t">{t["resume"]}</span></li>',
         f'<li>{ICON_FILM}<span>{t["ep"].format(n=4)}</span><span class="t">{t["next"]}</span></li>',
         f'<li>{ICON_FILM}<span>{t["ep"].format(n=5)}</span><span class="t"></span></li>']
    v["queue"] = "".join(q)
    v["screens"] = "".join(f'<div class="screen">{SCREEN_ICONS[i]}<h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(t["screens"]))
    v["private"] = "".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a, b in t["private"])
    v["faq"] = "\n    ".join(f"<details><summary>{a}</summary><p>{b}</p></details>" for a, b in t["faq"])

    src = open(os.path.join(HERE, "page.html"), encoding="utf-8").read()
    out = re.sub(r"\{\{(\w+)\}\}", lambda m: v[m.group(1)], src)
    missing = re.findall(r"\{\{\w+\}\}", out)
    assert not missing, (code, missing)
    path = os.path.join(ROOT, t["dir"], "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(out)
    return path


if __name__ == "__main__":
    for c in LANGS:
        print(os.path.relpath(page(c), ROOT))
    # For search engines: every page, with its other languages.
    alt = "".join(f'<xhtml:link rel="alternate" hreflang="{c}" href="{BASE}{S[c]["dir"]}"/>' for c in LANGS)
    alt += f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}"/>'
    urls = "".join(f'<url><loc>{BASE}{S[c]["dir"]}</loc>{alt}</url>\n' for c in LANGS)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}<url><loc>{BASE}privacy.html</loc></url>\n</urlset>\n')
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
