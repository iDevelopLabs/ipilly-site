#!/usr/bin/env python3
"""Static site generator for ipilly.com. Run: python3 _build/build.py (from repo root or anywhere).
Site strings: _build/i18n/<lang>.json. Legal text + UI labels: _build/app-i18n/<lang>.json
(copied from the iPilly app's artifacts/ipilly/i18n, sanitised). Output is written to the repo root."""
import json, os, re, html, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = 'https://ipilly.com'
LANGS = ['en','fi','sv','nb','da','et','de','fr','es','it','nl','pl','pt']
SHOT_LANGS = {'en','fi'}
# Flip to True when the apps are live in the stores: the badges then become real links.
STORES_LIVE = False
APPSTORE_URL = 'https://apps.apple.com/app/id6843292539'
PLAY_URL = 'https://play.google.com/store/apps/details?id=com.ipilly.app'
E = html.escape

def load(lang):
    f = f'{HERE}/i18n/{lang}.json'
    if not os.path.exists(f):
        print('WARNING: missing site strings for', lang, '- using English'); f = f'{HERE}/i18n/en.json'
    s = json.load(open(f, encoding='utf-8'))
    a = json.load(open(f'{HERE}/app-i18n/{lang}.json', encoding='utf-8'))
    return s, a

def labels(a):
    st = a['settings']
    return {
        'settings': a['tabs']['settings'], 'account': a['account']['title'],
        'deleteAccount': a['account']['deleteAccount'], 'backupHeading': st['backup']['heading'],
        'backupExport': st['backup']['export'], 'backupRestore': st['backup']['restore'],
        'widgetHeading': st['widget']['heading'], 'widgetShowNames': st['widget']['showNames'],
        'reliability': st['reliability']['heading'], 'bugReport': a['bugReport']['title'],
    }

def fill(obj, lab):
    if isinstance(obj, str):
        return re.sub(r'\{(\w+)\}', lambda m: lab[m.group(1)], obj)
    if isinstance(obj, list): return [fill(x, lab) for x in obj]
    if isinstance(obj, dict): return {k: fill(v, lab) for k, v in obj.items()}
    return obj

def prefix(lang): return '' if lang == 'en' else f'/{lang}'
def url(lang, page):  # page: '' | 'privacy' | 'terms' | 'support'
    p = prefix(lang)
    return (p + '/' + page) if page else (p + '/')

def linkify(t):
    t = E(t)
    t = re.sub(r'ideveloplabs@gmail\.com', '<a href="mailto:ideveloplabs@gmail.com">ideveloplabs@gmail.com</a>', t)
    t = re.sub(r'https://ipilly\.com/(privacy|terms)', lambda m: f'<a href="/{m.group(1)}">ipilly.com/{m.group(1)}</a>', t)
    t = re.sub(r'https://developers\.google\.com/terms/api-services-user-data-policy', lambda m: '<a href="'+m.group(0)+'" rel="noopener">'+m.group(0)+'</a>', t)
    t = re.sub(r'\b(tietosuoja\.fi|kuluttajariita\.fi)\b', r'<a href="https://\1" rel="noopener">\1</a>', t)
    return t

ICONS = {
 'bell': '<path d="M6 8a6 6 0 1 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
 'cal': '<rect x="3" y="4" width="18" height="18" rx="3"/><path d="M16 2v4M8 2v4M3 10h18"/><path d="M8 14h2M14 14h2M8 18h2"/>',
 'check': '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
 'chart': '<path d="M3 3v18h18"/><path d="m7 14 4-4 3 3 5-6"/>',
 'box': '<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="m3 8 9 5 9-5M12 13v8"/>',
 'users': '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16 3.5a4 4 0 0 1 0 9M22 21a7 7 0 0 0-4-6.3"/>',
 'widget': '<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="18" height="8" rx="2"/>',
 'lock': '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
 'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
 'phone': '<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M11 18h2"/>',
 'eyeoff': '<path d="M3 3l18 18"/><path d="M10.6 5.1A10 10 0 0 1 12 5c6 0 10 7 10 7a17 17 0 0 1-3.2 3.9M6.6 6.6C3.9 8.4 2 12 2 12s4 7 10 7a9.7 9.7 0 0 0 5.4-1.6"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
 'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 'star': '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
 'tick': '<path d="m5 12 5 5 9-10"/>',
}
def icon(name, cls='ico'):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'

