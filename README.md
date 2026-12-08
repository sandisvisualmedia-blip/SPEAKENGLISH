# Runā angliski

Spēles veida angļu valodas lietotne latviešiem (PWA). Darbojas iPhone/Android pārlūkā un pievienojama sākuma ekrānam.

- `index.html`, `manifest.json`, `sw.js`, `icon-*.png` — publicētā lietotne (Netlify publicē repozitorija sakni).
- `dev/claude-version.html` — avota versija (Claude artefakts ar AI skolotāju un balsi).
- `dev/make_pwa.py` — no avota versijas uztaisa `index.html` PWA versiju: `python3 dev/make_pwa.py`.

Katrs `main` zara commit tiek automātiski publicēts Netlify.
