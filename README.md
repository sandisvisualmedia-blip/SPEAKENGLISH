# Runā angliski

[![Netlify Status](https://api.netlify.com/api/v1/badges/3ec43037-acef-4f9f-8377-b628011e693f/deploy-status)](https://app.netlify.com/projects/runaangliski/deploys)

Lietotne: https://runaangliski.netlify.app

Spēles veida angļu valodas lietotne latviešiem (PWA). Darbojas iPhone/Android pārlūkā un pievienojama sākuma ekrānam.

- `index.html`, `manifest.json`, `sw.js`, `icon-*.png` — publicētā lietotne (Netlify publicē repozitorija sakni).
- `dev/claude-version.html` — avota versija (Claude artefakts ar AI skolotāju un balsi).
- `dev/make_pwa.py` — no avota versijas uztaisa `index.html` PWA versiju: `python3 dev/make_pwa.py`.

Katrs `main` zara commit tiek automātiski publicēts Netlify.