APPLE = '<svg class="badge-logo" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.4 12.6c0-2.3 1.9-3.4 2-3.5-1.1-1.6-2.8-1.8-3.4-1.8-1.4-.1-2.8.9-3.5.9-.7 0-1.8-.8-3-.8-1.5 0-3 .9-3.8 2.3-1.6 2.8-.4 7 1.2 9.3.8 1.1 1.7 2.4 2.9 2.3 1.2 0 1.6-.7 3-.7s1.8.7 3 .7c1.3 0 2.1-1.1 2.8-2.3.9-1.3 1.3-2.6 1.3-2.6s-2.5-1-2.5-3.8zM14.1 5.8c.6-.8 1.1-1.8 1-2.8-.9 0-2 .6-2.7 1.4-.6.7-1.1 1.7-1 2.7 1 .1 2-.5 2.7-1.3z"/></svg>'
PLAY = '<svg class="badge-logo" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4.2 2.4c-.3.3-.4.7-.4 1.2v16.8c0 .5.1.9.4 1.2l9.5-9.6zM14.9 13.2l2.9 2.9-11.2 6.4c-.5.3-1 .3-1.4.1zM18.9 8.6l2.6 1.5c1 .6 1 1.5 0 2.1l-2.6 1.5-3.1-3zM5.2 1.4c.4-.2.9-.2 1.4.1l11.2 6.4-2.9 2.9z"/></svg>'

def head(lang, s, page, title, desc, alt_pages=True):
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{url(l, page)}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{BASE}{url("en", page)}">'
    canon = BASE + url(lang, page)
    ldjson = ''
    if page == '':
        ld = {"@context": "https://schema.org", "@type": "MobileApplication", "name": "iPilly", "applicationCategory": "HealthApplication", "operatingSystem": "iOS, Android", "description": desc, "url": canon, "inLanguage": lang, "publisher": {"@type": "Organization", "name": "iDevelop Labs", "url": BASE + "/"}}
        ldjson = '\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    og_locale = {'en':'en_US','fi':'fi_FI','sv':'sv_SE','nb':'nb_NO','da':'da_DK','et':'et_EE','de':'de_DE','fr':'fr_FR','es':'es_ES','it':'it_IT','nl':'nl_NL','pl':'pl_PL','pt':'pt_PT'}[lang]
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#1D6B73" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0E1C1F" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="{canon}">
{alts}
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="iPilly">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}/assets/img/icon-512.png">
<meta property="og:locale" content="{og_locale}">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="/assets/site.css">{ldjson}
</head>
'''

def header(lang, s, a, page):
    n = s['nav']
    hp = url(lang, '')
    langs = ''.join(
        f'<li><a href="{url(l, page)}" lang="{l}" hreflang="{l}"' + (' aria-current="true"' if l == lang else '') + f'>{E(LANGNAMES[l])}</a></li>'
        for l in LANGS)
    def nl(href, label, cur=False):
        return f'<a href="{href}"' + (' aria-current="page"' if cur else '') + f'>{E(label)}</a>'
    return f'''<body>
<a class="skip" href="#main">{E(n['skip'])}</a>
<header class="site">
 <div class="wrap bar">
  <a class="brand" href="{hp}"><img src="/assets/img/icon-64.png" width="32" height="32" alt="">iPilly</a>
  <nav class="primary" aria-label="{E(n['menu'])}">
   {nl(hp + '#features', n['features'])}
   {nl(hp + '#plus', n['plus'])}
   {nl(hp + '#faq', n['faq'])}
   {nl(url(lang, 'support'), n['support'], page == 'support')}
  </nav>
  <details class="lang">
   <summary aria-label="{E(n['language'])}: {E(LANGNAMES[lang])}">{icon('globe','ico sm')}<span>{lang.upper()}</span></summary>
   <ul>{langs}</ul>
  </details>
 </div>
</header>
'''

def footer(lang, s, a):
    f = s['footer']; n = s['nav']
    return f'''<footer class="site">
 <div class="wrap foot">
  <div class="foot-brand">
   <a class="brand" href="{url(lang, '')}"><img src="/assets/img/icon-64.png" width="28" height="28" alt="">iPilly</a>
   <p>{E(f['tagline'])}</p>
   <p class="fine">{E(f['disclaimer'])}</p>
  </div>
  <nav class="foot-links" aria-label="{E(n['menu'])}">
   <a href="{url(lang, 'privacy')}">{E(a['legal']['privacyLink'])}</a>
   <a href="{url(lang, 'terms')}">{E(a['legal']['termsLink'])}</a>
   <a href="{url(lang, 'support')}">{E(n['support'])}</a>
   <a href="mailto:ideveloplabs@gmail.com">{E(f['contact'])}: ideveloplabs@gmail.com</a>
  </nav>
 </div>
 <div class="wrap foot-bottom">
  <p>{E(f['copyright'])}</p>
  <p class="fine">{E(f['trademarks'])}</p>
 </div>
