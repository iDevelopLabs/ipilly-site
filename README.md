# ipilly.com

Public website for iPilly, the ad-free medication reminder by iDevelop Labs, Finland.
Served by GitHub Pages from `main` with the custom domain `ipilly.com` (HTTPS enforced).

- Languages: en (root), fi, sv, nb, da, et, de, fr, es, it, nl, pl, pt (`/<lang>/`).
- Pages per language: home, `privacy`, `terms`, `support`.
- Legacy Finnish URLs (`/index.fi`, `/privacy.fi`, `/terms.fi`, `/support.fi`) redirect to `/fi/...`.
- Contact: ideveloplabs@gmail.com
- © 2026 iDevelop Labs, Finland.

## Editing

The HTML is generated. Do not edit pages by hand.

1. Site copy: `_build/i18n/<lang>.json`.
2. Legal text and app labels come from the app (`artifacts/ipilly/i18n`):
   `python3 _build/sync_app_i18n.py <path-to-app>/artifacts/ipilly/i18n`
3. Build: `python3 _build/build.py` (writes pages, `sitemap.xml`, `robots.txt`).

Styles: `assets/site.css`. Images: `assets/img/`.
