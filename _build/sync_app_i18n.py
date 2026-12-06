#!/usr/bin/env python3
"""Copy the parts of the app's i18n the site needs (legal text, UI labels, prices) and sanitise them.
Usage: python3 _build/sync_app_i18n.py /path/to/ipilly/repo/artifacts/ipilly/i18n"""
import json, sys, os, re
src = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
for f in sorted(os.listdir(src)):
    if not f.endswith('.json'): continue
    d = json.load(open(os.path.join(src, f), encoding='utf-8'))
    st = d['settings']
    out = {
        'languages': d['languages'], 'tabs': {'settings': d['tabs']['settings']},
        'account': {k: d['account'][k] for k in ('title', 'deleteAccount')},
        'settings': {'backup': {k: st['backup'][k] for k in ('heading', 'export', 'restore')},
                     'widget': {k: st['widget'][k] for k in ('heading', 'showNames')},
                     'reliability': {'heading': st['reliability']['heading']}},
        'bugReport': {'title': d['bugReport']['title']},
        'paywall': {k: d['paywall'][k] for k in ('title', 'monthly', 'annual', 'lifetime', 'bestValue', 'fallbackMonthly', 'fallbackAnnual', 'fallbackLifetime')},
        'legal': d['legal'],
    }
    s = json.dumps(out, ensure_ascii=False, indent=1)
    s = re.sub(r'iDevelop Labs \([^)]*\)', 'iDevelop Labs', s)  # owner is the company only
    out = json.loads(s)
    for doc in ('privacy', 'terms'):
        out['legal'][doc]['effectiveDate'] = out['legal'][doc]['effectiveDate'].replace('5', '6')
    assert 'iDevelop Labs (' not in json.dumps(out, ensure_ascii=False), f
    json.dump(out, open(os.path.join(HERE, 'app-i18n', f), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f, out['legal']['privacy']['effectiveDate'])