</footer>
</body>
</html>
'''

def shot(name, lang, alt, cls='phone', eager=False):
    sl = lang if lang in SHOT_LANGS else 'en'
    load = 'eager' if eager else 'lazy'
    return (f'<div class="{cls}"><img src="/assets/img/{name}-{sl}-360.webp" '
            f'srcset="/assets/img/{name}-{sl}-360.webp 360w, /assets/img/{name}-{sl}-720.webp 720w" '
            f'sizes="(max-width: 700px) 60vw, 300px" width="360" height="640" alt="{E(alt)}" loading="{load}" decoding="async"></div>')

def badges(s):
    h = s['hero']
    if STORES_LIVE:
        return f'''<div class="badges">
 <a class="badge" href="{APPSTORE_URL}" rel="noopener">{APPLE}<span><small>{E(h['getit'])}</small><b>{E(h['appstore'])}</b></span></a>
 <a class="badge" href="{PLAY_URL}" rel="noopener">{PLAY}<span><small>{E(h['getit'])}</small><b>{E(h['play'])}</b></span></a>
</div>'''
    return f'''<div class="badges">
 <span class="badge" aria-disabled="true">{APPLE}<span><small>{E(h['soon'])}</small><b>{E(h['appstore'])}</b></span></span>
 <span class="badge" aria-disabled="true">{PLAY}<span><small>{E(h['soon'])}</small><b>{E(h['play'])}</b></span></span>
</div>'''

FEATURE_ICONS = ['bell','cal','check','chart','box','users','widget','lock','globe']
PRIV_ICONS = ['phone','eyeoff','user','bell']

def home(lang, s, a):
    h = s['hero']; ft = s['features']; sh = s['shots']; pv = s['privacy']; pl = s['plus']; fq = s['faq']; ct = s['contact']
    pw = a['paywall']
    gs = s['googleSignIn']
    gsbody = ''.join(f'<p>{E(x)}</p>' for x in gs['items'])
    chips = ''.join(f'<li>{icon("tick","ico xs")}{E(c)}</li>' for c in h['chips'])
    feats = ''.join(f'<li class="feature">{icon(FEATURE_ICONS[i])}<h3>{E(t)}</h3><p>{E(b)}</p></li>' for i, (t, b) in enumerate(ft['items']))
    shots = ''.join(f'<figure>{shot(n, lang, c)}<figcaption>{E(c)}</figcaption></figure>'
                    for n, c in zip(['today','schedule','history','people'], sh['captions']))
    privs = ''.join(f'<li>{icon(PRIV_ICONS[i])}<div><h3>{E(t)}</h3><p>{E(b)}</p></div></li>' for i, (t, b) in enumerate(pv['items']))
    bens = ''.join(f'<li>{icon("tick","ico xs")}{E(b)}</li>' for b in pl['benefits'])
    faqs = ''.join(f'<details><summary>{E(q)}</summary><p>{E(ans)}</p></details>' for q, ans in fq['items'])
    def price(name, amount, per, foot, best=False):
        flag = f'<span class="flag">{E(pw["bestValue"])}</span>' if best else ''
        save = f'<p class="save">{E(pl["save"])}</p>' if best else ''
        return f'<li class="price{" best" if best else ""}">{flag}<h3>{E(name)}</h3><p class="amount">{E(amount)}</p><p class="per">{E(per)}</p>{save}<p class="renew">{E(foot)}</p></li>'
    prices = (price(pw['monthly'], pw['fallbackMonthly'], pl['perMonth'], pl['renewM'])
              + price(pw['annual'], pw['fallbackAnnual'], pl['perYear'], pl['renewY'], True)
              + price(pw['lifetime'], pw['fallbackLifetime'], pl['once'], pl['noRenew']))
    body = f'''<main id="main">
<section class="hero">
 <div class="wrap hero-grid">
  <div class="hero-text">
   <p class="kicker"><img src="/assets/img/icon-256.webp" width="56" height="56" alt="" class="hero-icon">{E(h['kicker'])}</p>
   <h1><span class="h1-name">iPilly</span> <span class="h1-sub">{E(h['title'])}</span></h1>
   <p class="lead">{E(h['lead'])}</p>
   {badges(s)}
   <ul class="chips">{chips}</ul>
  </div>
  <div class="hero-art">{shot('today', lang, h['shotAlt'], 'phone big', True)}</div>
 </div>
</section>
<section id="features" class="section">
 <div class="wrap">
  <h2>{E(ft['title'])}</h2>
  <p class="section-lead">{E(ft['lead'])}</p>
  <ul class="features">{feats}</ul>
 </div>
</section>
<section class="section shots-sec">
 <div class="wrap">
  <h2>{E(sh['title'])}</h2>
  <p class="section-lead">{E(sh['lead'])}</p>
  <div class="shots">{shots}</div>
 </div>
</section>
<section id="privacy" class="section band">
 <div class="wrap">
  <h2>{E(pv['title'])}</h2>
  <p class="section-lead">{E(pv['lead'])}</p>
  <ul class="privs">{privs}</ul>
  <p class="band-cta"><a class="btn light" href="{url(lang, 'privacy')}">{E(pv['link'])}</a></p>
 </div>
</section>
<section id="google-signin" class="section alt">
 <div class="wrap narrow">
  <h2>{E(gs['title'])}</h2>
  <p class="section-lead">{E(gs['lead'])}</p>
  <div class="card-text">{gsbody}</div>
  <p class="band-cta"><a class="btn" href="{url(lang, 'privacy')}#google-user-data">{E(pv['link'])}</a></p>
 </div>
</section>
<section id="plus" class="section">
 <div class="wrap">
  <h2>{E(pl['title'])}</h2>
  <p class="section-lead">{E(pl['lead'])}</p>
  <div class="plus-grid">
   <div class="includes"><h3>{icon('star','ico sm')}{E(pl['includes'])}</h3><ul class="checks">{bens}</ul></div>
   <ul class="prices">{prices}</ul>
  </div>
  <p class="fine center">{E(pl['note'])}</p>
 </div>
</section>
<section id="faq" class="section alt">
 <div class="wrap narrow">
  <h2>{E(fq['title'])}</h2>
  <div class="faq">{faqs}</div>
 </div>
</section>
<section class="section">
 <div class="wrap narrow">
  <div class="cta-card">
   {icon('mail')}
   <div><h2>{E(ct['title'])}</h2><p>{E(ct['body'])}</p></div>
   <div class="cta-actions"><a class="btn" href="mailto:ideveloplabs@gmail.com">ideveloplabs@gmail.com</a><a class="btn ghost" href="{url(lang, 'support')}">{E(ct['cta'])}</a></div>
  </div>
 </div>
</section>
</main>
'''
    return head(lang, s, '', s['meta']['title'], s['meta']['description']) + header(lang, s, a, '') + body + footer(lang, s, a)

def para_or_list(body):
    lines = body.split('\n')
    if all(l.startswith('- ') for l in lines):
        return '<ul>' + ''.join(f'<li>{linkify(l[2:])}</li>' for l in lines) + '</ul>'
    return ''.join(f'<p>{linkify(l)}</p>' for l in lines if l.strip())

def doc_page(lang, s, a, page, title, inner):
    note = '' if lang == 'en' else f'<p class="note">{E(a["legal"]["translationNote"])} <a href="{url("en", page)}" lang="en" hreflang="en">English</a></p>'
    others = [(p, lab) for p, lab in [('privacy', a['legal']['privacyLink']), ('terms', a['legal']['termsLink']), ('support', s['nav']['support'])] if p != page]
    other = ' · '.join(f'<a href="{url(lang, p)}">{E(l)}</a>' for p, l in others)
    body = f'''<main id="main" class="doc">
<div class="wrap narrow">
<article class="doc-card">
{inner}
</article>
{note if page != 'support' else ''}
<p class="others">{E(s['legalOther'])}: {other}</p>
</div>
</main>
'''
    desc = s['meta']['description']
    return head(lang, s, page, f'{title} — iPilly', desc) + header(lang, s, a, page) + body + footer(lang, s, a)

def privacy(lang, s, a):
    p = a['legal']['privacy']; x = s['privacyExtra']
    order = ['short','device','backupX','widgetsX','account','googleX','purchases','notifications','bugReports','sharingX','transfers','retention','securityX','rights','children','medical','changes']
    secs = ''
    for k in order:
        if k == 'backupX': t, b = x['backup']
        elif k == 'widgetsX': t, b = x['widgets']
        elif k == 'googleX': t, b = x['google']
        elif k == 'sharingX': t, b = x['sharing']
        elif k == 'securityX': t, b = x['security']
        else: t, b = p[k]['title'], p[k]['body']
        sid = ' id="google-user-data"' if k == 'googleX' else ''
        secs += f'<section{sid}><h2>{E(t)}</h2>{para_or_list(b)}</section>'
    inner = f'<h1>{E(p["title"])}</h1><p class="eff">{E(p["effectiveDate"])}</p><p class="intro">{linkify(p["intro"])}</p>{secs}'
    return doc_page(lang, s, a, 'privacy', p['title'], inner)

def terms(lang, s, a):
    t = a['legal']['terms']
    secs = ''.join(f'<section><h2>{E(t[k]["title"])}</h2>{para_or_list(t[k]["body"])}</section>' for k in [f's{i}' for i in range(1, 10)])
    inner = f'<h1>{E(t["title"])}</h1><p class="eff">{E(t["effectiveDate"])}</p><p class="intro">{linkify(t["intro"])}</p>{secs}<p class="fine">{E(t["eula"])}</p>'
    return doc_page(lang, s, a, 'terms', t['title'], inner)

def support(lang, s, a):
    sp = s['support']
    secs = ''.join(f'<section><h2>{E(t)}</h2>' + ''.join(f'<p>{linkify(x)}</p>' for x in ps) + '</section>' for t, ps in sp['sections'])
    legal = f'<section><h2>{E(a["legal"]["privacyLink"])} · {E(a["legal"]["termsLink"])}</h2><p><a href="{url(lang, "privacy")}">{E(a["legal"]["privacyLink"])}</a> · <a href="{url(lang, "terms")}">{E(a["legal"]["termsLink"])}</a></p><p>{E(s["footer"]["disclaimer"])}</p></section>'
    inner = (f'<h1>{E(sp["title"])}</h1><p class="intro">{E(sp["lead"])}</p>'
             f'<p class="mailbox">{icon("mail","ico sm")}<span>{E(sp["email"])}: <a href="mailto:ideveloplabs@gmail.com">ideveloplabs@gmail.com</a></span></p>'
             f'<p class="fine">{E(sp["provider"])}</p>{secs}{legal}')
    return doc_page(lang, s, a, 'support', sp['title'], inner)

def notfound(s, a):
    nf = s['notfound']
    body = f'''<main id="main" class="doc"><div class="wrap narrow"><article class="doc-card center"><h1>{E(nf['title'])}</h1><p>{E(nf['body'])}</p><p><a class="btn" href="/">{E(nf['home'])}</a></p>
<p class="langs404">''' + ' · '.join(f'<a href="{url(l, "")}" lang="{l}">{E(LANGNAMES[l])}</a>' for l in LANGS) + '</p></article></div></main>\n'
    h = head('en', s, '', nf['title'] + ' — iPilly', s['meta']['description']).replace('<link rel="canonical" href="https://ipilly.com/">', '<meta name="robots" content="noindex">')
    h = re.sub(r'<link rel="alternate"[^>]+>', '', h)
    h = re.sub(r'\n<script type="application/ld\+json">.*?</script>', '', h)
    return h + header('en', s, a, '') + body + footer('en', s, a)

def redirect(target, lang):
    t = BASE + target
    return f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><title>iPilly</title>
<link rel="canonical" href="{t}"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}"></head>
<body><p><a href="{target}">{t}</a></p></body></html>
'''

def write(path, text):
    full = os.path.join(ROOT, path.lstrip('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(text)

LANGNAMES = {}
def main():
    en_s, en_a = load('en')
    for l in LANGS:
        LANGNAMES[l] = load(l)[1]['languages'][l]
    pages = []
    for l in LANGS:
        s, a = load(l)
        s = fill(s, labels(a))
        d = '' if l == 'en' else f'{l}/'
        write(f'{d}index.html', home(l, s, a))
        write(f'{d}privacy.html', privacy(l, s, a))
        write(f'{d}terms.html', terms(l, s, a))
        write(f'{d}support.html', support(l, s, a))
        pages += [url(l, p) for p in ['', 'privacy', 'terms', 'support']]
    write('404.html', notfound(fill(en_s, labels(en_a)), en_a))
    for p in ['index', 'privacy', 'terms', 'support']:
        write(f'{p}.fi.html', redirect('/fi/' if p == 'index' else f'/fi/{p}', 'fi'))
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'<url><loc>{BASE}{u}</loc></url>\n' for u in pages) + '</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
    print('built', len(pages), 'pages')

if __name__ == '__main__':
    main()
